#!/usr/bin/env python3
"""Fetch unmodified OPPO Sans files from OPPO's official download links."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

SOURCES = [
    (
        "https://openfs.oppomobile.com/open/oop/202412/05/0f155015fff7700fbbcef7fa2aad78dc.zip",
        "4a314ad9446d0ba86fde57f18dbe8b7376c32dd5cdf6e3c8119a5d1ccf934ba8",
        [("OPPO_Sans_4.0/OPPO Sans 4.0.ttf", "OPPO Sans 4.0.ttf"),
         ("OPPO_Sans_4.0/OPPO Sans 4.0 License Notice.txt", "OPPO Sans 4.0 License Notice.txt")],
    ),
    (
        "https://openfs.oppomobile.com/open/oop/202512/11/506ab56048ab6e2b193fb1cd15443d0f.zip",
        "ea87fe590a426b6e6c12338be4b1d33fd2cae1cb1cdf5d8d7355000713b35b99",
        [("OPPO Sans 4.0 TC.ttf", "OPPO Sans 4.0 TC.ttf")],
    ),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="artifacts/OPPO")
    args = parser.parse_args()
    root = Path(args.output)
    root.mkdir(parents=True, exist_ok=True)
    checksums = []
    for url, expected, entries in SOURCES:
        with urlopen(Request(url, headers={"User-Agent": "android-font-lab"}), timeout=90) as response:
            data = response.read()
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise SystemExit(f"Official source hash mismatch: {url}\nexpected {expected}\nactual {actual}")
        with ZipFile(__import__("io").BytesIO(data)) as archive:
            if archive.testzip():
                raise ValueError("CRC failure in official ZIP")
            for member, name in entries:
                target = root / name
                if target.exists():
                    raise SystemExit(f"Refusing to overwrite {target}; back it up or choose another --output")
                target.write_bytes(archive.read(member))
                checksums.append(f"{hashlib.sha256(target.read_bytes()).hexdigest()}  {name}")
                print("Saved", target)
                print("Source:", url)
    manifest = root / "SHA256SUMS.txt"
    manifest.write_text("\n".join(checksums) + "\n")
    print("Saved source checksums; the official ZIPs are not otherwise distributed.")


if __name__ == "__main__":
    main()

