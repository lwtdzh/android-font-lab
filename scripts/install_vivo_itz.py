#!/usr/bin/env python3
"""Install one local .itz on the locally verified Vivo device layout."""

import argparse
import shlex
import subprocess

DESTINATION = "/data/bbkcore/theme//.dwd/c/o/m/b/b/k/t/h/e/m/e/F/"
OWNER = "u0_a237:u0_a237"  # Verified on the contributor's V2419A; verify yours.


def adb(serial, *arguments):
    command = ["adb"] + (["-s", serial] if serial else []) + list(arguments)
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("package")
    args.add_argument("--serial", help="ADB serial; required if more than one device is connected")
    values = args.parse_args()
    from pathlib import Path
    package = Path(values.package).resolve()
    if not package.is_file() or package.suffix != ".itz":
        raise SystemExit("Pass an existing local .itz package")
    if not values.serial:
        devices = adb(None, "devices").splitlines()[1:]
        serials = [line.split()[0] for line in devices if line.endswith("\tdevice")]
        if len(serials) != 1:
            raise SystemExit("Pass --serial; exactly one connected device is required")
        serial = serials[0]
    else:
        serial = values.serial

    remote = "/sdcard/" + package.name
    target = DESTINATION + package.name
    adb(serial, "push", str(package), remote)
    script = f"""
set -e
mkdir -p {shlex.quote(DESTINATION)}
cp {shlex.quote(remote)} {shlex.quote(target)}
chmod 777 {shlex.quote(target)}
chown {OWNER} {shlex.quote(target)}
am force-stop com.bbk.theme
am start -n com.bbk.theme/.Theme
"""
    adb(serial, "shell", "su -c " + shlex.quote(script))
    print("Package copied and i主题 launched.")
    print("Wait for local-font scanning, then tap 我的 → 字体 → the new font → 应用.")
    print("If replacing an existing font, back up and move its old /data/vfonts/<title>.ttf before reapplying.")
    print("Back up your previous font first; no automatic /system changes are made.")


if __name__ == "__main__":
    main()
