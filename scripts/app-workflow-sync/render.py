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
CHECKS_KEYS = {'php-version', 'codeql-languages', 'l10n'}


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


FLEET_APPS = os.path.join(HERE, '..', '..', 'fleet-apps.json')
# The nightly window: 17:00 to 23:59 UTC, clear of the weekly slots (01:00 to
# 05:59), so a nightly never shares a run with the weekly one.
NIGHTLY_START_HOUR = 17
NIGHTLY_WINDOW_MINUTES = 7 * 60


def fleet_apps(path=FLEET_APPS):
    """The apps the sync renders for, sorted: the order that spaces their nightly slots."""
    try:
        with open(path, encoding='utf-8') as fh:
            return sorted(set(json.load(fh).get('main-branch') or []))
    except (OSError, ValueError):
        return []


def nightly_cron(app, fleet=None):
    """A stable nightly slot per app, spaced evenly over the evening window.

    A hash put 9 of the 20 apps between 21:05 and 21:37, so their nightly runs
    shared slow runners and failed on the request budget (.github#1197). Each
    app in fleet-apps.json now gets its own slot, the window divided by the
    number of apps (21 minutes apart for 20). An app that is not listed falls
    back to a hashed minute in the same window.
    """
    fleet = fleet_apps() if fleet is None else sorted(set(fleet))
    if app in fleet:
        offset = fleet.index(app) * (NIGHTLY_WINDOW_MINUTES // len(fleet))
    else:
        offset = int(hashlib.sha1(app.encode()).hexdigest(), 16) % NIGHTLY_WINDOW_MINUTES
    hour, minute = divmod(offset, 60)
    return f'{minute} {NIGHTLY_START_HOUR + hour} * * *'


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

    values = {
        '@@QUALITY_WITH@@': with_block(quality, 6),
        '@@CHECKS_WITH@@': with_block(checks, 6),
        '@@RELEASE_WITH@@': with_block(release, 6),
        '@@CRON@@': weekly_cron(app),
        '@@NIGHTLY_CRON@@': nightly_cron(app),
        '@@PIN@@': pin,
    }
    out = {}
    for name in CALLERS:
        with open(os.path.join(TEMPLATES, name), encoding='utf-8') as fh:
            text = fh.read()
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
