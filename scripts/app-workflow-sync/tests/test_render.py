"""Self-test for render.py: python3 -m unittest discover -s scripts/app-workflow-sync/tests"""
import os
import sys
import tempfile
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render  # noqa: E402

PIN = 'a' * 40


def load(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as fh:
        return yaml.safe_load(fh)


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.files = render.render(load('dossiq.workflow-sync.yml'), PIN)
        self.ci = yaml.safe_load(self.files['ci.yml'])

    def test_four_callers_and_nothing_else(self):
        self.assertEqual(sorted(self.files), ['ci.yml', 'mirror.yml', 'release.yml', 'resolve-review-threads.yml'])

    def test_resolve_review_threads_listens_for_reviews_only(self):
        doc = yaml.safe_load(self.files['resolve-review-threads.yml'])
        self.assertEqual(doc[True], {'pull_request_review_comment': {'types': ['created']},
                                     'pull_request_review': {'types': ['submitted']}})
        self.assertEqual(doc['permissions'], {'contents': 'write', 'pull-requests': 'write'})

    def test_required_check_job_ids_are_kept(self):
        # ADR-141 Decision 3: `quality / ...` and `branch-protection / check-branch`.
        jobs = self.ci['jobs']
        self.assertTrue(jobs['quality']['uses'].startswith('ConductionNL/.github/.github/workflows/quality.yml@'))
        self.assertTrue(jobs['branch-protection']['uses'].startswith('ConductionNL/.github/.github/workflows/branch-protection.yml@'))

    def test_every_call_pins_the_same_commit(self):
        for name, text in self.files.items():
            for doc_job in yaml.safe_load(text)['jobs'].values():
                if 'uses' in doc_job:
                    self.assertTrue(doc_job['uses'].endswith('@' + PIN), (name, doc_job['uses']))

    def test_only_main_and_stable_trigger(self):
        on = self.ci[True]  # PyYAML reads the key `on` as True
        self.assertEqual(on['push']['branches'], ['main', 'stable*'])
        self.assertEqual(on['pull_request']['branches'], ['main', 'stable*'])

    def test_quality_inputs_are_passed_verbatim(self):
        w = self.ci['jobs']['quality']['with']
        self.assertEqual(w['app-name'], 'dossiq')
        self.assertEqual(w['e2e-shards'], 8)
        self.assertEqual(w['php-test-versions'], '["8.3", "8.4"]')

    def test_checks_get_the_app_name_and_facts(self):
        self.assertEqual(self.ci['jobs']['checks']['with'], {'app-name': 'dossiq', 'l10n': True})

    def test_a_published_release_starts_beta_rc_and_stable(self):
        # The shared release workflow builds beta, rc and stable on branch-model main
        # only from the `release` event, so the caller must listen for it.
        doc = yaml.safe_load(self.files['release.yml'])
        self.assertEqual(doc[True]['release'], {'types': ['published']})
        job = doc['jobs']['release']
        self.assertEqual(job['if'], "github.event_name == 'release'")
        self.assertIn("'-beta.') && 'beta'", job['with']['release-type'])
        self.assertIn("'-rc.') && 'rc'", job['with']['release-type'])

    def test_release_inputs(self):
        rel = yaml.safe_load(self.files['release.yml'])['jobs']
        for job in ('unstable', 'release'):
            w = rel[job]['with']
            self.assertEqual(w['branch-model'], 'main')
            self.assertEqual(w['previous-app-id'], 'procest')

    def test_rejects_a_short_pin_and_a_missing_app(self):
        with self.assertRaises(ValueError):
            render.render(load('dossiq.workflow-sync.yml'), 'main')
        with self.assertRaises(ValueError):
            render.render({'quality': {}}, PIN)

    def test_rejects_an_unknown_checks_key(self):
        cfg = load('dossiq.workflow-sync.yml')
        cfg['checks']['jobs'] = ['quality']
        with self.assertRaises(ValueError):
            render.render(cfg, PIN)

    def test_every_checks_key_is_an_orchestrator_input(self):
        path = os.path.join(HERE, '..', '..', '..', '.github', 'workflows', 'ci.yml')
        with open(path, encoding='utf-8') as fh:
            inputs = yaml.safe_load(fh)[True]['workflow_call']['inputs']
        self.assertEqual(render.CHECKS_KEYS | {'app-name'}, set(inputs))

    def test_spec_validation_and_extra_checks_pass_through(self):
        cfg = load('dossiq.workflow-sync.yml')
        cfg['checks']['spec-validation'] = True
        cfg['checks']['extra-checks'] = ['check:manifest', 'check:registers']
        w = yaml.safe_load(render.render(cfg, PIN)['ci.yml'])['jobs']['checks']['with']
        self.assertIs(w['spec-validation'], True)
        self.assertEqual(w['extra-checks'], '["check:manifest", "check:registers"]')

    def test_issue_events_run_no_quality_and_cancel_nothing(self):
        self.assertEqual(self.ci[True]['issues']['types'], ['opened', 'labeled'])
        self.assertEqual(self.ci['jobs']['quality']['if'], "github.event_name != 'issues'")
        self.assertIn("github.event_name != 'issues'", self.ci['concurrency']['cancel-in-progress'])

    def test_checks_get_only_the_docs_secrets(self):
        # Never `secrets: inherit`: that would hand the signing and appstore keys to every leg.
        self.assertEqual(sorted(self.ci['jobs']['checks']['secrets']), ['CF_ACCOUNT_ID', 'CF_API_TOKEN'])

    def test_rejects_extra_checks_that_are_not_script_names(self):
        cfg = load('dossiq.workflow-sync.yml')
        cfg['checks']['extra-checks'] = ['']
        with self.assertRaises(ValueError):
            render.render(cfg, PIN)

    def test_deletions_spare_callers_and_keep_list(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ('ci.yml', 'code-quality.yml', 'l10n.yml', 'packages.yml', 'README.md'):
                open(os.path.join(d, n), 'w').close()
            self.assertEqual(render.deletions(d, ['packages.yml']), ['code-quality.yml', 'l10n.yml'])

    def test_deletions_never_touch_backport(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ('ci.yml', 'backport.yml', 'codeql.yml'):
                open(os.path.join(d, n), 'w').close()
            self.assertEqual(render.deletions(d, []), ['codeql.yml'])

    def test_nightly_cron_is_stable_daily_and_apart_from_the_weekly_slot(self):
        nightly = render.nightly_cron('dossiq').split()
        self.assertEqual(render.nightly_cron('dossiq'), render.nightly_cron('dossiq'))
        self.assertEqual(nightly[2:], ['*', '*', '*'])
        self.assertNotEqual(nightly[1], render.weekly_cron('dossiq').split()[1])

    def test_cron_is_stable_and_weekly(self):
        self.assertEqual(render.weekly_cron('dossiq'), render.weekly_cron('dossiq'))
        self.assertEqual(len(render.weekly_cron('dossiq').split()), 5)


if __name__ == '__main__':
    unittest.main()
