#!/bin/bash
# Usage: scripts/cloud-env/portal-shot.sh <site id> <path> <out.png> [client uid]
#   for example: SHOT_WIDTH=390 scripts/cloud-env/portal-shot.sh mijn-commonground /gebruikers-en-groepen /tmp/users.png pclient
#
# Full-page screenshot of a portaliq site page on the sandbox (ConductionNL/.github#1397), taken on the site's own
# host <site>.localhost that portal-site.sh binds. With a client uid it first signs in through the portal's own
# sign-in form as <uid>@example.com, the account portal-site.sh makes with PORTAL_CLIENT=<uid>, and takes the page in
# that same browser tab: the portal keeps its sign-in in the tab's sessionStorage, so a saved Nextcloud session
# (signed-in.sh) does not carry it. <path> is relative to the site, "/" for its start page.
# Width 1440 by default, SHOT_WIDTH for another (390 for the narrow board); SHOT_WAIT ms (8000) after the text appears. Never prints a password or a token.
set -u

SITE=${1:-}; PAGE=${2:-}; OUT=${3:-}; CLIENT=${4:-}
[ -n "$SITE" ] && [ -n "$PAGE" ] && [ -n "$OUT" ] || { echo "usage: $0 <site id> <path> <out.png> [client uid]"; exit 2; }
ST=${STACK_DIR:-/opt/stack}
PORT=${STACK_PORT:-8080}
PASSFILE=""
if [ -n "$CLIENT" ]; then
	PASSFILE=$ST/users/$CLIENT.pass
	[ -s "$PASSFILE" ] || { echo "portal-shot: no password for $CLIENT; run PORTAL_CLIENT=$CLIENT portal-site.sh $SITE first"; exit 1; }
fi
"$ST/serve.sh" >/dev/null

SITE_URL="http://$SITE.localhost:$PORT/index.php/apps/portaliq/site" PAGE="$PAGE" OUT="$OUT" CLIENT="$CLIENT" \
	PASSFILE="$PASSFILE" WIDTH="${SHOT_WIDTH:-1440}" SHOT_WAIT="${SHOT_WAIT:-8000}" node - <<'NODE'
const { chromium } = require('playwright');
const fs = require('fs');
const env = process.env;
const fail = (m) => { console.error('portal-shot: ' + m); process.exit(1); };
(async () => {
	const b = await chromium.launch();
	try {
		const p = await (await b.newContext({ viewport: { width: Number(env.WIDTH) || 1440, height: 900 } })).newPage();
		const settle = async () => {
			await p.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
			// The site draws in the browser after its reads answer: wait for text, then a moment for the figures.
			await p.waitForFunction(() => (document.body && document.body.innerText.trim().length > 200), null, { timeout: 30000 }).catch(() => {});
			await p.waitForTimeout(Number(env.SHOT_WAIT) || 8000);
		};
		if (env.CLIENT) {
			await p.goto(env.SITE_URL);
			await settle();
			await p.getByLabel('E-mailadres').first().fill(env.CLIENT + '@example.com');
			await p.getByLabel('Wachtwoord', { exact: true }).first().fill(fs.readFileSync(env.PASSFILE, 'utf8').trim());
			await p.getByRole('button', { name: 'Inloggen' }).first().click();
			await p.waitForURL((u) => String(u).includes('/apps/portaliq/site') && !String(u).includes('/login'), { timeout: 30000 })
				.catch(() => fail('signing in as ' + env.CLIENT + ' did not return to the site'));
			await settle();
		}
		const page = env.PAGE === '/' ? '' : (env.PAGE.startsWith('/') ? env.PAGE : '/' + env.PAGE);
		// Signing in lands on the start page; loading it again there shows the sign-in form, so stay.
		if (!env.CLIENT || page !== '') {
			await p.goto(env.SITE_URL + page);
			await settle();
		}
		await p.screenshot({ path: env.OUT, fullPage: true });
	} finally {
		await b.close();
	}
})().catch((e) => fail(String(e && e.message || e).split('\n')[0]));
NODE
[ -s "$OUT" ] && echo "$OUT"
