#!/usr/bin/env python3
"""Render an app's synced workflow callers (ADR-141 Decision 4).

    render.py --app <id> --config <app>/.github/workflow-sync.yml --pin <sha>
              --out <dir> [--existing <app>/.github/workflows]

Writes ci.yml, release.yml, mirror.yml and resolve-review-threads.yml into
--out. With --existing, prints
one line per retired workflow file the sync would delete there (`RETIRED`,
today issue-triage.yml, unless the config's `keep:` list names it), and exits 0.
An app's own workflows are never deleted, whether or not they are on `keep:`.
With --existing and --checkout (the .github checkout), an app whose ci.yml already
calls a newer `.github` commit than --pin is skipped: the script prints one line
`skip pin <pin> is older than the app pin <its pin>`, writes nothing and exits 0.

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
import os
import re
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, '..', '..', 'templates', 'app-workflows')
CALLERS = ('ci.yml', 'release.yml', 'mirror.yml', 'resolve-review-threads.yml')
CHECKS_KEYS = {'php-version', 'codeql-languages', 'l10n'}
TRIAGE_KEYS = {'app-name', 'project-number', 'project-owner'}
# The only files the sync deletes: workflows it once owned and has retired.
# An app's own workflow (conformance or speed checks) is never listed here.
RETIRED = ('issue-triage.yml',)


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
    keep = set(keep or [])
    present = set(os.listdir(existing_dir))
    return [n for n in RETIRED if n in present and n not in keep]


PIN_RE = re.compile(r'ConductionNL/\.github/\.github/workflows/[\w.-]+\.yml@([0-9a-f]{40})')


def app_pin(existing_dir):
    """The `.github` commit the app's synced ci.yml calls today, or None (no ci.yml or no pin)."""
    path = os.path.join(existing_dir, 'ci.yml')
    if not os.path.isfile(path):
        return None
    with open(path, encoding='utf-8') as fh:
        found = PIN_RE.search(fh.read())
    return found.group(1) if found else None


def git_ancestor(repo, older, newer):
    """True when `older` is an ancestor of `newer` in the checkout; False when it is not or a commit is unknown."""
    if older == newer:
        return False
    done = subprocess.run(['git', '-C', repo, 'merge-base', '--is-ancestor', older, newer],
                          capture_output=True, check=False)
    return done.returncode == 0


def unknown_commit(repo, sha):
    """True when the checkout does not hold the commit (so it is newer than the run's checkout)."""
    done = subprocess.run(['git', '-C', repo, 'cat-file', '-e', sha + '^{commit}'], capture_output=True, check=False)
    return done.returncode != 0


def rollback(existing_dir, pin, repo, is_ancestor=git_ancestor, is_unknown=unknown_commit):
    """The app's current pin when writing `pin` would roll it back, else None.

    A rollback is an app pin that the run's pin is an ancestor of, or one the
    run's checkout has never seen (it was made after this run's commit).
    """
    current = app_pin(existing_dir)
    if current is None or current == pin:
        return None
    if is_unknown(repo, current) or is_ancestor(repo, pin, current):
        return current
    return None


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--config', required=True)
    p.add_argument('--pin', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--existing')
    p.add_argument('--checkout', help='the .github checkout, for the pin comparison (with --existing)')
    a = p.parse_args(argv)
    with open(a.config, encoding='utf-8') as fh:
        config = yaml.safe_load(fh) or {}
    files = render(config, a.pin)
    if a.existing and a.checkout:
        newer = rollback(a.existing, a.pin, a.checkout)
        if newer:
            print(f'skip pin {a.pin} is older than the app pin {newer}')
            return 0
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
