import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class CliCompletionTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('DOTFILES_TEST_PLUGIN_DATA'),
                         'Set DOTFILES_TEST_PLUGIN_DATA to installed plugin data')
    def test_official_kubectx_completion_lists_contexts(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            commands = home / 'bin'
            commands.mkdir()
            kubectl = commands / 'kubectl'
            kubectl.write_text('#!/bin/sh\n'
                               '[ "$*" = "config get-contexts --output=name" ] || exit 1\n'
                               'printf "%s\\n" staging production\n')
            kubectl.chmod(0o755)
            env = dict(os.environ, HOME=tmp, PATH=str(commands) + ':/usr/bin:/bin',
                       XDG_CONFIG_HOME=str(REPO / 'home/.config'),
                       XDG_DATA_HOME=os.environ['DOTFILES_TEST_PLUGIN_DATA'],
                       XDG_CACHE_HOME=str(home / 'cache'), DOTFILES_SSH_AGENT_RELAY='0')
            command = 'source ' + shlex.quote(str(REPO / 'home/.zshrc'))
            command += '\n[[ ${_comps[kubectx]} == _kubectx.zsh ]] || exit 1'
            # Capture the candidates passed by the actual upstream completion.
            command += '\n_arguments() { print -rl -- "$@"; }\n_kubectx.zsh'
            result = subprocess.run([shutil.which('zsh'), '-dfic', command],
                                    env=env, cwd=tmp, capture_output=True,
                                    text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("'staging'", result.stdout)
            self.assertIn("'production'", result.stdout)

    def test_completion_with_and_without_cli_tools_after_mise_activation(self):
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
                    (tools / 'aws_completer').symlink_to(shutil.which('uname'))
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
                command += '\nprint -r -- "aws=${_comps[aws]-}"'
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
                aws = '_bash_complete -C aws_completer' if installed else ''
                self.assertIn(f'aws={aws}\n', result.stdout)
                expected = 'completion=_kubectl\n' if installed else 'completion=\n'
                self.assertIn(expected, result.stdout)
                self.assertEqual('completion-loaded\n' in result.stdout, installed)
