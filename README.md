# config

My dotfiles, plus `install.py`, which puts each one where it belongs in `$HOME`.

## Installing

```sh
./install.py              # install everything
./install.py staggerd        # install only the named packages
./install.py --dry-run    # show what would happen without changing anything
./install.py --copy       # copy files instead of symlinking them
./install.py --list       # list packages and where each file goes
./install.py --no-brew    # link the dotfiles only; install no programs
```

How it works:

- **Symlinks by default.** Each file in `$HOME` is a link back to this directory, so you edit
  the dotfiles here and the changes take effect right away. No reinstall is needed.
- **Nothing is lost.** If a real file is already at the destination, it is renamed to
  `<name>.bak.<timestamp>` first.
- **Safe to re-run.** Links that are already correct are reported as `ok` and left alone.
- **Post-install hooks.** A package can run a step after it installs. For example, staggerd's step
  checks the config and reloads staggerd.
- **Installs the programs too.** A package can list Homebrew formulas, and those are installed
  first. If Homebrew is missing, its official installer runs first, which asks for your password.
- Needs only the Python 3 that ships with macOS (3.9+). There are no dependencies.

### Adding a dotfile

Put the file in a folder named after the program, then add an entry to `PACKAGES` in `install.py`:

```python
PACKAGES = {
    "staggerd": {
        "files": [("staggerd/config", ".config/staggerd/config")],  # (path in repo, path under $HOME)
        "brew": ["some-formula"],                               # optional
        "post": reload_staggerd,                                   # optional
    },
}
```

## Packages

### nvim

