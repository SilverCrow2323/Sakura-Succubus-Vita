import importlib.util
import struct
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "tools" / "validate_vita_package.py"
SPEC = importlib.util.spec_from_file_location("validate_vita_package", MODULE)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


def png(width=1, height=1, bit_depth=8, color_type=6, interlace=0):
    ihdr = struct.pack(">II", width, height) + bytes((bit_depth, color_type, 0, 0, interlace))
    crc = zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF
    return (
        b"\x89PNG\r\n\x1a\n"
        + struct.pack(">I", 13)
        + b"IHDR"
        + ihdr
        + struct.pack(">I", crc)
    )


def psf(title_id):
    key_table = b"TITLE_ID\x00"
    value = title_id.encode("ascii") + b"\x00"
    key_offset = 20 + 16
    data_offset = key_offset + len(key_table)
    header = b"\x00PSF" + struct.pack("<IIII", 0x00000101, key_offset, data_offset, 1)
    entry = struct.pack("<HHIII", 0, 0x0204, len(value), len(value), 0)
    return header + entry + key_table + value


def make_package(root, image_name="bg.png", title_id=validator.EXPECTED_TITLE_ID):
    sce = root / "sce_sys"
    contents = sce / "livearea" / "contents"
    contents.mkdir(parents=True)
    (sce / "param.sfo").write_bytes(psf(title_id))
    (sce / "icon0.png").write_bytes(png())
    (sce / "pic0.png").write_bytes(png(2, 2))
    (contents / "template.xml").write_text(
        '<?xml version="1.0"?><livearea><livearea-background><image>'
        + image_name
        + '</image></livearea-background><gate><startup-image>startup.png'
        + '</startup-image></gate></livearea>',
        encoding="utf-8",
    )
    (contents / "bg.png").write_bytes(png(640, 480))
    (contents / "startup.png").write_bytes(png(640, 480))


def test_checked_in_vita_package_has_expected_title_id_and_livearea_assets():
    result = validator.validate_package(ROOT)
    assert result["status"] == "ok"
    assert result["title_id"] == "RNPYSS001"
    assert result["livearea_assets"]["image"]["filename"] == "bg.png"
    assert result["livearea_assets"]["startup-image"]["filename"] == "startup.png"


def test_livearea_template_cannot_reference_files_outside_contents(tmp_path):
    make_package(tmp_path, image_name="../outside.png")
    with pytest.raises(validator.PackageValidationError, match="plain filename"):
        validator.validate_package(tmp_path)


def test_validator_rejects_nonstandard_ihdr_chunk_length(tmp_path):
    make_package(tmp_path)
    icon = tmp_path / "sce_sys" / "icon0.png"
    data = bytearray(icon.read_bytes())
    data[8:12] = struct.pack(">I", 12)
    icon.write_bytes(data)

    with pytest.raises(validator.PackageValidationError, match="invalid PNG header"):
        validator.validate_package(tmp_path)


def test_validator_rejects_non_psf_param_sfo(tmp_path):
    make_package(tmp_path)
    (tmp_path / "sce_sys" / "param.sfo").write_bytes(b"NOPE")
    with pytest.raises(validator.PackageValidationError, match="PSF signature"):
        validator.validate_package(tmp_path)


def test_validator_rejects_wrong_game_title_id(tmp_path):
    make_package(tmp_path, title_id="ABCDEFGHI")
    with pytest.raises(validator.PackageValidationError, match="TITLE_ID mismatch"):
        validator.validate_package(tmp_path)


def test_validator_rejects_symlinked_livearea_asset(tmp_path):
    make_package(tmp_path)
    contents = tmp_path / "sce_sys" / "livearea" / "contents"
    external = tmp_path / "outside.png"
    external.write_bytes(png(640, 480))
    (contents / "bg.png").unlink()
    (contents / "bg.png").symlink_to(external)

    with pytest.raises(validator.PackageValidationError, match="symbolic links"):
        validator.validate_package(tmp_path)


