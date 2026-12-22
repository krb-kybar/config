#!/usr/bin/env python3
"""Install the dotfiles in this repo into their places in $HOME.

Each dotfile is symlinked into place, so edits in this repo take effect right away.
An existing file that is not already our link is moved aside to <name>.bak.<timestamp>.
Programs a package needs are installed with Homebrew first; Homebrew itself is installed
if it is missing.

    ./install.py                 install everything
    ./install.py staggerd           install only the named packages
    ./install.py --dry-run       show what would happen
    ./install.py --copy          copy files instead of symlinking
    ./install.py --no-brew       skip Homebrew (no programs are installed)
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


def reload_staggerd(dry_run):
    """Check the new config and reload staggerd if it is running."""
    staggerd = shutil.which("staggerd") or str(HOME / ".local/bin/staggerd")
    if not os.path.exists(staggerd):
        print("  staggerd is not installed; build it with ../staggerd/install.sh")
        return
    if dry_run:
        print("  would check the config and reload staggerd")
        return
    check = subprocess.run([staggerd, "--check-config"], capture_output=True, text=True)
    print("  " + (check.stdout.strip() or check.stderr.strip()).replace("\n", "\n  "))
    if check.returncode != 0:
        print("  config has errors; not reloading")
        return
    if subprocess.run(["pgrep", "-x", "staggerd"], capture_output=True).returncode == 0:
        reload = subprocess.run([staggerd, "msg", "reload"], capture_output=True, text=True)
        if reload.returncode == 0:
            print("  reloaded running staggerd")
        else:
            print("  reload failed: %s" % (reload.stdout + reload.stderr).strip())


BREW_PATHS = ["/opt/homebrew/bin/brew", "/usr/local/bin/brew"]
BREW_INSTALLER = "https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh"


def find_brew():
    for path in BREW_PATHS:
        if os.path.exists(path):
            return path
    return shutil.which("brew")


def ensure_brew(dry_run):
    """Return the path to brew, installing Homebrew first if it is missing."""
    brew = find_brew()
    if not brew:
        print("==> homebrew")
        if dry_run:
            print("  would install Homebrew from %s" % BREW_INSTALLER)
            return None
        print("  installing Homebrew (it asks for your password)")
        script = subprocess.run(["curl", "-fsSL", BREW_INSTALLER], capture_output=True, text=True, check=True).stdout
        subprocess.run(["/bin/bash", "-c", script], check=True)
        brew = find_brew()
        if not brew:
            sys.exit("Homebrew installed, but brew was not found in %s" % " or ".join(BREW_PATHS))
    # So that hooks below find the programs brew installs.
    bindir = os.path.dirname(brew)
    os.environ["PATH"] = bindir + os.pathsep + os.environ.get("PATH", "")
    return brew


def brew_install(brew, formulas, dry_run):
    print("==> brew")
    installed = set()
    if brew:
        out = subprocess.run([brew, "list", "--formula", "-1"], capture_output=True, text=True).stdout
        installed = set(out.split())
    missing = [f for f in formulas if f not in installed]
    for f in formulas:
        if f in installed:
            print("  ok      %s" % f)
    if not missing:
        return True
    print("  install %s" % " ".join(missing))
    if dry_run:
        return True
    return subprocess.run([brew, "install"] + missing).returncode == 0


def setup_nvim(dry_run):
    """Give UltiSnips a Python with pynvim, then install the plugins."""
    data = HOME / ".local/share/nvim"
    venv = data / "venv"
    if dry_run:
        print("  would create %s with pynvim" % venv)
        print("  would install plugins with: nvim --headless '+Lazy! sync' +qa")
        return
    if not (venv / "bin/python3").exists():
        python = shutil.which("python3")
        if not python:
            print("  ! python3 not found; UltiSnips will not work")
        else:
            print("  creating %s" % venv)
            subprocess.run([python, "-m", "venv", str(venv)], check=True)
    if (venv / "bin/python3").exists():
        subprocess.run([str(venv / "bin/python3"), "-m", "pip", "install", "--quiet", "--upgrade", "pynvim"])
        print("  pynvim installed")
    if not shutil.which("nvim"):
        print("  ! nvim not found; install it with brew, then run: nvim --headless '+Lazy! sync' +qa")
        return
    print("  installing plugins (language servers install on the first real start)")
    subprocess.run(["nvim", "--headless", "+Lazy! sync", "+qa"])
    print()


ZSHRC_LINE = '[ -f ~/.config/zsh/config.zsh ] && source ~/.config/zsh/config.zsh'


def source_from_zshrc(dry_run):
    """Make ~/.zshrc source config.zsh, once."""
    zshrc = HOME / ".zshrc"
    text = zshrc.read_text() if zshrc.exists() else ""
    if ZSHRC_LINE in text:
        print("  ok      ~/.zshrc sources config.zsh")
        return
    print("  append  source line to ~/.zshrc")
    if not dry_run:
        with zshrc.open("a") as f:
            f.write(("" if text.endswith("\n") or not text else "\n") + ZSHRC_LINE + "\n")
    print("  open a new shell, or run: source ~/.zshrc")


def tree(src_dir, dest_dir):
    """Map every file under src_dir (in the repo) to the same place under dest_dir."""
    return [(str(p.relative_to(REPO)), str(Path(dest_dir) / p.relative_to(REPO / src_dir)))
            for p in sorted((REPO / src_dir).rglob("*")) if p.is_file()]


# name -> files: list of (source in repo, destination in $HOME)
#         brew:  Homebrew formulas the package needs (optional)
#         post:  post-install hook (optional)
PACKAGES = {
    "staggerd": {
        "files": [("staggerd/config", ".config/staggerd/config")],
        "post": reload_staggerd,
    },
    "nvim": {
        "files": [("nvim/init.lua", ".config/nvim/init.lua")]
                 + tree("nvim/lua", ".config/nvim/lua")
                 + tree("nvim/UltiSnips", ".config/nvim/UltiSnips"),
        # git: plugins; ripgrep: telescope grep; node: pyright via mason
        "brew": ["neovim", "git", "ripgrep", "node"],
        "post": setup_nvim,
    },
    "tmux": {
        "files": [
            ("tmux/tmux.conf", ".tmux.conf"),
            ("bin/devi", ".local/bin/devi"),
            ("bin/tma", ".local/bin/tma"),
        ],
        "brew": ["tmux"],
    },
    "zsh": {
        "files": [("zsh/config.zsh", ".config/zsh/config.zsh")],
        "brew": ["fzf", "ripgrep"],
        "post": source_from_zshrc,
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
    parser.add_argument("--no-brew", action="store_true", help="don't install Homebrew or programs")
    args = parser.parse_args()

    if args.list:
        for name, pkg in PACKAGES.items():
            for src, dest in pkg["files"]:
                print("%-10s %s -> ~/%s" % (name, src, dest))
            if pkg.get("brew"):
                print("%-10s brew: %s" % (name, " ".join(pkg["brew"])))
        return 0

    unknown = [p for p in args.packages if p not in PACKAGES]
    if unknown:
        parser.error("unknown package(s): %s (known: %s)" % (", ".join(unknown), ", ".join(PACKAGES)))

    selected = args.packages or list(PACKAGES)
    ok = True

    formulas = []
    for name in selected:
        formulas += [f for f in PACKAGES[name].get("brew", []) if f not in formulas]
    if formulas and not args.no_brew:
        ok = brew_install(ensure_brew(args.dry_run), formulas, args.dry_run)

    for name in selected:
        pkg = PACKAGES[name]
        print("==> %s" % name)
        pkg_ok = all([install_file(REPO / s, HOME / d, args.copy, args.dry_run) for s, d in pkg["files"]])
        if pkg_ok and pkg.get("post"):
            pkg["post"](args.dry_run)
        ok = ok and pkg_ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
