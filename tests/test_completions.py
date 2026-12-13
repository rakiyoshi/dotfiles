import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class KubectlCompletionTests(unittest.TestCase):
    def test_completion_with_and_without_kubectl_after_mise_activation(self):
        for installed in (False, True):
            with self.subTest(installed=installed), tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp)
                commands = home / 'bin'
                commands.mkdir()
                for name in ('mkdir', 'mv', 'uname'):
                    (commands / name).symlink_to(shutil.which(name))
                brew = commands / 'brew'
                brew.write_text('#!/bin/sh\nexit 0\n')
                brew.chmod(0o755)
                tools = home / 'tools'
                tools.mkdir()
                mise = commands / 'mise'
                mise.write_text('#!/bin/sh\n'
                                '[ "$*" = "activate zsh" ] || exit 1\n'
                                "echo 'path=(\"$HOME/tools\" $path)'\n")
                mise.chmod(0o755)
                if installed:
                    kubectl = tools / 'kubectl'
                    kubectl.write_text('#!/bin/sh\n'
                                       '[ "$*" = "completion zsh" ] || exit 1\n'
                                       "cat <<'ZSH'\n"
                                       '_kubectl() { print -r -- completion-loaded; }\n'
                                       'compdef _kubectl kubectl\n'
                                       'ZSH\n')
                    kubectl.chmod(0o755)
                    (commands / 'cat').symlink_to(shutil.which('cat'))
                command = 'source ' + shlex.quote(str(REPO / 'home/.zshrc'))
                command += '\nprint -r -- "alias=$aliases[k]"'
                command += '\nprint -r -- "completion=${_comps[kubectl]-}"'
                command += '\n(( ! $+functions[_kubectl] )) || _kubectl'
                env = dict(os.environ, HOME=tmp, PATH=str(commands),
                           HOMEBREW_PREFIX=str(home / 'homebrew'),
                           XDG_CONFIG_HOME=str(REPO / 'home/.config'),
                           XDG_DATA_HOME=str(home / 'data'),
                           XDG_CACHE_HOME=str(home / 'cache'),
                           DOTFILES_SSH_AGENT_RELAY='0')
                result = subprocess.run([shutil.which('zsh'), '-dfic', command],
                                        env=env, cwd=tmp, capture_output=True,
                                        text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, '')
                self.assertIn('alias=kubectl\n', result.stdout)
                expected = 'completion=_kubectl\n' if installed else 'completion=\n'
                self.assertIn(expected, result.stdout)
                self.assertEqual('completion-loaded\n' in result.stdout, installed)
