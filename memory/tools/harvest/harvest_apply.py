#!/usr/bin/env python3
"""Apply harvest results to existing memories.

Usage:
  harvest_apply.py updates WORKDIR      append every `## <slug>` proposal in WORKDIR/updates/*.md
  harvest_apply.py merge KEEP DUP       fold leaf DUP into leaf KEEP, remove DUP, redirect its slug
  harvest_apply.py similar WORKDIR      list new leaves of this run that look like duplicates
"""
import os
import re
import sys

MEMORY = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(MEMORY, 'tools'))
import memory_graph as mg  # noqa: E402

HEADING = re.compile(r'^## (\S+)\s*$', re.M)
STOP = {'a', 'an', 'the', 'is', 'of', 'to', 'not', 'it', 'its', 'that', 'and', 'in', 'on', 'by', 'with',
	'be', 'can', 'for', 'when', 'so', 'as', 'or', 'are', 'from', 'at', 'this', 'every', 'one', 'but'}


def append(g, f, text):
	body = g.body[f]
	if text in body:
		return False
	if mg.MEMBERS_BEGIN in body:
		i = body.index(mg.MEMBERS_BEGIN)
		body = body[:i].rstrip('\n') + '\n\n' + text + '\n\n' + body[i:]
	else:
		body = body.rstrip('\n') + '\n\n' + text + '\n'
	mg.write(g, f, g.fm[f], body)
	return True


def updates(work):
	g = mg.Graph()
	udir = os.path.join(work, 'updates')
	applied, unresolved = 0, []
	for name in sorted(os.listdir(udir)) if os.path.isdir(udir) else []:
		parts = HEADING.split(open(os.path.join(udir, name)).read())
		for slug, text in zip(parts[1::2], parts[2::2]):
			text = re.sub(r'^Append:\s*\n', '', text.strip(), flags=re.M).strip()
			f = g.resolve(slug)
			if f is None or f == mg.INDEX or not text:
				unresolved.append(f'{name}: {slug}')
				continue
			if text.startswith('SUPERSEDED_BY:'):
				g.fm[f] = mg.set_meta(g.fm[f], 'superseded_by', text.split(':', 1)[1].strip())
				mg.write(g, f, g.fm[f], g.body[f])
				applied += 1
			elif append(g, f, text):
				applied += 1
	print(f'updates: {applied} applied, {len(unresolved)} unresolved')
	for u in unresolved:
		print('  unresolved:', u)
	return 1 if unresolved else 0


def merge(keep, dup):
	g = mg.Graph()
	fk, fd = g.resolve(keep), g.resolve(dup)
	if not fk or not fd or fk == fd or g.is_hub(fk) or g.is_hub(fd):
		print('merge: both must be distinct leaves')
		return 1
	text = f'**Merged from [[{mg.slug_of(fd)}]]:** {g.description(fd)}\n\n{g.body[fd].strip()}'
	append(g, fk, text)
	os.remove(os.path.join(mg.ROOT, fd))
	with open(mg.ALIASES, 'a', encoding='utf-8') as h:
		h.write(f'{mg.slug_of(fd)}\t{mg.slug_of(fk)}\n')
	print(f'merge: {mg.slug_of(fd)} folded into {mg.slug_of(fk)}')
	return 0


def similar(work):
	g = mg.Graph()
	marker = os.path.basename(os.path.normpath(work))
	new = [f for f in g.leaves() if marker in (mg.fm_value(g.fm[f], 'harvest_run', '  ') or '')]

	def words(f):
		return {w for w in re.findall(r'[a-z0-9]+', (mg.slug_of(f) + ' ' + g.description(f)).lower())
			if w not in STOP and len(w) > 2}
	pairs = []
	for a in new:
		for b in g.leaves():
			if a == b or (b in new and b < a):
				continue
			x, y = words(a), words(b)
			score = len(x & y) / max(1, len(x | y))
			if score > 0.3:
				pairs.append((score, mg.slug_of(a), mg.slug_of(b)))
	for s, a, b in sorted(pairs, reverse=True)[:40]:
		print(f'{s:.2f}  {a}  |  {b}')
	print(f'{len(new)} new leaves this run, {len(pairs)} candidate pairs')
	return 0


if __name__ == '__main__':
	cmd, args = sys.argv[1], sys.argv[2:]
	sys.exit({'updates': lambda: updates(args[0]), 'merge': lambda: merge(*args),
		'similar': lambda: similar(args[0])}[cmd]())