def test_validator_rejects_symlinked_param_sfo(tmp_path):
    make_package(tmp_path)
    sce = tmp_path / "sce_sys"
    external = tmp_path / "external.sfo"
    external.write_bytes(psf(validator.EXPECTED_TITLE_ID))
    (sce / "param.sfo").unlink()
    (sce / "param.sfo").symlink_to(external)

    with pytest.raises(validator.PackageValidationError, match="symbolic links"):
        validator.validate_package(tmp_path)


def test_validator_rejects_truncated_psf_tables(tmp_path):
    make_package(tmp_path)
    (tmp_path / "sce_sys" / "param.sfo").write_bytes(b"\x00PSF" + b"\x00" * 16)

    with pytest.raises(validator.PackageValidationError, match="offsets or entry count"):
        validator.validate_package(tmp_path)


def test_validator_rejects_corrupted_ihdr_crc(tmp_path):
    make_package(tmp_path)
    icon = tmp_path / "sce_sys" / "icon0.png"
    data = bytearray(icon.read_bytes())
    data[29] ^= 0x01
    icon.write_bytes(data)
    with pytest.raises(validator.PackageValidationError, match="IHDR CRC"):
        validator.validate_package(tmp_path)


def test_validator_rejects_invalid_png_color_type_with_valid_crc(tmp_path):
    make_package(tmp_path)
    icon = tmp_path / "sce_sys" / "icon0.png"
    icon.write_bytes(png(color_type=7))
    with pytest.raises(validator.PackageValidationError, match="bit-depth/color-type"):
        validator.validate_package(tmp_path)


def psf_with_duplicate_title_ids(title_id):
    key = b"TITLE_ID\x00"
    value = title_id.encode("ascii") + b"\x00"
    key_offset = 20 + 16 * 2
    data_offset = key_offset + len(key) * 2
    header = b"\x00PSF" + struct.pack("<IIII", 0x00000101, key_offset, data_offset, 2)
    entries = (
        struct.pack("<HHIII", 0, 0x0204, len(value), len(value), 0)
        + struct.pack("<HHIII", len(key), 0x0204, len(value), len(value), len(value))
    )
    return header + entries + key + key + value + value


def test_validator_rejects_duplicate_title_id_entries(tmp_path):
    make_package(tmp_path)
    (tmp_path / "sce_sys" / "param.sfo").write_bytes(
        psf_with_duplicate_title_ids(validator.EXPECTED_TITLE_ID)
    )
    with pytest.raises(validator.PackageValidationError, match="exactly one TITLE_ID"):
        validator.validate_package(tmp_path)


def test_livearea_filename_rejects_unicode_controls_and_non_nfc():
    for value in ("bad\u202e.png", "bad\u0085.png", "e\u0301.png", "bad\ud800.png"):
        with pytest.raises(validator.PackageValidationError, match="plain filename"):
            validator._single_filename(value, "LiveArea image")


def test_livearea_filename_enforces_utf8_byte_and_trailing_character_limits():
    assert validator._single_filename("a" * 255, "LiveArea image") == "a" * 255
    for value in ("a" * 256, "trailing.", "trailing ", " leading.png"):
        with pytest.raises(validator.PackageValidationError, match="plain filename"):
            validator._single_filename(value, "LiveArea image")


def test_validator_rejects_symlinked_package_root(tmp_path):
    package = tmp_path / "package"
    make_package(package)
    alias = tmp_path / "package-alias"
    alias.symlink_to(package, target_is_directory=True)

    with pytest.raises(validator.PackageValidationError, match="package root"):
        validator.validate_package(alias)


def test_validator_rejects_duplicate_livearea_image_references(tmp_path):
    make_package(tmp_path)
    template = tmp_path / "sce_sys" / "livearea" / "contents" / "template.xml"
    source = template.read_text(encoding="utf-8")
    template.write_text(
        source.replace("</livearea>", "<image>second.png</image></livearea>"),
        encoding="utf-8",
    )

    with pytest.raises(validator.PackageValidationError, match="one image reference"):
        validator.validate_package(tmp_path)
