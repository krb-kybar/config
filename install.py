#!/usr/bin/env python3
"""Install the dotfiles in this repo into their places in $HOME.

Each dotfile is symlinked into place, so edits in this repo take effect right away.
An existing file that is not already our link is moved aside to <name>.bak.<timestamp>.

    ./install.py                 install everything
    ./install.py i3mac           install only the named packages
    ./install.py --dry-run       show what would happen
    ./install.py --copy          copy files instead of symlinking
    ./install.py --list          list the packages
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent
HOME = Path.home()


def reload_i3mac(dry_run):
    """Check the new config and reload i3mac if it is running."""
    i3mac = shutil.which("i3mac") or str(HOME / ".local/bin/i3mac")
    if not os.path.exists(i3mac):
        print("  i3mac is not installed; build it with ../i3mac/install.sh")
        return
    if dry_run:
        print("  would check the config and reload i3mac")
        return
    check = subprocess.run([i3mac, "--check-config"], capture_output=True, text=True)
    print("  " + (check.stdout.strip() or check.stderr.strip()).replace("\n", "\n  "))
    if check.returncode != 0:
        print("  config has errors; not reloading")
        return
    if subprocess.run(["pgrep", "-x", "i3mac"], capture_output=True).returncode == 0:
        reload = subprocess.run([i3mac, "msg", "reload"], capture_output=True, text=True)
        if reload.returncode == 0:
            print("  reloaded running i3mac")
        else:
            print("  reload failed: %s" % (reload.stdout + reload.stderr).strip())


# name -> (list of (source in repo, destination in $HOME), optional post-install hook)
PACKAGES = {
    "i3mac": {
        "files": [("i3mac/config", ".config/i3mac/config")],
        "post": reload_i3mac,
    },
}


def install_file(src, dest, copy, dry_run):
    if not src.exists():
        print("  ! missing source %s" % src)
        return False

    if dest.is_symlink() and dest.resolve() == src.resolve() and not copy:
        print("  ok      %s" % dest)
        return True

    if dest.exists() or dest.is_symlink():
        backup = dest.with_name("%s.bak.%s" % (dest.name, time.strftime("%Y%m%d-%H%M%S")))
        print("  backup  %s -> %s" % (dest, backup.name))
        if not dry_run:
            dest.rename(backup)

    print("  %s %s -> %s" % ("copy   " if copy else "link   ", dest, src))
    if not dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if copy:
            shutil.copy2(str(src), str(dest))
        else:
            dest.symlink_to(src)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("packages", nargs="*", help="packages to install (default: all)")
    parser.add_argument("-n", "--dry-run", action="store_true", help="show what would be done")
    parser.add_argument("--copy", action="store_true", help="copy instead of symlink")
    parser.add_argument("--list", action="store_true", help="list packages and exit")
    args = parser.parse_args()

    if args.list:
        for name, pkg in PACKAGES.items():
            for src, dest in pkg["files"]:
                print("%-10s %s -> ~/%s" % (name, src, dest))
        return 0

    unknown = [p for p in args.packages if p not in PACKAGES]
    if unknown:
        parser.error("unknown package(s): %s (known: %s)" % (", ".join(unknown), ", ".join(PACKAGES)))

    ok = True
    for name in args.packages or list(PACKAGES):
        pkg = PACKAGES[name]
        print("==> %s" % name)
        pkg_ok = all([install_file(REPO / s, HOME / d, args.copy, args.dry_run) for s, d in pkg["files"]])
        if pkg_ok and pkg.get("post"):
            pkg["post"](args.dry_run)
        ok = ok and pkg_ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
