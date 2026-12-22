# config

My dotfiles, plus `install.py`, which puts each one where it belongs in `$HOME`.

## Installing

```sh
./install.py              # install everything
./install.py tmux        # install only the named packages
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
- **Post-install hooks.** A package can run a step after it installs. For example, zsh's step
  adds a line to `~/.zshrc` that sources the config.
- **Installs the programs too.** A package can list Homebrew formulas, and those are installed
  first. If Homebrew is missing, its official installer runs first, which asks for your password.
- Needs only the Python 3 that ships with macOS (3.9+). There are no dependencies.

### Adding a dotfile

Put the file in a folder named after the program, then add an entry to `PACKAGES` in `install.py`:

```python
PACKAGES = {
    "zsh": {
        "files": [("zsh/config.zsh", ".config/zsh/config.zsh")],  # (path in repo, path under $HOME)
        "brew": ["fzf", "ripgrep"],                               # optional
        "post": source_from_zshrc,                                # optional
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

Not installed from here any more. [staggerd](../i3mac) reads no config file: its config
is compiled into the binary and lives in `../i3mac/Sources/staggerd/BuiltinConfig.swift`.
Edit it there and run `../i3mac/install.sh`. The key bindings are listed in that repo's README.
