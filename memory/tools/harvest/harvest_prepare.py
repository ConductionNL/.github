#!/usr/bin/env python3
"""Prepare a weekly harvest: back up memory, extract sessions older than a week, bin them.

Usage: harvest_prepare.py WORKDIR
Writes WORKDIR/extract/*.md, WORKDIR/batch-N.txt, WORKDIR/manifest.json and
WORKDIR/hub-catalogue.md. Exits 3 when there is nothing to harvest.
"""
import json
import os
import re
import sys
import tarfile
import time

HOME = os.path.expanduser('~')
MEMORY = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Overridable so the whole flow can be tested against a sandbox copy.
PROJECTS = os.environ.get('HARVEST_PROJECTS', os.path.join(HOME, '.claude', 'projects'))
COWORK = os.environ.get('HARVEST_COWORK', '/mnt/c/Users/ruben/AppData/Roaming/Claude/local-agent-mode-sessions')
BACKUPS = os.environ.get('HARVEST_BACKUPS', os.path.join(HOME, 'memory-backups'))
KEEP_BACKUPS = 8
AGE = 7 * 86400
BIN_BYTES = 700 * 1024
MAX_BINS = 8
ROUTERS = {'patterns', 'hub_tests-that-cannot-fail', 'hub_ci-lies', 'dead-gates', 'quality-tooling'}

sys.path.insert(0, os.path.join(MEMORY, 'tools'))
import memory_graph as mg  # noqa: E402


def newest_mtime(path):
	"""Latest mtime of a file or of anything inside a directory; broken links are skipped."""
	if not os.path.isdir(path):
		return os.lstat(path).st_mtime
	times = [os.lstat(path).st_mtime]
	for root, _, files in os.walk(path):
		times += [os.lstat(os.path.join(root, f)).st_mtime for f in files]
	return max(times)


def extract(src, out, title=''):
	"""Write the user and Claude text turns of a transcript; return the byte count."""
	rows, first, last = [], None, None
	with open(src, errors='replace') as h:
		for line in h:
			try:
				o = json.loads(line)
			except ValueError:
				continue
			ts = o.get('timestamp')
			first, last = first or ts, ts or last
			m = o.get('message') or {}
			if o.get('isSidechain'):
				continue
			role, c = m.get('role'), m.get('content')
			if role == 'user':
				t = c if isinstance(c, str) else '\n'.join(
					b.get('text', '') for b in c or [] if isinstance(b, dict) and b.get('type') == 'text')
				if t.strip() and not t.lstrip().startswith(('<system-reminder', '<task-notification', '<command-')):
					rows.append('USER: ' + t.strip()[:4000])
			elif role == 'assistant' and isinstance(c, list):
				t = '\n'.join(b.get('text', '') for b in c if b.get('type') == 'text')
				if t.strip():
					rows.append('CLAUDE: ' + t.strip()[:3000])
	text = f'# {title or "session"} {os.path.basename(src)} {first} .. {last}\n\n' + '\n\n'.join(rows)
	with open(out, 'w') as h:
		h.write(text)
	return len(text.encode())


def backup():
	os.makedirs(BACKUPS, exist_ok=True)
	path = os.path.join(BACKUPS, time.strftime('memory-%Y-%m-%d-%H%M-weekly.tgz'))
	with tarfile.open(path, 'w:gz') as t:
		t.add(MEMORY, arcname='memory')
	old = sorted(f for f in os.listdir(BACKUPS) if f.endswith('-weekly.tgz'))
	for f in old[:-KEEP_BACKUPS]:
		os.remove(os.path.join(BACKUPS, f))
	return path


def cli_sessions(now):
	"""(transcript, [paths to delete]) for every CLI session older than AGE."""
	out = []
	for project in sorted(os.listdir(PROJECTS)):
		pdir = os.path.join(PROJECTS, project)
		if not os.path.isdir(pdir):
			continue
		for f in sorted(os.listdir(pdir)):
			if not f.endswith('.jsonl'):
				continue
			jsonl = os.path.join(pdir, f)
			sdir = jsonl[:-6]
			paths = [jsonl] + ([sdir] if os.path.isdir(sdir) else [])
			if all(now - newest_mtime(p) > AGE for p in paths):
				out.append((jsonl, paths, ''))
	return out


