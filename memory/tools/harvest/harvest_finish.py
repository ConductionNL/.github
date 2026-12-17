#!/usr/bin/env python3
"""Finish a weekly harvest: verify the graph, then delete what was harvested.

Usage: harvest_finish.py WORKDIR CLAUDE_EXIT_CODE
Deletes the manifest's paths, trims ~/.claude/history.jsonl to 7 days and removes
the extracts ONLY when the coordinator wrote WORKDIR/DONE, it exited 0, and
`memory_graph.py check` exits 0. Otherwise nothing is deleted.
"""
import json
import os
import shutil
import subprocess
import sys
import time

MEMORY = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOME = os.path.expanduser('~')
HISTORY = os.environ.get('HARVEST_HISTORY', os.path.join(HOME, '.claude', 'history.jsonl'))
AGE = 7 * 86400
ALLOWED_ROOTS = (os.environ.get('HARVEST_PROJECTS', os.path.join(HOME, '.claude', 'projects')).rstrip('/') + '/',
	os.environ.get('HARVEST_COWORK', '/mnt/c/Users/ruben/AppData/Roaming/Claude/local-agent-mode-sessions').rstrip('/') + '/')


def newest_mtime(path):
	if not os.path.isdir(path):
		return os.lstat(path).st_mtime
	times = [os.lstat(path).st_mtime]
	for root, _, files in os.walk(path):
		times += [os.lstat(os.path.join(root, f)).st_mtime for f in files]
	return max(times)


def trim_history(now):
	if not os.path.exists(HISTORY):
		return 0, 0
	lines = open(HISTORY).readlines()
	keep = []
	for line in lines:
		try:
			if json.loads(line).get('timestamp', 0) >= (now - AGE) * 1000:
				keep.append(line)
		except ValueError:
			continue
	tmp = HISTORY + '.tmp'
	with open(tmp, 'w') as h:
		h.writelines(keep)
	os.chmod(tmp, 0o600)
	os.replace(tmp, HISTORY)
	return len(lines), len(keep)


def notify(title, text):
	"""Toast on the Windows desktop; silently skipped when PowerShell is unreachable."""
	ps = '/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'
	if not os.path.exists(ps):
		return
	esc = lambda s: s.replace("'", "''").replace('\n', ' ')
	script = (
		"[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
		"$x = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
		f"$t = $x.GetElementsByTagName('text'); $t.Item(0).AppendChild($x.CreateTextNode('{esc(title)}')) > $null;"
		f"$t.Item(1).AppendChild($x.CreateTextNode('{esc(text)}')) > $null;"
		"$n = [Windows.UI.Notifications.ToastNotification]::new($x);"
		"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe').Show($n)"
	)
	try:
		subprocess.run([ps, '-NoProfile', '-Command', script], timeout=60, capture_output=True)
	except (OSError, subprocess.TimeoutExpired):
		pass


def main(work, claude_rc):
	now = time.time()
	log = []
	# Member lists are generated; another session writing a memory leaves them stale for a moment.
	subprocess.run([sys.executable, os.path.join(MEMORY, 'tools', 'memory_graph.py'), 'members'], capture_output=True)
	check = subprocess.run([sys.executable, os.path.join(MEMORY, 'tools', 'memory_graph.py'), 'check'],
		capture_output=True, text=True)
	log.append('## check\n```\n' + check.stdout.strip() + '\n```')
	done = os.path.exists(os.path.join(work, 'DONE'))
	ok = claude_rc == 0 and done and check.returncode == 0
	deleted, freed, skipped = 0, 0, []
	if ok:
		manifest = json.load(open(os.path.join(work, 'manifest.json')))
		for p in manifest['delete']:
			real = os.path.realpath(p)
			if not real.startswith(ALLOWED_ROOTS) or real == MEMORY or real.startswith(MEMORY + '/'):
				skipped.append(p + ' (outside the session stores)')
				continue
			if not os.path.lexists(p):
				continue
			if now - newest_mtime(p) <= AGE:
				skipped.append(p + ' (changed since the harvest started)')
				continue
			if os.path.isdir(p) and not os.path.islink(p):
				shutil.rmtree(p)
			else:
				os.remove(p)
			deleted += 1
		before, after = trim_history(now)
		shutil.rmtree(os.path.join(work, 'extract'), ignore_errors=True)
		log.append(f'## cleanup\n- deleted {deleted} session paths\n- history.jsonl {before} -> {after} prompts\n'
			f'- extracts removed\n' + ''.join(f'- kept: {s}\n' for s in skipped))
	else:
		why = []
		if claude_rc != 0:
			why.append(f'claude exited {claude_rc}')
		if not done:
			why.append('no DONE marker')
		if check.returncode != 0:
			why.append('memory_graph check is red')
		log.append('## cleanup SKIPPED\nNothing was deleted: ' + ', '.join(why) +
			'.\nExtracts kept in ' + os.path.join(work, 'extract') + ' (they may hold pasted secrets; delete after review).')
	with open(os.path.join(work, 'report.md'), 'a') as h:
		h.write('\n\n' + '\n\n'.join(log) + '\n')
	summary = ''
	try:
		summary = open(os.path.join(work, 'DONE')).read().strip().split('\n')[0][:180]
	except OSError:
		pass
	if ok:
		notify('Memory harvest done', (summary or 'Harvest complete') + f'. {deleted} old session paths cleared.')
	else:
		notify('Memory harvest FAILED', 'Nothing deleted. See ' + os.path.join(work, 'report.md'))
	print('\n\n'.join(log))
	return 0 if ok else 1


if __name__ == '__main__':
	sys.exit(main(sys.argv[1], int(sys.argv[2])))
