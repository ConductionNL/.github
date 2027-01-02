#!/usr/bin/env python3
"""Write an app's first .github/workflow-sync.yml from the workflows it has today (ADR-141 step 2b).

    bootstrap.py --app-dir <app checkout> [--out <file>]

Reads only facts that already exist in the app, so the first synced PR changes how the
workflows are laid out and not what they check:

    quality:  the `with:` of the job in code-quality.yml that calls quality.yml, verbatim
    checks:   l10n: true when the app has an l10n.yml
    release:  previous-app-id, when release.yml passes one to the reusable release workflow
    keep:     every workflow file the three callers do not replace, in name order

Without --out the config is printed. Exits 2 when the app has no code-quality.yml calling
quality.yml, because then there is no quality fact to carry over and nothing to bootstrap.
"""
import argparse
import os
import sys

import yaml

# Workflow files the synced callers (render.CALLERS) take over.
REPLACED = {
    'ci.yml', 'code-quality.yml', 'codeql.yml', 'l10n.yml', 'merge-hygiene.yml',
    'branch-protection.yml', 'release.yml', 'mirror.yml', 'mirror-to-codeberg.yml',
    'resolve-review-threads.yml',
}
QUALITY_CALL = 'ConductionNL/.github/.github/workflows/quality.yml@'
RELEASE_CALL = 'ConductionNL/.github/.github/workflows/release.yml@'


def _load(path):
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh) or {}


def _calls(doc, prefix):
    """The `with:` mappings of every job in a workflow that calls the given reusable workflow."""
    jobs = (doc or {}).get('jobs') or {}
    return [dict(job.get('with') or {}) for job in jobs.values()
            if isinstance(job, dict) and str(job.get('uses', '')).startswith(prefix)]


def bootstrap(app_dir):
    """The workflow-sync config for one app checkout, as a dict."""
    wf = os.path.join(app_dir, '.github', 'workflows')
    names = sorted(n for n in os.listdir(wf) if n.endswith(('.yml', '.yaml'))) if os.path.isdir(wf) else []
    if 'code-quality.yml' not in names:
        raise LookupError('no .github/workflows/code-quality.yml')
    quality = _calls(_load(os.path.join(wf, 'code-quality.yml')), QUALITY_CALL)
    if not quality:
        raise LookupError('code-quality.yml has no job calling quality.yml')
    if not quality[0].get('app-name'):
        raise LookupError('the quality.yml call has no app-name')

    config = {'quality': quality[0]}
    if 'l10n.yml' in names:
        config['checks'] = {'l10n': True}
    if 'release.yml' in names:
        previous = {c['previous-app-id'] for c in _calls(_load(os.path.join(wf, 'release.yml')), RELEASE_CALL)
                    if c.get('previous-app-id')}
        if len(previous) > 1:
            raise LookupError(f'release.yml passes more than one previous-app-id: {sorted(previous)}')
        if previous:
            config['release'] = {'previous-app-id': previous.pop()}
    keep = [n for n in names if n not in REPLACED]
    if keep:
        config['keep'] = keep
    return config


def dump(config):
    head = ("# ADR-141: the facts ConductionNL/.github's app-workflow-sync renders this app's ci.yml,\n"
            "# release.yml and mirror.yml from. Written by scripts/app-workflow-sync/bootstrap.py.\n")
    return head + yaml.safe_dump(config, sort_keys=False, default_flow_style=False, width=1000, allow_unicode=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--app-dir', required=True)
    parser.add_argument('--out')
    args = parser.parse_args(argv)
    try:
        text = dump(bootstrap(args.app_dir))
    except LookupError as e:
        print(f'bootstrap: {args.app_dir}: {e}', file=sys.stderr)
        return 2
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
