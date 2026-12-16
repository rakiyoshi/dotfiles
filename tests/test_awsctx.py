import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class AwsctxTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        home = Path(self.tmp.name)
        (home / '.aws').mkdir()
        (home / '.aws/config').write_text(
            '[default]\nregion = ap-northeast-1\n'
            '[profile dev]\nsso_session = corp\n'
            '  [profile prod]  \n'
            '[sso-session corp]\nsso_region = ap-northeast-1\n'
            '[services s3]\n')
        (home / '.aws/credentials').write_text('[legacy]\n[dev]\n')
        self.env = dict(os.environ, HOME=str(home))
        for name in ('AWS_PROFILE', 'AWS_CONFIG_FILE', 'AWS_SHARED_CREDENTIALS_FILE'):
            self.env.pop(name, None)

    def run_zsh(self, command):
        source = 'source ' + shlex.quote(str(REPO / 'home/.config/zsh/awsctx.zsh'))
        result = subprocess.run([shutil.which('zsh'), '-dfc', source + '\n' + command],
                                env=self.env, capture_output=True, text=True, timeout=20)
        return result

    def test_lists_profiles_from_config_and_credentials_once(self):
        result = self.run_zsh('AWS_PROFILE=dev awsctx </dev/null')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         ['  default', '* dev', '  prod', '  legacy'])

    def test_switch_previous_unset_and_unknown(self):
        result = self.run_zsh('awsctx dev; awsctx prod; awsctx -; print -r -- $AWS_PROFILE\n'
                              'awsctx -u; print -r -- ${AWS_PROFILE-none}\n'
                              'awsctx -; print -r -- $AWS_PROFILE\n'
                              'awsctx corp || print -r -- "rejected $AWS_PROFILE"')
        self.assertEqual(result.stdout.splitlines(), ['dev', 'none', 'dev', 'rejected dev'])
        self.assertIn('no such profile: corp', result.stderr)


if __name__ == '__main__':
    unittest.main()