Neovim, with the config from [kyb-ar/.dot](https://github.com/kyb-ar/.dot) (`init.lua`, `lua/`,
`UltiSnips/`), installed to `~/.config/nvim`. Brew installs `neovim`, `git`, `ripgrep` (for
telescope's grep) and `node` (for the pyright language server).

The hook creates `~/.local/share/nvim/venv` with `pynvim` for UltiSnips, then installs the plugins
with `nvim --headless '+Lazy! sync' +qa`. Mason installs the language servers (clangd, pyright,
lua_ls) the first time you start nvim.

Differences from the original, so it works on current Neovim (0.11+) and current plugins:

- **lazy.nvim replaces packer.nvim.** packer is archived. Use `:Lazy` where you used `:PackerSync`.
- **lsp-zero is gone.** Its v3 branch is built on the lspconfig `setup()` API that current
  nvim-lspconfig and mason-lspconfig no longer have. `lua/lsp_custom.lua` uses Neovim's own
  `vim.lsp.config()` instead, and sets the same keys lsp-zero did (`K`, `gd`, `gr`, `gl`, `<F2>`
  rename, `<F4>` code action, `[d`/`]d`, …).
- `cmp-buffer` is added, so the `buffer` completion source works. UltiSnips expands
  snippets that come from completion.
- `<leader>sd` searches diagnostics. It used to run live grep.
- The empty `linters.lua` is dropped.

### tmux

| Repo file | Installed to |
|---|---|
| `tmux/tmux.conf` | `~/.tmux.conf` |
| `bin/devi` | `~/.local/bin/devi` |
| `bin/tma` | `~/.local/bin/tma` |

The prefix is **F10**. `Ctrl-h/j/k/l` moves between tmux panes and nvim splits.

- `devi [name]` starts a session with nvim in window 1 and three shells in window 2, then attaches.
  Without a name, the session gets the lowest free number (1, 2, …). If the session exists, it
  attaches to it.
- `tma` lists the sessions; `tma <name>` attaches to one. Inside tmux, both switch sessions
  instead of nesting.

### zsh

`zsh/config.zsh` is installed to `~/.config/zsh/config.zsh`, and the hook adds a line to
`~/.zshrc` that sources it. Your own `.zshrc` stays yours. It sets up Homebrew's `PATH`, puts
`~/.local/bin` on the `PATH`, sets `EDITOR=nvim`, uses emacs line editing, and loads fzf's key
bindings (brew installs `fzf`):

| Keys | Action |
|---|---|
| `Ctrl-R` | Search shell history |
| `Ctrl-T` | Insert file paths |
| `Alt-C` | cd into a directory (in Terminal.app, turn on Settings → Profiles → Keyboard → "Use Option as Meta key") |
| `**<Tab>` | fzf completion, e.g. `nvim **<Tab>` |

### staggerd

| Repo file | Installed to |
|---|---|
| `staggerd/config` | `~/.config/staggerd/config` |

[staggerd](../staggerd) is an i3-style tiling window manager for macOS. Build and install the app with
`../staggerd/install.sh`, then run `./install.py staggerd` for the config.

After installing the config, the hook runs `staggerd --check-config`. If the config has no errors
and staggerd is running, it reloads it with `staggerd msg reload`. If staggerd isn't running, start it with
`open ~/Applications/staggerd.app`. You can also reload by hand at any time with `cmd+Shift+c`.

The config is a port of my Linux i3 config,
[bartushk/.vim `i3_config`](https://github.com/bartushk/.vim/blob/master/i3_config).
It keeps the same bindings where possible, with these changes:

**Modifier**

- `$mod` is **`cmd`**. It is the key in the same place as `alt` on a PC keyboard, so muscle
  memory from Linux carries over.

**Bindings moved so common Mac shortcuts keep working**

| Action | i3 (Linux) | staggerd | Why |
|---|---|---|---|
| Split vertical (`split v`) | `$mod+v` | `cmd+d` | So `cmd+v` still pastes |
| Fullscreen toggle | `$mod+f` | `cmd+Shift+d` | So `cmd+f` still searches |
| Resize mode | `$mod+r` | *removed* | So `cmd+r` still reloads etc. Resize by dragging the edge between two windows instead. |

**Linux-only programs, replaced with Mac equivalents**

| i3 (Linux) | staggerd | Notes |
|---|---|---|
| `$mod+Return` → `st` | Opens Terminal.app | |
| `$mod+i` → `dmenu_run` | `launcher all` | staggerd's built-in dmenu-style launcher: applications and `$PATH` programs. |
| `$mod+Shift+e` → `i3-nagbar` exit prompt | macOS confirmation dialog, then `staggerd-msg exit` | |
| `$mod+u` → `i3lock` | `osascript` sending ctrl+cmd+q | Uses macOS's own Lock Screen shortcut; the display stays on. |
| `setxkbmap -option ctrl:nocaps` | `hidutil` remap of Caps Lock to Control | The mapping lasts until reboot, so it is reapplied each time staggerd starts. |
| `new_window 1pixel` | `default_border pixel 1` | |
| `bar { i3status }` | Ignored | staggerd shows workspaces in the macOS menu bar. |
| (no gaps) | `gaps inner 0` / `gaps outer 0` | staggerd's default is 8px; set to 0 to match i3. |

**Current key bindings** (`cmd` = `$mod`)

| Keys | Action |
|---|---|
| `cmd+Return` | New Terminal window |
| `cmd+Shift+q` | Close the focused window |
| `cmd+i` | Launcher (Return opens, Shift+Return runs the typed text as a shell command, Esc cancels) |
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
| `cmd+Shift+r` | Restart staggerd (reload and rescan windows) |
| `cmd+Shift+e` | Exit staggerd (asks first) |
| `cmd+u` | Lock the screen |

**Known conflicts.** While staggerd runs, it takes over every key it binds, so these macOS
shortcuts don't work:

- `cmd+space`: Spotlight. Give Spotlight another shortcut in System Settings → Keyboard → Keyboard Shortcuts.
- `cmd+s` (save), `cmd+w` (close), `cmd+e`, `cmd+a` (select all), `cmd+i` (italic, Get Info), `cmd+h` (hide), `cmd+1–0` (switch tabs).
