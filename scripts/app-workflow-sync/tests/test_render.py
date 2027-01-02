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

    def test_release_passes_only_the_secrets_it_reads(self):
        # The shared release.yml declares these four; `secrets: inherit` would hand
        # the release jobs every secret of the app repository.
        self.assertNotIn('secrets: inherit', self.files['release.yml'])
        rel = yaml.safe_load(self.files['release.yml'])['jobs']
        names = ('FLEET_DISPATCH_TOKEN', 'NEXTCLOUD_SIGNING_KEY', 'NEXTCLOUD_SIGNING_CERT', 'NEXTCLOUD_APPSTORE_TOKEN')
        for job in ('unstable', 'release'):
            self.assertEqual(rel[job]['secrets'], {n: '${{ secrets.%s }}' % n for n in names})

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

    def test_deletions_spare_callers_app_workflows_and_the_keep_list(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ('ci.yml', 'code-quality.yml', 'l10n.yml', 'packages.yml', 'README.md',
                      'shacl-conformance.yml', 'einvoice-conformance.yml'):
                open(os.path.join(d, n), 'w').close()
            self.assertEqual(render.deletions(d, ['packages.yml']), [])

    def test_the_retired_triage_file_is_the_only_deletion(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ('ci.yml', 'issue-triage.yml', 'shacl-conformance.yml', 'einvoice-conformance.yml'):
                open(os.path.join(d, n), 'w').close()
            self.assertEqual(render.deletions(d, []), ['issue-triage.yml'])
            self.assertEqual(render.deletions(d, ['shacl-conformance.yml']), ['issue-triage.yml'])

    def test_triage_job_calls_issue_triage_at_the_pin(self):
        on = self.ci[True]
        self.assertEqual(on['issues'], {'types': ['opened', 'labeled']})
        job = self.ci['jobs']['triage']
        self.assertEqual(job['uses'], 'ConductionNL/.github/.github/workflows/issue-triage.yml@' + PIN)
        self.assertEqual(job['with']['app-name'], 'dossiq')
        self.assertEqual(job['secrets'], {'PROJECT_TOKEN': '${{ secrets.PROJECT_TOKEN }}'})
        self.assertEqual(job['permissions'], {'issues': 'write', 'contents': 'read'})

    def test_triage_assigns_nobody(self):
        # The b450b528 behaviour: no triage-assignee, so a new story is assigned to nobody.
        self.assertNotIn('triage-assignee', self.ci['jobs']['triage']['with'])
        cfg = load('dossiq.workflow-sync.yml')
        cfg['triage'] = {'triage-assignee': 'someone'}
        with self.assertRaises(ValueError):
            render.render(cfg, PIN)

    def test_an_issues_event_runs_only_the_triage_job(self):
        jobs = self.ci['jobs']
        self.assertEqual(jobs['triage']['if'],
                         "github.event_name == 'issues' || "
                         "(github.event_name == 'workflow_dispatch' && inputs.backlog-existing)")
        for name, job in jobs.items():
            if name == 'triage':
                continue
            cond = job.get('if', '')
            self.assertTrue("github.event_name != 'issues'" in cond
                            or cond == "github.event_name == 'pull_request'", (name, cond))

    def test_a_manual_run_can_triage_the_backlog(self):
        inputs = self.ci[True]['workflow_dispatch']['inputs']
        self.assertEqual(inputs['backlog-existing'], {'description': 'Also triage every existing untriaged open issue.',
                                                     'type': 'boolean', 'default': False})
        self.assertIn("inputs.backlog-existing", self.ci['jobs']['triage']['with']['backlog-existing'])
        # The orchestrator legs still run on a manual run.
        self.assertNotIn('workflow_dispatch', self.ci['jobs']['checks']['if'])
        self.assertNotIn('workflow_dispatch', self.ci['jobs']['quality']['if'])

    def test_issue_runs_do_not_cancel_each_other(self):
        self.assertIn("github.event_name == 'issues' && format('-{0}', github.run_id)", self.ci['concurrency']['group'])

    def test_a_renamed_app_keeps_its_frozen_triage_name(self):
        cfg = load('dossiq.workflow-sync.yml')
        cfg['quality']['app-name'] = 'versioniq'
        cfg['triage'] = {'app-name': 'app-versions'}
        ci = yaml.safe_load(render.render(cfg, PIN)['ci.yml'])
        self.assertEqual(ci['jobs']['triage']['with']['app-name'], 'app-versions')
        self.assertEqual(ci['jobs']['quality']['with']['app-name'], 'versioniq')

    def test_the_old_issue_triage_file_is_deleted_unless_kept(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ('ci.yml', 'issue-triage.yml', 'packages.yml'):
                open(os.path.join(d, n), 'w').close()
            self.assertEqual(render.deletions(d, load('dossiq.workflow-sync.yml')['keep']), ['issue-triage.yml'])
            self.assertEqual(render.deletions(d, ['packages.yml', 'issue-triage.yml']), [])

    def test_an_app_that_keeps_its_own_triage_file_gets_no_second_triage(self):
        cfg = load('dossiq.workflow-sync.yml')
        cfg['keep'].append('issue-triage.yml')
        text = render.render(cfg, PIN)['ci.yml']
        ci = yaml.safe_load(text)
        self.assertNotIn('triage', ci['jobs'])
        self.assertNotIn('issues', ci[True])
        self.assertNotIn('backlog-existing', ci[True]['workflow_dispatch']['inputs'])
        self.assertNotIn('TRIAGE', text)
        self.assertNotIn('TRIAGE', self.files['ci.yml'])

    def test_nightly_cron_is_stable_daily_and_apart_from_the_weekly_slot(self):
        nightly = render.nightly_cron('dossiq').split()
        self.assertEqual(render.nightly_cron('dossiq'), render.nightly_cron('dossiq'))
        self.assertEqual(nightly[2:], ['*', '*', '*'])
        self.assertNotEqual(nightly[1], render.weekly_cron('dossiq').split()[1])

    def test_cron_is_stable_and_weekly(self):
        self.assertEqual(render.weekly_cron('dossiq'), render.weekly_cron('dossiq'))
        self.assertEqual(len(render.weekly_cron('dossiq').split()), 5)


class PinCheckTest(unittest.TestCase):
    OLD = 'b' * 40
    NEW = 'c' * 40

    def app_dir(self, pin):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, 'ci.yml'), 'w', encoding='utf-8') as fh:
            fh.write(f'jobs:\n  quality:\n    uses: ConductionNL/.github/.github/workflows/quality.yml@{pin}\n')
        return d

    def test_an_older_run_pin_is_a_rollback(self):
        d = self.app_dir(self.NEW)
        found = render.rollback(d, self.OLD, '.', is_ancestor=lambda r, a, b: (a, b) == (self.OLD, self.NEW),
                                is_unknown=lambda r, sha: False)
        self.assertEqual(found, self.NEW)

    def test_a_newer_run_pin_is_not_a_rollback(self):
        d = self.app_dir(self.OLD)
        found = render.rollback(d, self.NEW, '.', is_ancestor=lambda r, a, b: False, is_unknown=lambda r, sha: False)
        self.assertIsNone(found)

    def test_the_same_pin_is_not_a_rollback(self):
        d = self.app_dir(self.NEW)
        self.assertIsNone(render.rollback(d, self.NEW, '.', is_ancestor=lambda r, a, b: True, is_unknown=lambda r, sha: True))

    def test_an_app_pin_the_checkout_has_never_seen_counts_as_newer(self):
        d = self.app_dir(self.NEW)
        found = render.rollback(d, self.OLD, '.', is_ancestor=lambda r, a, b: False, is_unknown=lambda r, sha: True)
        self.assertEqual(found, self.NEW)

    def test_an_app_without_a_synced_ci_is_never_skipped(self):
        self.assertIsNone(render.rollback(tempfile.mkdtemp(), self.OLD, '.'))

    def test_the_cli_skips_and_writes_nothing_for_a_rollback(self):
        import io
        import contextlib
        import subprocess
        repo = tempfile.mkdtemp()
        env = {**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
        subprocess.run(['git', 'init', '-q', repo], check=True)
        shas = []
        for n in range(2):
            subprocess.run(['git', '-C', repo, 'commit', '-q', '--allow-empty', '-m', str(n)], check=True, env=env)
            shas.append(subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip())
        existing = self.app_dir(shas[1])
        out = os.path.join(tempfile.mkdtemp(), 'out')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = render.main(['--config', os.path.join(HERE, 'dossiq.workflow-sync.yml'), '--pin', shas[0],
                                '--out', out, '--existing', existing, '--checkout', repo])
        self.assertEqual(code, 0)
        self.assertEqual(buf.getvalue().strip(), f'skip pin {shas[0]} is older than the app pin {shas[1]}')
        self.assertFalse(os.path.exists(out))


if __name__ == '__main__':
    unittest.main()
