# Sourced from ~/.zshrc (install.py adds the line). Installed to ~/.config/zsh/config.zsh.

# Homebrew
if [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
elif [[ -x /usr/local/bin/brew ]]; then
  eval "$(/usr/local/bin/brew shellenv)"
fi

# ~/.local/bin holds devi and tma
typeset -U path
path=("$HOME/.local/bin" $path)

export VISUAL=nvim
export EDITOR="$VISUAL"

# Emacs line editing. zsh would pick vi mode because EDITOR is nvim. This must come before
# the fzf bindings below, because it resets the keymap.
bindkey -e

# fzf: Ctrl-T pastes a file path, Ctrl-R searches history, Alt-C cds into a directory,
# and **<Tab> completes paths with fzf.
if command -v fzf >/dev/null; then
  if command -v rg >/dev/null; then
    export FZF_DEFAULT_COMMAND='rg --files --hidden --glob "!.git"'
    export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
  fi
  source <(fzf --zsh)
fi

# Kybar's infrastructure commands
alias kybar='python3 ~/workspace/kybar/infrastructure/kybar.py'
