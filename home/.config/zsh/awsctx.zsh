# kubectx-style AWS profile switcher. AWS_PROFILE is per shell, so this must be a function.
#   awsctx           pick with fzf (or list, current marked with *)
#   awsctx NAME      switch to NAME
#   awsctx -         return to the previous profile
#   awsctx -u        unset AWS_PROFILE

# Read section names directly: `aws configure list-profiles` is too slow for completion.
_awsctx_profiles() {
  emulate -L zsh -o extendedglob
  local file line
  for file in "${AWS_CONFIG_FILE:-$HOME/.aws/config}" \
              "${AWS_SHARED_CREDENTIALS_FILE:-$HOME/.aws/credentials}"; do
    [[ -r $file ]] || continue
    while IFS= read -r line; do
      line=${${line##[[:space:]]#}%%[[:space:]]#}
      case $line in
        '[default]') print -r -- default ;;
        '[profile '*']') line=${line#\[profile }; print -r -- ${${line%\]}##[[:space:]]#} ;;
        # Credentials files have no prefix; config's other section kinds do.
        '['*' '*']') ;;
        '['*']') [[ $file == ${AWS_CONFIG_FILE:-$HOME/.aws/config} ]] || print -r -- ${${line#\[}%\]} ;;
      esac
    done < $file
  done | awk '!seen[$0]++'
}

awsctx() {
  emulate -L zsh
  local target current=${AWS_PROFILE:-}
  local -a profiles
  case ${1-} in
    -h|--help)
      print 'usage: awsctx [NAME | - | -u]'; return ;;
    -u|--unset)
      [[ -z $current ]] || typeset -g _AWSCTX_PREVIOUS=$current
      unset AWS_PROFILE; return ;;
    -)
      target=${_AWSCTX_PREVIOUS:-}
      [[ -n $target ]] || { print -u2 'awsctx: no previous profile'; return 1; } ;;
    '')
      profiles=(${(f)"$(_awsctx_profiles)"})
      if (( $+commands[fzf] )) && [[ -t 0 && -t 1 ]]; then
        target=$(print -rl -- $profiles | fzf --height=40% --reverse \
          --prompt="aws${current:+ ($current)}> ") || return 0
      else
        local p
        for p in $profiles; do
          [[ $p == $current ]] && print -r -- "* $p" || print -r -- "  $p"
        done
        return
      fi ;;
    -*)
      print -u2 "awsctx: unknown option: $1"; return 1 ;;
    *)
      target=$1 ;;
  esac
  if (( ! ${${(f)"$(_awsctx_profiles)"}[(Ie)$target]} )); then
    print -u2 "awsctx: no such profile: $target"; return 1
  fi
  [[ -z $current || $current == $target ]] || typeset -g _AWSCTX_PREVIOUS=$current
  export AWS_PROFILE=$target
}

_awsctx() { compadd -- ${(f)"$(_awsctx_profiles)"}; }
(( ! $+functions[compdef] )) || compdef _awsctx awsctx
