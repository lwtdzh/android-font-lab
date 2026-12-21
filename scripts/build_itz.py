#!/usr/bin/env python3
"""Build a local Vivo font theme without rewriting the source TTF."""

import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def clean_cdata(value, label):
    if not value or "]]>" in value:
        raise ValueError(f"{label} must be nonempty and cannot contain ]]>")
    return value


def description_xml(title, author, package_id, description):
    """Keep id/id3/title compatible with the locally verified Vivo scanner."""
    for value, label in [(title, "Title"), (author, "Author"), (description, "Description")]:
        clean_cdata(value, label)
    if "/" in title or "\\" in title:
        raise ValueError("The title must also be a safe TTF filename")
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<theme>
  <id>{package_id}</id>
  <version><![CDATA[3.0]]></version><uid>{package_id[2:]}</uid><id3>{package_id}</id3>
  <titles><title locale="zh_CN"><![CDATA[{title}]]></title></titles>
  <authors><author locale="zh_CN"><![CDATA[{author}]]></author></authors>
  <descriptions><introduction locale="zh_CN"><![CDATA[{description}]]></introduction></descriptions>
  <designers><designer locale="zh_CN"><![CDATA[{author}]]></designer></designers>
  <edition>1</edition>
</theme>
'''


def render_previews(directory, source, title):
    def font(size):
        return ImageFont.truetype(str(source), size)

    image = Image.new("RGB", (1080, 1920), "white")
    draw = ImageDraw.Draw(image)
    for x, y, text, size in [
        (60, 80, "Aa", 220),
        (60, 380, title, 72),
        (60, 530, "中文 · 繁體", 72),
        (60, 670, "Hello World", 72),
        (60, 810, "0123456789", 72),
        (60, 980, "The quick brown fox", 48),
        (60, 1060, "jumps over the lazy dog", 48),
    ]:
        draw.text((x, y), text, fill="black", font=font(size))
    image.save(directory / "preview_fonts_0.jpg", "JPEG", quality=88)

    image = Image.new("RGBA", (652, 84), (0, 0, 0, 0))
    ImageDraw.Draw(image).text((6, 4), "Aa 中文繁體 123", fill="black", font=font(40))
    image.save(directory / "preview_fonts_small_0.png", "PNG")

    image = Image.new("RGB", (462, 306), "white")
    draw = ImageDraw.Draw(image)
    draw.text((20, 20), "Aa 中文繁體", font=font(52), fill="black")
    draw.text((20, 120), title, font=font(32), fill="black")
    draw.text((20, 200), "Hello 0123456789", font=font(28), fill="black")
    image.save(directory / "preview_fonts_small_1.jpg", "JPEG", quality=88)


def build_package(source, output, title, author, package_id, description, weight=None, license_file=None):
    source, output = Path(source), Path(output)
    if not source.is_file():
        raise FileNotFoundError(source)
    if not package_id.startswith("A4") or not package_id[2:].isdigit():
        raise ValueError("Local Vivo AI-font compatibility requires an A4-prefixed decimal package ID")
    if "/" in title or "\\" in title:
        raise ValueError("The title must also be a safe TTF filename")
    for value, label in [(title, "Title"), (author, "Author"), (description, "Description")]:
        clean_cdata(value, label)

    original = source.read_bytes()
    original_hash = sha256(original)
    print("Source SHA-256:", original_hash)
    font = TTFont(source, lazy=True)
    cmap = set(font.getBestCmap())
    print("Source glyphs / cmap:", len(font.getGlyphOrder()), len(cmap))

    prepared = source
    if weight is not None:
        if "fvar" not in font:
            raise ValueError("This font is not variable; refusing to add synthetic bold")
        axis = next((axis for axis in font["fvar"].axes if axis.axisTag == "wght"), None)
        if axis is None or not axis.minValue <= weight <= axis.maxValue:
            raise ValueError(f"wght={weight} is outside this font's supported range")
        output.parent.mkdir(parents=True, exist_ok=True)
        prepared = output.parent / (source.stem + f"-wght{weight}.ttf")
        instance = TTFont(source, lazy=False, recalcTimestamp=False)
        instance = instantiateVariableFont(instance, {"wght": weight}, inplace=True, updateFontNames=True)
        instance.save(prepared)
        check = TTFont(prepared, lazy=True)
        if check["OS/2"].usWeightClass != weight:
            raise ValueError("The generated instance's actual OS/2 weight does not match the request")
        print("Created native variable-font instance at wght:", weight)
        print("Instance style:", check["name"].getDebugName(2))

    raw_font = prepared.read_bytes()
    raw_hash = sha256(raw_font)
    work = output.parent / ".itz-preview"
    work.mkdir(parents=True, exist_ok=True)
    render_previews(work, prepared, title)
    output.parent.mkdir(parents=True, exist_ok=True)
    entries = [
        ("fonts/", b""),
        (f"fonts/{title}.ttf", raw_font),
        ("preview/", b""),
        ("thumb/", b""),
        ("preview/preview_fonts_0.jpg", (work / "preview_fonts_0.jpg").read_bytes()),
        ("preview/preview_fonts_small_0.png", (work / "preview_fonts_small_0.png").read_bytes()),
        ("thumb/preview_fonts_small_1.jpg", (work / "preview_fonts_small_1.jpg").read_bytes()),
        ("description.xml", description_xml(title, author, package_id, description).encode()),
    ]
    if license_file:
        license_path = Path(license_file)
        if not license_path.is_file():
            raise FileNotFoundError(license_file)
        entries.append((license_path.name, license_path.read_bytes()))
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for name, data in entries:
            # Fixed metadata keeps repeated builds independent of wall-clock changes.
            if isinstance(data, str):
                data = data.encode("utf-8")
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)

    with ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC validation failed")
        if sha256(archive.read(f"fonts/{title}.ttf")) != raw_hash:
            raise ValueError("Packaged TTF differs from its prepared source")
        if weight is None:
            print("TTF is byte-for-byte identical to the original:", raw_hash == original_hash)
        result_hash = sha256(output.read_bytes())
    output.with_suffix(output.suffix + ".sha256").write_text(f"{result_hash}  {output.name}\n")
    print("Package:", output)
    print("Packaged TTF SHA-256:", raw_hash)
    print("Package SHA-256:", result_hash)
    return result_hash, raw_hash


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ttf", dest="source", required=True, help="Original local TTF; never edited in place")
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", required=True, help="Theme title and internal TTF basename")
    parser.add_argument("--author", default="Local font resource")
    parser.add_argument("--package-id", required=True, help="Unique local A4-prefixed package ID")
    parser.add_argument("--description", default="Local font package; see the original font license")
    parser.add_argument("--weight", type=int, help="Use an existing wght axis, e.g. 500; no synthetic bold")
    parser.add_argument("--license", dest="license_file", help="Optional original license notice to keep in the package")
    args = parser.parse_args()
    build_package(**vars(args))


if __name__ == "__main__":
    main()
