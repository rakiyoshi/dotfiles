import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class KubeconfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.env = dict(os.environ, HOME=str(self.home))
        self.env.pop('KUBECONFIG', None)

    def run_environment(self, command='print -r -- "${KUBECONFIG-unset}"'):
        source = 'source ' + shlex.quote(str(REPO / 'home/.config/zsh/environment.zsh'))
        result = subprocess.run([shutil.which('zsh'), '-dfc', source + '; ' + command],
                                env=self.env, cwd=self.home, capture_output=True,
                                text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        return result.stdout.rstrip('\n')

    def test_discovers_files_in_order_and_excludes_backups_and_directories(self):
        kube = self.home / '.kube'
        clusters = kube / 'clusters'
        clusters.mkdir(parents=True)
        names = ['config', 'a.yaml', 'with spaces.yaml', 'b.yml',
                 'clusters/c.yaml', 'clusters/d.yml']
        for name in names + ['config.bak', 'ignored.yaml.bak', 'clusters/ignored.txt']:
            (kube / name).write_text('apiVersion: v1\n')
        (kube / 'directory.yaml').mkdir()
        (kube / 'linked.yaml').symlink_to(kube / 'a.yaml')
        (kube / 'broken.yaml').symlink_to(kube / 'missing')
        expected = [kube / name for name in
                    ['config', 'a.yaml', 'linked.yaml', 'with spaces.yaml', 'b.yml',
                     'clusters/c.yaml', 'clusters/d.yml']]
        self.assertEqual(self.run_environment(), ':'.join(map(str, expected)))

    def test_explicit_config_is_preserved(self):
        kube = self.home / '.kube'
        kube.mkdir()
        (kube / 'auto.yaml').write_text('apiVersion: v1\n')
        self.env['KUBECONFIG'] = '/custom/one.yaml:/custom/two.yaml'
        self.assertEqual(self.run_environment(), self.env['KUBECONFIG'])

    def test_empty_config_discovers_split_files_without_default_config(self):
        kube = self.home / '.kube'
        kube.mkdir()
        config = kube / 'homelab.yaml'
        config.write_text('apiVersion: v1\n')
        for value in (None, ''):
            with self.subTest(value=value):
                if value is None:
                    self.env.pop('KUBECONFIG', None)
                else:
                    self.env['KUBECONFIG'] = value
                output = self.run_environment('sh -c \'printf "%s\\n" "$KUBECONFIG"\'')
                self.assertEqual(output, str(config))

    def test_no_files_keeps_default_lookup(self):
        self.assertEqual(self.run_environment(), 'unset')
        (self.home / '.kube').mkdir()
        self.assertEqual(self.run_environment(), 'unset')
        self.env['KUBECONFIG'] = ''
        self.assertEqual(self.run_environment(), '')


if __name__ == '__main__':
    unittest.main()
