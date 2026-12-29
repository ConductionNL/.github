#!/usr/bin/env python3
"""Render an app's synced workflow callers (ADR-141 Decision 4).

    render.py --app <id> --config <app>/.github/workflow-sync.yml --pin <sha>
              --out <dir> [--existing <app>/.github/workflows]

Writes ci.yml, release.yml, mirror.yml and resolve-review-threads.yml into
--out. With --existing, prints
one line per workflow file the sync would delete there (every file that is not
one of the callers and not on the config's `keep:` list), and exits 0.

The config (the app's .github/workflow-sync.yml) holds facts only:

    quality:   {...}   # the `with:` of quality.yml, verbatim; app-name required
    checks:    {...}   # the `with:` of the orchestrator ci.yml (optional keys)
    release:   {...}   # extra `with:` for release.yml (e.g. previous-app-id)
    triage:    {...}   # the `with:` of issue-triage.yml (optional; app-name
                       # defaults to quality.app-name, e.g. versioniq's frozen
                       # `app-versions`)
    keep:      [...]   # workflow file names the sync leaves alone
"""
import argparse
import hashlib
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, '..', '..', 'templates', 'app-workflows')
CALLERS = ('ci.yml', 'release.yml', 'mirror.yml', 'resolve-review-threads.yml')
# Never deleted, whatever `keep:` says. backport.yml listens on
# pull_request_target and issue_comment with a write token; those events stay
# out of ci.yml, whose quality legs would otherwise run in that context. It
# moves only when it becomes organisation-level automation (ADR-141).
ALWAYS_KEEP = ('backport.yml',)
CHECKS_KEYS = {
    'php-version', 'codeql-languages', 'l10n', 'spec-validation', 'extra-checks',
    'scorecard', 'docs-cname', 'docs-hosts', 'docs-worker-name',
}
TRIAGE_KEYS = {'app-name', 'project-number', 'project-owner'}


def with_block(mapping, indent):
    """A YAML mapping as the body of a `with:` key, at the given indent."""
    if not mapping:
        raise ValueError('empty with: block')
    text = yaml.safe_dump(mapping, sort_keys=False, default_flow_style=False, width=1000, allow_unicode=True)
    return '\n'.join((' ' * indent + line) if line else line for line in text.rstrip('\n').split('\n'))


def weekly_cron(app):
    """A stable weekly slot per app, so 20 apps do not start at the same minute."""
    h = int(hashlib.sha1(app.encode()).hexdigest(), 16)
    return f'{h % 60} {1 + (h // 60) % 5} * * {(h // 300) % 7}'


def nightly_cron(app):
    """A stable nightly slot per app, in the evening so it never shares a run with the weekly slot."""
    h = int(hashlib.sha1(app.encode()).hexdigest(), 16)
    return f'{h % 60} {20 + (h // 60) % 4} * * *'


def triage_block(text, keep_it):
    """The template with its triage job kept or cut out, and the markers removed either way."""
    block = re.compile(r'\n *# @@TRIAGE_BEGIN@@\n(.*?) *# @@TRIAGE_END@@\n', re.S)
    return block.sub(lambda m: '\n' + m.group(1) if keep_it else '\n', text)


def render(config, pin):
    if not re.fullmatch(r'[0-9a-f]{40}', pin):
        raise ValueError('--pin must be a full 40-character commit sha')
    quality = dict(config.get('quality') or {})
    app = quality.get('app-name')
    if not app:
        raise ValueError('quality.app-name is required')
    if 'scope' in quality:
        raise ValueError('quality.scope is set by the template (auto, or the dispatch choice); remove it from the config')
    checks = {'app-name': app}
    extra = dict(config.get('checks') or {})
    unknown = set(extra) - CHECKS_KEYS
    if unknown:
        raise ValueError(f'unknown checks keys: {sorted(unknown)}')
    if 'extra-checks' in extra:
        # The orchestrator input is a string holding a JSON array of npm script names.
        scripts = extra['extra-checks']
        if isinstance(scripts, str):
            scripts = json.loads(scripts)
        if not isinstance(scripts, list) or not all(isinstance(x, str) and x for x in scripts):
            raise ValueError('checks.extra-checks must be a list of npm script names')
        extra['extra-checks'] = json.dumps(scripts)
    checks.update(extra)
    release = {'branch-model': 'main', 'app-name': app}
    release.update(config.get('release') or {})
    # No `triage-assignee` and no `backlog-existing`: triage assigns nobody,
    # and the template sets the backlog flag from the manual run's input.
    triage = {'app-name': app}
    extra = dict(config.get('triage') or {})
    unknown = set(extra) - TRIAGE_KEYS
    if unknown:
        raise ValueError(f'unknown triage keys: {sorted(unknown)}')
    triage.update(extra)

    values = {
        '@@QUALITY_WITH@@': with_block(quality, 6),
        '@@CHECKS_WITH@@': with_block(checks, 6),
        '@@RELEASE_WITH@@': with_block(release, 6),
        '@@TRIAGE_WITH@@': with_block(triage, 6),
        '@@CRON@@': weekly_cron(app),
        '@@NIGHTLY_CRON@@': nightly_cron(app),
        '@@PIN@@': pin,
    }
    # An app that still keeps its own issue-triage.yml gets no triage job, so
    # it never triages twice; dropping the file from `keep:` moves triage here.
    triage_here = 'issue-triage.yml' not in (config.get('keep') or [])
    out = {}
    for name in CALLERS:
        with open(os.path.join(TEMPLATES, name), encoding='utf-8') as fh:
            text = fh.read()
        text = triage_block(text, triage_here)
        for key, value in values.items():
            text = text.replace(key, value)
        left = re.findall(r'@@[A-Z_]+@@', text)
        if left:
            raise ValueError(f'{name}: unfilled placeholders {left}')
        yaml.safe_load(text)  # must parse
        out[name] = text
    return out


def deletions(existing_dir, keep):
    keep = set(keep or []) | set(ALWAYS_KEEP)
    names = sorted(n for n in os.listdir(existing_dir) if n.endswith(('.yml', '.yaml')))
    return [n for n in names if n not in CALLERS and n not in keep]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--config', required=True)
    p.add_argument('--pin', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--existing')
    a = p.parse_args(argv)
    with open(a.config, encoding='utf-8') as fh:
        config = yaml.safe_load(fh) or {}
    files = render(config, a.pin)
    os.makedirs(a.out, exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(a.out, name), 'w', encoding='utf-8') as fh:
            fh.write(text)
    if a.existing:
        for name in deletions(a.existing, config.get('keep')):
            print(f'delete {name}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
