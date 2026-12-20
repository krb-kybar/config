# config

My dotfiles, plus `install.py`, which puts each one where it belongs in `$HOME`.

## Installing

```sh
./install.py              # install everything
./install.py i3mac        # install only the named packages
./install.py --dry-run    # show what would happen without changing anything
./install.py --copy       # copy files instead of symlinking them
./install.py --list       # list packages and where each file goes
```

How it works:

- **Symlinks by default.** Each file in `$HOME` is a link back to this directory, so you edit
  the dotfiles here and the changes take effect right away. No reinstall is needed.
- **Nothing is lost.** If a real file is already at the destination, it is renamed to
  `<name>.bak.<timestamp>` first.
- **Safe to re-run.** Links that are already correct are reported as `ok` and left alone.
- **Post-install hooks.** A package can run a step after it installs. For example, i3mac's step
  checks the config and reloads i3mac.
- Needs only the Python 3 that ships with macOS (3.9+). There are no dependencies.

### Adding a dotfile

Put the file in a folder named after the program, then add an entry to `PACKAGES` in `install.py`:

```python
PACKAGES = {
    "i3mac": {
        "files": [("i3mac/config", ".config/i3mac/config")],  # (path in repo, path under $HOME)
        "post": reload_i3mac,                                   # optional
    },
}
```

## Packages

### i3mac

| Repo file | Installed to |
|---|---|
| `i3mac/config` | `~/.config/i3mac/config` |

[i3mac](../i3mac) is an i3-style tiling window manager for macOS. Build and install the app with
`../i3mac/install.sh`, then run `./install.py i3mac` for the config.

After installing the config, the hook runs `i3mac --check-config`. If the config has no errors
and i3mac is running, it reloads it with `i3mac msg reload`. If i3mac isn't running, start it with
`open ~/Applications/i3mac.app`. You can also reload by hand at any time with `cmd+Shift+c`.

The config is a port of my Linux i3 config,
[bartushk/.vim `i3_config`](https://github.com/bartushk/.vim/blob/master/i3_config).
It keeps the same bindings where possible, with these changes:

**Modifier**

- `$mod` is **`cmd`**. It is the key in the same place as `alt` on a PC keyboard, so muscle
  memory from Linux carries over.

**Bindings moved so common Mac shortcuts keep working**

| Action | i3 (Linux) | i3mac | Why |
|---|---|---|---|
| Split vertical (`split v`) | `$mod+v` | `cmd+d` | So `cmd+v` still pastes |
| Fullscreen toggle | `$mod+f` | `cmd+Shift+d` | So `cmd+f` still searches |
| Resize mode | `$mod+r` | *removed* | So `cmd+r` still reloads etc. Resize by dragging the edge between two windows instead. |

**Linux-only programs, replaced with Mac equivalents**

| i3 (Linux) | i3mac | Notes |
|---|---|---|
| `$mod+Return` → `st` | Opens Terminal.app | |
| `$mod+i` → `dmenu_run` | Removed | Use Spotlight instead. |
| `$mod+Shift+e` → `i3-nagbar` exit prompt | macOS confirmation dialog, then `i3mac-msg exit` | |
| `$mod+u` → `i3lock` | `pmset displaysleepnow` | Locks only if "Require password after screen saver begins or display is turned off" is set to **Immediately**. |
| `setxkbmap -option ctrl:nocaps` | `hidutil` remap of Caps Lock to Control | The mapping lasts until reboot, so it is reapplied each time i3mac starts. |
| `new_window 1pixel` | `default_border pixel 1` | |
| `bar { i3status }` | Ignored | i3mac shows workspaces in the macOS menu bar. |
| (no gaps) | `gaps inner 0` / `gaps outer 0` | i3mac's default is 8px; set to 0 to match i3. |

**Current key bindings** (`cmd` = `$mod`)

| Keys | Action |
|---|---|
| `cmd+Return` | New Terminal window |
| `cmd+Shift+q` | Close the focused window |
| `cmd+h/j/k/l` or arrows | Move focus |
| `cmd+Shift+h/j/k/l` or arrows | Move the window |
| `cmd+d` | Split vertical (the next window opens below) |
| `cmd+Shift+d` | Fullscreen toggle |
| `cmd+s` / `cmd+w` / `cmd+e` | Stacked / tabbed / toggle split layout |
| `cmd+Shift+space` | Floating toggle |
| `cmd+space` | Switch focus between tiling and floating windows |
| `cmd+a` | Focus parent container |
| `cmd+1..0` | Switch to workspace 1..10 |
| `cmd+Shift+1..0` | Move the window to workspace 1..10 |
| `option+Shift+1/2/3` | Move the current workspace to monitor 1/2/3 (numbered left to right) |
| `cmd+Shift+c` | Reload the config |
| `cmd+Shift+r` | Restart i3mac (reload and rescan windows) |
| `cmd+Shift+e` | Exit i3mac (asks first) |
| `cmd+u` | Turn the display off (locks the screen) |

**Known conflicts.** While i3mac runs, it takes over every key it binds, so these macOS
shortcuts don't work:

- `cmd+space`: Spotlight. Give Spotlight another shortcut in System Settings → Keyboard → Keyboard Shortcuts.
- `cmd+s` (save), `cmd+w` (close), `cmd+e`, `cmd+a` (select all), `cmd+h` (hide), `cmd+1–0` (switch tabs).
