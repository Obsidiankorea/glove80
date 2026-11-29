#!/bin/bash
# Windows-style Home/End on macOS without Karabiner-Elements.
#  1. Installs ~/Library/KeyBindings/DefaultKeyBinding.dict (backs up an existing one)
#  2. Adds zsh Home/End/Delete bindings to ~/.zshrc_keyboard (or ~/.zshrc)
# Safe to run more than once.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
stamp="$(date +%Y%m%d%H%M%S)"

# 1. DefaultKeyBinding.dict
mkdir -p "$HOME/Library/KeyBindings"
dest="$HOME/Library/KeyBindings/DefaultKeyBinding.dict"
if [[ -f "$dest" ]] && ! cmp -s "$here/DefaultKeyBinding.dict" "$dest"; then
  cp "$dest" "$dest.bak.$stamp"
  echo "Backed up existing file to $dest.bak.$stamp"
fi
cp "$here/DefaultKeyBinding.dict" "$dest"
echo "Installed $dest"

# 2. zsh bindings
target="$HOME/.zshrc_keyboard"
[[ -f "$target" ]] || target="$HOME/.zshrc"
begin="# >>> home-end-keys (glove80 repo) >>>"
end="# <<< home-end-keys (glove80 repo) <<<"
if grep -qF "$begin" "$target" 2>/dev/null; then
  echo "zsh bindings already in $target"
else
  cp "$target" "$target.bak.$stamp" 2>/dev/null || true
  cat >> "$target" <<'ZSH'

# >>> home-end-keys (glove80 repo) >>>
# Home/End/Delete in zsh behave like Windows (line start/end, forward delete).
bindkey '^[[H'  beginning-of-line   # Home (xterm style)
bindkey '^[[F'  end-of-line         # End
bindkey '^[OH'  beginning-of-line   # Home (application mode)
bindkey '^[OF'  end-of-line         # End
bindkey '^[[1~' beginning-of-line   # Home (vt style)
bindkey '^[[4~' end-of-line         # End
bindkey '^[[3~' delete-char         # Delete
[[ -n "${terminfo[khome]-}" ]] && bindkey "${terminfo[khome]}" beginning-of-line
[[ -n "${terminfo[kend]-}"  ]] && bindkey "${terminfo[kend]}"  end-of-line
# <<< home-end-keys (glove80 repo) <<<
ZSH
  echo "Added zsh bindings to $target"
fi

cat <<'NOTE'

Done. Next:
  - Quit and reopen apps (Notes, Safari, Chrome, ...) so they pick up the key bindings.
  - Open a new terminal tab for the zsh bindings.
  - Terminal.app only: Settings > Profiles > (your profile) > Keyboard:
      Home -> Send Text: \033[H     End -> Send Text: \033[F
    (by default Terminal.app scrolls the window instead of sending Home/End to the shell)
  - iTerm2: Settings > Profiles > Keys > Key Mappings: Home -> Send Escape Sequence [H,
    End -> Send Escape Sequence [F (skip if Home/End already work).
NOTE
