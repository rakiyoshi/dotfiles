[[ -o interactive ]] || return
source "${XDG_CONFIG_HOME:-$HOME/.config}/zsh/environment.zsh"

HISTFILE="$HOME/.zsh_history"
HISTSIZE=50000
SAVEHIST=50000
setopt APPEND_HISTORY SHARE_HISTORY HIST_IGNORE_DUPS HIST_IGNORE_SPACE
setopt AUTO_CD INTERACTIVE_COMMENTS
WORDCHARS=${WORDCHARS//\/}
bindkey -e
bindkey '^U' backward-kill-line
bindkey '^[[A' up-line-or-history
bindkey '^[[B' down-line-or-history

alias k='kubectl'
alias kctx='kubectx'
alias actx='awsctx'
if [[ "$OSTYPE" == darwin* ]]; then
  alias ls='ls -G'
else
  alias ls='ls --color=auto'
fi

_zsh_plugins="${XDG_DATA_HOME:-$HOME/.local/share}/zsh/plugins"
[[ ! -d "$_zsh_plugins/kubectx/current/completion" ]] || \
  fpath=("$_zsh_plugins/kubectx/current/completion" $fpath)
[[ ! -d "$_zsh_plugins/zsh-abbr/current/completions" ]] || \
  fpath=("$_zsh_plugins/zsh-abbr/current/completions" $fpath)
autoload -Uz compinit colors
mkdir -p "${XDG_CACHE_HOME:-$HOME/.cache}/zsh"
# Docker Desktop's completion link can dangle while its WSL distro is stopped.
# A valid earlier definition lets compinit skip that broken system entry.
if [[ -L /usr/share/zsh/vendor-completions/_docker && ! -e /usr/share/zsh/vendor-completions/_docker ]]; then
  fpath=("${XDG_CONFIG_HOME:-$HOME/.config}/zsh/completions" $fpath)
fi
compinit -d "${XDG_CACHE_HOME:-$HOME/.cache}/zsh/zcompdump"
source "${XDG_CONFIG_HOME:-$HOME/.config}/zsh/awsctx.zsh"
colors
zstyle ':completion:*' menu select
# Try case-insensitive prefixes first, then match anywhere in the name.
zstyle ':completion:*' matcher-list \
  'm:{a-zA-Z}={A-Za-z}' \
  '+l:|=* r:|=*'
# Keep the fallback anonymous too, even before Starship has been installed.
PROMPT='%F{cyan}%~%f %F{green}❯%f '
RPROMPT=''

# mise owns runtime selection. Do not initialize asdf or rbenv here.
if (( $+commands[mise] )); then
  eval "$(mise activate zsh)"
fi
if (( $+commands[aws_completer] )); then
  autoload -Uz bashcompinit
  bashcompinit
  complete -C aws_completer aws
fi
if (( $+commands[kubectl] )); then
  source <(kubectl completion zsh)
fi
if (( $+commands[direnv] )); then
  eval "$(direnv hook zsh)"
fi
if (( $+commands[starship] )); then
  eval "$(starship init zsh)"
fi

if [[ -t 0 ]]; then
  export GPG_TTY="$(tty)"
fi
if [[ "$(uname -r)" == *[Mm]icrosoft* ]]; then
  umask 022
  if [[ "${DOTFILES_SSH_AGENT_RELAY:-1}" == 1 ]] && (( $+commands[socat] && $+commands[npiperelay.exe] && $+commands[wsl-ssh-agent] )); then
    export SSH_AUTH_SOCK="$HOME/.ssh/agent.sock"
    wsl-ssh-agent
  fi
fi

[[ -r "$HOME/.google-cloud-sdk/completion.zsh.inc" ]] && source "$HOME/.google-cloud-sdk/completion.zsh.inc"
[[ -r "$HOME/.iterm2_shell_integration.zsh" ]] && source "$HOME/.iterm2_shell_integration.zsh"

# Machine-specific settings stay outside Git; accept the previous spelling too.
[[ -r "$HOME/.zshrc_local" ]] && source "$HOME/.zshrc_local"
[[ -r "$HOME/.zshrc.local" ]] && source "$HOME/.zshrc.local"

# Plugins are pinned source archives installed by scripts/install-zsh-plugins.sh.
if [[ -r "$_zsh_plugins/zsh-abbr/current/zsh-abbr.zsh" && \
      -r "$_zsh_plugins/zsh-abbr/current/zsh-job-queue/zsh-job-queue.zsh" ]]; then
  ABBR_USER_ABBREVIATIONS_FILE=${ABBR_USER_ABBREVIATIONS_FILE:-${XDG_CONFIG_HOME:-$HOME/.config}/zsh/abbreviations}
  ABBR_TMPDIR=${ABBR_TMPDIR:-${XDG_CACHE_HOME:-$HOME/.cache}/zsh-abbr}
  JOB_QUEUE_TMPDIR=${JOB_QUEUE_TMPDIR:-$ABBR_TMPDIR/job-queue}
  (umask 077; mkdir -p "$ABBR_TMPDIR" "$JOB_QUEUE_TMPDIR")
  source "$_zsh_plugins/zsh-abbr/current/zsh-abbr.zsh"
  # Keep the previous conditional Vim shortcut: only use Neovim when present.
  (( ! $+commands[nvim] )) || abbr --session --force --quiet vim='nvim'
fi
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=8'
ZSH_AUTOSUGGEST_STRATEGY=(available_history)

_zsh_autosuggest_strategy_available_history() {
  emulate -L zsh
  setopt EXTENDED_GLOB

  local pattern="${(b)1}*" entry command_name
  local -a command_words
  typeset -g suggestion=''
  if [[ -n ${ZSH_AUTOSUGGEST_HISTORY_IGNORE-} ]]; then
    pattern="($pattern)~($ZSH_AUTOSUGGEST_HISTORY_IGNORE)"
  fi

  for entry in "${(@)history[(R)$pattern]}"; do
    command_words=( "${(@z)entry}" )
    command_name=${(Q)command_words[1]}
    # Leave shell expressions and directories used by AUTO_CD eligible.
    if [[ -n $command_name && $command_name != *[^[:alnum:]_./+-]* && ! -d $command_name ]] &&
        ! builtin whence -- "$command_name" >/dev/null; then
      continue
    fi
    suggestion=$entry
    return
  done
}

[[ -r "$_zsh_plugins/zsh-autosuggestions/current/zsh-autosuggestions.zsh" ]] && \
  source "$_zsh_plugins/zsh-autosuggestions/current/zsh-autosuggestions.zsh"
# Syntax highlighting must load after other plugins and widget definitions.
[[ -r "$_zsh_plugins/zsh-syntax-highlighting/current/zsh-syntax-highlighting.zsh" ]] && \
  source "$_zsh_plugins/zsh-syntax-highlighting/current/zsh-syntax-highlighting.zsh"
unset _zsh_plugins
return 0
