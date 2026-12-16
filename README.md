# dotfiles

One repository for zsh, mise, Git, and Vim/Neovim configuration.
No homeshick, castles, asdf shell initialization, rbenv initialization, Prezto,
or shell plugin manager is required.

## Install

### macOS on Apple Silicon (M2)

Use a native arm64 Terminal session (`uname -m` should print `arm64`), not a
Rosetta session. The installer uses macOS's included `/bin/bash` and `/bin/zsh`;
no upgraded Bash or additional shell registration is required.

Install Xcode Command Line Tools if needed (`xcode-select --install`), then
install native [Homebrew](https://brew.sh/) in `/opt/homebrew`. With Homebrew
available, install the bootstrap/editor packages:

```sh
eval "$(/opt/homebrew/bin/brew shellenv)"
brew install python neovim git-lfs
```

The supported target is macOS 15 or newer on Apple Silicon, matching the native
arm64 CI runner and Homebrew's supported macOS baseline. CLI/runtime versions
are installed by mise; Homebrew supplies bootstrap and editor packages.
The installer initializes Homebrew before checking prerequisites, and zsh loads
its completions. WSL-only SSH relay code stays inactive on macOS.

### Ubuntu / WSL

On Ubuntu/WSL, install the prerequisites in your terminal:

```sh
sudo apt-get update
sudo apt-get install -y zsh git curl python3
```

### Both platforms

Clone this repository anywhere you intend to keep it permanently, then install:

```sh
git clone https://github.com/rakiyoshi/dotfiles.git ~/dotfiles
bash ~/dotfiles/install.sh --change-shell
```

The installer installs mise if needed, installs the pinned tools, links the
configuration from `home/`, and changes the login shell only when requested.
Existing configuration is moved into a timestamped backup under
`~/.local/state/dotfiles/backups/`. Files such as `~/.gitconfig.local`,
`~/.zshrc.local`, and `~/.vimrc_local` remain local and are not overwritten.
Do not run the installer with sudo.

### Migrate the old WSL setup

```sh
bash ~/dotfiles/install.sh --dry-run --migrate
bash ~/dotfiles/install.sh --migrate --change-shell
exec zsh -l
```

`--migrate` also backs up and retires the fish configuration, `~/.tool-versions`,
`~/.asdfrc`, and the legacy global Aqua configuration, so old settings cannot
override mise.
Project `.tool-versions` files continue to work, including `nodejs`/`golang`
aliases; `.ruby-version` and other configured idiomatic version files work too.

The old `~/.homesick`, `~/.asdf`, and `~/.rbenv` directories are retained as
rollback data and to avoid breaking pre-existing Python scripts or environments.
The new configuration does not source these managers. Edit and maintain only
this repository going forward. Do not delete old installations until you have
recreated any environments and packages that refer to their absolute paths.

### Tool versions

Current version pins live in `home/.config/mise/config.toml` and are updated by
Renovate. See `docs/` for historical migration versions and decisions.
Installations are native mise installs, independent of the old asdf runtimes.
Previously installed Ruby gems and Python packages are not automatically copied.

The global mise configuration pins GitHub CLI, ecspresso, AWS CLI, fzf, Actionlint,
ShellCheck, and the runtimes and tools listed in the configuration.

The first Go/Terraform version in each list is the default. Secondary versions
remain available as alternatives; Renovate updates only the primary versions.
Use a project's mise configuration to select a different version when needed.

mise can install tools through its built-in Aqua backend without a standalone
Aqua installation.
For projects that use standalone Aqua, install Aqua separately and run
`aqua install` in the project directory. Login and interactive zsh sessions
include `${AQUA_ROOT_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/aquaproj-aqua}/bin`
on PATH, after existing entries. The shell preserves `AQUA_ROOT_DIR` and
`AQUA_GLOBAL_CONFIG` when set. Use the installer without `--migrate` to keep
existing home-directory Aqua configuration.

To update a global runtime, for example Ruby:

```sh
mise use --global ruby@latest
```

Because `mise use` can replace a config symlink when writing, confirm the change
is in `~/dotfiles/home/.config/mise/config.toml` before committing; edit that file
and run `mise install` directly if you prefer.

## zsh

The shell uses [Starship](https://starship.rs/) with a compact two-line prompt:
cyan directory, purple Git branch, Git status, the Kubernetes context and namespace
in yellow (for example, `k8s:staging/default`), and the duration of commands that
take at least two seconds. Kubernetes information reflects context changes made
with `kubectx` and follows `KUBECONFIG`, falling back to `~/.kube/config` when unset; it is hidden
when no current context is available. The prompt character turns red when a command fails.
Username and hostname are hidden, including over SSH. No Nerd Font is required.

Git changes appear in brackets next to the branch, for example `git:main [!1+2?3]`:
`!1` (yellow) means one modified file with unstaged changes, `+2` (green) means
two staged additions/modifications, and `?3` (red) means three untracked files.
A file with both staged and unstaged changes contributes to both counts. Other Git status symbols,
such as deletions, renames, conflicts, and ahead/behind indicators, remain visible.
The brackets are hidden when there is no status to show.

[zsh-autosuggestions](https://github.com/zsh-users/zsh-autosuggestions) suggests
commands from history in gray (press Right Arrow to accept), and
[zsh-syntax-highlighting](https://github.com/zsh-users/zsh-syntax-highlighting)
colors commands as you type. Both are installed from pinned, checksum-verified
upstream archives under `~/.local/share/zsh/plugins`, with no extra Git
repositories or plugin manager. They are loaded only when installed;
syntax highlighting is loaded last. Starship is pinned and installed by mise.

[zsh-abbr](https://github.com/olets/zsh-abbr) provides fish-style abbreviations:
Space expands a short name visibly on the command line, and Enter expands and
runs it. Version 6.5.2 and its exact zsh-job-queue dependency are installed from
SHA-256-verified archives. Their files are checked before loading; startup does
not clone or fetch missing dependencies. Temporary state uses a private cache
directory under `~/.cache/zsh-abbr`.

For example:

```zsh
abbr gstatus='git status'
# Type gstatus followed by Space to see: git status
abbr erase gstatus
```

Definitions persist in `home/.config/zsh/abbreviations` through the linked
configuration directory. The plugin updates this tracked file when you add or
remove abbreviations; review and commit those edits to share them across machines.
Existing command names are protected: use `--force` only when you deliberately
want to override one. Ctrl-Space inserts a space without expanding.

The former shell aliases are now abbreviations: `l` → `ls`, `ll` → `ls -l`,
`la`/`al` → `ls -la`, and `cp` → `cp -i`. The `vim` → `nvim` abbreviation is
available when Neovim is installed. These expand visibly on Space or Enter.
`ls` uses terminal colors to distinguish directories and other file types on
Linux/WSL and macOS. This also applies to `l`, `ll`, `la`, and `al`.

The installer sets up the prompt and plugins automatically. To add them to an
already linked installation, run `bash ~/.local/share/dotfiles/install.sh`, then
`exec zsh -l`. Edit `home/.config/starship.toml` to customize the prompt.

When kubectl is installed, zsh loads its completion script after mise activation.
Tab completion works for both `kubectl` and the `k` alias.

The shell also has completion, shared history, the abbreviations
from the fish configuration, and mise/direnv activation. Go, Cargo, npm-global,
Deno, Neovim, and Codex paths are preserved. Machine settings can be added
to `~/.zshrc.local`; the previous `~/.zshrc_local` spelling is also supported.

[`kubectx`](https://github.com/ahmetb/kubectx) is pinned and installed by mise.
Run `mise install kubectx` to add it to an already linked installation, then use:

```sh
kubectx            # List available contexts
kubectx staging    # Switch to a context named staging
kubectx -          # Return to the previous context
```

The `kctx` alias runs `kubectx`, including its arguments and Tab completion.

Zsh uses the official kubectx v0.11.0 completion script, installed from a pinned,
SHA-256-verified source archive by `scripts/install-zsh-plugins.sh`. Type
`kubectx ` followed by Tab to complete context names. For an existing installation,
run `bash ~/.local/share/dotfiles/scripts/install-zsh-plugins.sh`, then `exec zsh -l`.

Context names come from the kubeconfig, not filenames. When `KUBECONFIG` is unset
or empty, zsh automatically builds a colon-separated list from existing
`~/.kube/config`, `~/.kube/*.yaml`, `~/.kube/*.yml`, and `.yaml`/`.yml` files in
`~/.kube/clusters/`, in that order. Directories and backup files are excluded.
An explicitly set, nonempty `KUBECONFIG` takes precedence. kubectl, kubectx, Tab
completion, and Starship all use the same list; the files stay separate.
If names overlap across files, the first definition wins. Use unique context,
cluster, and user names across the files. If no files exist, the default lookup
is unchanged. To rescan after adding files, run `unset KUBECONFIG; exec zsh -l`.
Switching updates the kubeconfig's current context, so shells using the same
configuration see the change too.

`awsctx` (alias `actx`) switches AWS profiles the same way. It sets `AWS_PROFILE`
in the current shell only, so other terminals keep their own profile:

```sh
awsctx             # Pick with fzf (pinned by mise), or list when not a terminal
awsctx staging     # Switch to the profile named staging
awsctx -           # Return to the previous profile
awsctx -u          # Unset AWS_PROFILE
```

Profile names, including Tab completion, come from the section headers of
`~/.aws/config` and `~/.aws/credentials` (or `AWS_CONFIG_FILE` and
`AWS_SHARED_CREDENTIALS_FILE`). The prompt shows the active profile and region in
orange (for example, `aws:staging/ap-northeast-1`); Starship hides it when the
profile has no credentials, SSO, or credential process configured.

On WSL, when `socat` and `npiperelay.exe` are present, `wsl-ssh-agent` reuses or
starts the Windows OpenSSH agent relay. Logs are in
`~/.cache/zsh/ssh-agent-relay.log`. It does not launch a duplicate healthy relay.
The Windows OpenSSH agent and npiperelay must already be configured.
Set `DOTFILES_SSH_AGENT_RELAY=0` to disable relay startup. When Docker Desktop's
system completion symlink is broken, Docker falls back to generic file completion
so `compinit` can still initialize the other installed completions.

Git preserves the current identity, aliases, SSH URL rewrite, and local include.
The GitHub credential helper uses `gh` on PATH instead of a version-specific
absolute Aqua installation path. No credential/token files are stored here.

## Ghostty

`home/.config/ghostty/config` is linked to `~/.config/ghostty/config`. It uses
0xProto Nerd Font Mono and the Monokai Pro theme, treats Option as Alt on macOS,
and binds Cmd-D / Cmd-Shift-D to split right / down. Install the font separately
(for example `brew install --cask font-0xproto-nerd-font`); reload the
configuration in Ghostty with Cmd-Shift-, after editing.

## Verify

Open a new terminal, then run:

```sh
zsh --version
mise doctor
mise ls
ruby --version
python --version
node --version
go version
terraform version
```

## Roll back

The installer prints the exact backup path and restore command:

```sh
python3 ~/dotfiles/scripts/link.py --restore ~/.local/state/dotfiles/backups/TIMESTAMP
# If needed, restore your previous login shell using its actual installed path:
# chsh -s /opt/homebrew/bin/fish   # macOS with Homebrew fish
# chsh -s /usr/bin/fish           # Ubuntu / WSL
```

Rollback restores the previous files and symlink targets, including the fish
configuration. It does not remove mise or the downloaded tools. Keep the old
castle checkouts until you no longer need rollback.

## Development

```sh
python3 -m unittest discover -s tests -v
for script in install.sh scripts/*.sh home/.local/bin/wsl-ssh-agent; do
  bash -n "$script"
done
for script in home/.zshrc home/.zprofile home/.zshenv home/.config/zsh/environment.zsh; do
  zsh -n "$script"
done
```

GitHub Actions runs installer/rollback tests on Ubuntu and native Apple Silicon
macOS using the latest runner images in
[`test.yaml`](.github/workflows/test.yaml). Separate
[`linux-tools.yaml`](.github/workflows/linux-tools.yaml) and
[`macos-tools.yaml`](.github/workflows/macos-tools.yaml) workflows install the
complete pinned toolset and plugins in an isolated home, then check zsh startup
and mise. The account's login shell is never changed by CI.
