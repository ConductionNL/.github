"""Self-test for bootstrap.py: python3 -m unittest discover -s scripts/app-workflow-sync/tests"""
import os
import sys
import tempfile
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import bootstrap  # noqa: E402
import render  # noqa: E402

QUALITY = """
name: Code Quality
on: [push]
jobs:
  quality:
    uses: ConductionNL/.github/.github/workflows/quality.yml@main
    with:
      app-name: exampleapp
      php-version: '8.3'
      enable-phpunit: true
      frontend-checks: '["check:manifest", "format"]'
"""
RELEASE = """
name: Release
on: [push]
jobs:
  beta:
    uses: ConductionNL/.github/.github/workflows/release.yml@main
    with:
      app-name: exampleapp
      previous-app-id: oldname
  stable:
    uses: ConductionNL/.github/.github/workflows/release.yml@main
    with:
      app-name: exampleapp
      previous-app-id: oldname
"""


class BootstrapTest(unittest.TestCase):
    def app(self, files):
        root = tempfile.mkdtemp()
        wf = os.path.join(root, '.github', 'workflows')
        os.makedirs(wf)
        for name, text in files.items():
            with open(os.path.join(wf, name), 'w', encoding='utf-8') as fh:
                fh.write(text)
        return root

    def test_facts_carried_over_verbatim(self):
        root = self.app({
            'code-quality.yml': QUALITY, 'release.yml': RELEASE, 'l10n.yml': 'on: [push]\n',
            'codeql.yml': 'x: 1\n', 'mirror-to-codeberg.yml': 'x: 1\n', 'packages.yml': 'x: 1\n',
            'backport.yml': 'x: 1\n',
        })
        config = bootstrap.bootstrap(root)
        self.assertEqual(config['quality'], yaml.safe_load(QUALITY)['jobs']['quality']['with'])
        self.assertEqual(config['checks'], {'l10n': True})
        self.assertEqual(config['release'], {'previous-app-id': 'oldname'})
        self.assertEqual(config['keep'], ['backport.yml', 'packages.yml'])

    def test_output_renders(self):
        root = self.app({'code-quality.yml': QUALITY})
        config = yaml.safe_load(bootstrap.dump(bootstrap.bootstrap(root)))
        self.assertNotIn('checks', config)
        self.assertNotIn('release', config)
        self.assertNotIn('keep', config)
        files = render.render(config, 'b' * 40)
        self.assertEqual(sorted(files), ['ci.yml', 'mirror.yml', 'release.yml'])

    def test_refuses_without_a_quality_call(self):
        root = self.app({'code-quality.yml': 'jobs:\n  lint:\n    runs-on: ubuntu-latest\n'})
        with self.assertRaises(LookupError):
            bootstrap.bootstrap(root)
        self.assertEqual(bootstrap.main(['--app-dir', root]), 2)

    def test_refuses_two_previous_app_ids(self):
        release = RELEASE.replace('previous-app-id: oldname\n  stable', 'previous-app-id: other\n  stable', 1)
        root = self.app({'code-quality.yml': QUALITY, 'release.yml': release})
        with self.assertRaises(LookupError):
            bootstrap.bootstrap(root)


if __name__ == '__main__':
    unittest.main()