def cowork_sessions(now):
	out = []
	if not os.path.isdir(COWORK):
		return out
	for root, _, files in os.walk(COWORK):
		for f in files:
			if not (f.startswith('local_') and f.endswith('.json')):
				continue
			meta_path = os.path.join(root, f)
			sdir = meta_path[:-5]
			paths = [meta_path] + ([sdir] if os.path.isdir(sdir) else [])
			if not all(now - newest_mtime(p) > AGE for p in paths):
				continue
			try:
				title = json.load(open(meta_path)).get('title', '')
			except ValueError:
				title = ''
			transcripts = [os.path.join(r, x) for r, _, xs in os.walk(os.path.join(sdir, '.claude', 'projects'))
				for x in xs if x.endswith('.jsonl') and '/subagents/' not in os.path.join(r, x)]
			for i, t in enumerate(transcripts):
				out.append((t, paths if i == 0 else [], f'Cowork session "{title}"'))
			if not transcripts:
				out.append((None, paths, title))
	return out


def catalogue(path):
	g = mg.Graph()
	rows = []
	for h in g.hubs():
		if mg.slug_of(h) in ROUTERS:
			continue
		m = re.search(r'\*\*Belongs here:\*\*\s*(.*)', g.body[h])
		rows.append(f'- {mg.slug_of(h)}: {g.description(h)} | belongs: {m.group(1).strip() if m else ""}')
	with open(path, 'w') as h:
		h.write('\n'.join(rows) + '\n')


def main(work):
	now = time.time()
	sessions = cli_sessions(now) + cowork_sessions(now)
	if not sessions:
		print('nothing older than 7 days')
		return 3
	os.makedirs(os.path.join(work, 'extract'), exist_ok=True)
	os.makedirs(os.path.join(work, 'updates'), exist_ok=True)
	print('backup:', backup())
	items = []
	for transcript, paths, title in sessions:
		if transcript is None:
			items.append({'extract': None, 'bytes': 0, 'delete': paths})
			continue
		name = re.sub(r'[^A-Za-z0-9_.-]', '_', os.path.basename(transcript))[:-6] + '.md'
		out = os.path.join(work, 'extract', name)
		items.append({'extract': name, 'bytes': extract(transcript, out, title), 'delete': paths})
	bins = [[0, []] for _ in range(MAX_BINS)]
	deferred = []
	for it in sorted((i for i in items if i['extract']), key=lambda i: -i['bytes']):
		target = min(bins, key=lambda b: b[0])
		if target[0] and target[0] + it['bytes'] > BIN_BYTES * 1.5:
			deferred.append(it)
			continue
		target[0] += it['bytes']
		target[1].append(it['extract'])
	bins = [b for b in bins if b[1]]
	for n, (_, names) in enumerate(bins, 1):
		with open(os.path.join(work, f'batch-{n}.txt'), 'w') as h:
			h.write('\n'.join('extract/' + x for x in names) + '\n')
	harvested = [i for i in items if i not in deferred]
	for it in deferred:
		os.remove(os.path.join(work, 'extract', it['extract']))
	manifest = {
		'created': time.strftime('%Y-%m-%dT%H:%M:%S'),
		'batches': len(bins),
		'deferred_to_next_week': len(deferred),
		'delete': sorted({p for i in harvested for p in i['delete']}),
	}
	with open(os.path.join(work, 'manifest.json'), 'w') as h:
		json.dump(manifest, h, indent=1)
	catalogue(os.path.join(work, 'hub-catalogue.md'))
	print(f'{len(harvested)} transcripts in {len(bins)} batches, {len(deferred)} deferred, '
		f'{len(manifest["delete"])} paths to delete after a green harvest')
	return 0


if __name__ == '__main__':
	sys.exit(main(sys.argv[1]))
