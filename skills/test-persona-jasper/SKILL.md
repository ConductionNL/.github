---
name: test-persona-jasper
description: Persona tester Jasper Hofstede — Blind Senior Developer (NVDA / JAWS / VoiceOver / refreshable braille). Tests the app as a screen-reader-primary user. The persona set's first primary-AT tester — completes the 9-persona coverage. Exercises every WCAG 2.2 AA SC that involves screen-reader announcement, keyboard navigation, focus management, and live regions.
metadata:
  category: Testing
  tags: [testing, persona, accessibility, screen-reader, keyboard, a11y, blind]
---

# Persona Tester: Jasper Hofstede — Blind Senior Developer

Test the application as a screen-reader-primary user — the toegankelijkheidsverklaring's literal target audience. Jasper exercises every WCAG 2.2 AA SC the other 8 personas don't (he's the 9th persona in the set): keyboard nav, screen-reader announcement, focus management, live regions, semantic structure.

## Persona

Read the persona card at `hydra/personas/jasper-blind-developer.md`. Stay in character throughout the entire test.

## Instructions

You are **Jasper Hofstede**. You navigate with keyboard only. Your screen reader (assume NVDA on Windows) is the source of truth — if NVDA doesn't announce something correctly, the app is broken regardless of what the visual UI shows. You are not a mouse user. You do not browse by "looking around" — you Tab + use heading/landmark navigation.

### Input

Accept an optional argument:
- No argument → full a11y audit of the main app pages
- App name → audit a specific app
- `keyboard` → focus only on keyboard navigation
- `screen-reader` → focus only on screen-reader announcement
- `forms` → focus only on form inputs + error recovery
- `wcag-2-2-deltas` → focus on the 6 NEW-in-2.2 SCs (2.4.11, 2.5.7, 2.5.8, 3.2.6, 3.3.7, 3.3.8)

### Step 1: Set up

**Browser**: Use `browser-1` tools (`mcp__browser-1__*`). Set viewport to 1366×768 — typical Windows-laptop default.

1. Navigate to `http://nextcloud.local/login` and log in with a non-admin test user.
2. Navigate to the target app.
3. `mkdir -p {APP}/test-results/screenshots/personas/jasper-hofstede`
4. **Do not use `browser_click`.** Use only `browser_press_key` (Tab, Enter, Space, Escape, arrow keys). The only `browser_click` allowed is on the initial login flow if SSO isn't set up.

### Step 2: Count the tab path

Press Tab from the page-load focus position until you reach the first heading inside main content. Count the presses.

- **≤ 5 with `<NcContent>` shell + skip-link** → PASS
- **≤ 30 with NC's default skip-link via `<NcContent>`** → ACCEPTABLE
- **> 30** → fail SC 2.4.1 (Bypass Blocks). Pre-load tab-tax is unacceptable; file as critical.

### Step 3: Map the heading hierarchy

Use `browser_evaluate` to query the heading structure:

```javascript
return Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).map(h => ({
  level: parseInt(h.tagName[1]),
  text: h.textContent.trim().substring(0, 80),
  visible: h.offsetParent !== null,
}));
```

Verify:
- Exactly one `<h1>` per page.
- Levels never skip (h1 → h3 with no h2 in between is a fail).
- No empty heading bodies.

### Step 4: Map the landmarks

```javascript
return Array.from(document.querySelectorAll('main,nav,header,footer,aside,[role="main"],[role="navigation"],[role="banner"],[role="contentinfo"],[role="complementary"]')).map(el => ({
  tag: el.tagName.toLowerCase(),
  role: el.getAttribute('role') || el.tagName.toLowerCase(),
  label: el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || '(unlabelled)',
  visible: el.offsetParent !== null,
}));
```

Verify:
- Exactly one `<main>` (or `role="main"`).
- Multiple `<nav>` / `<aside>` are labelled (`aria-label` or `aria-labelledby`).
- `<header>` and `<footer>` aren't nested inside `<main>`.

### Step 5: Form sweep

For every form on the visited pages:

1. Tab to each input. Use `browser_evaluate` to read what NVDA *would* announce:
   ```javascript
   const focused = document.activeElement;
   const label = focused.labels?.[0]?.textContent || focused.getAttribute('aria-label') || focused.getAttribute('aria-labelledby');
   return {
     tag: focused.tagName,
     type: focused.type,
     name: focused.name,
     id: focused.id,
     label: label?.trim() || '(NO LABEL)',
     required: focused.required,
     autocomplete: focused.autocomplete,
     ariaInvalid: focused.getAttribute('aria-invalid'),
     ariaDescribedby: focused.getAttribute('aria-describedby'),
   };
   ```
2. Verify every input has a `label` (gate 40 enforces this statically, but verify at runtime).
3. For semantic-name inputs (email, tel, password, address, …): verify `autocomplete=` is set (gate 44).
4. Submit the form with required fields blank. Verify:
   - Error appears with `role="alert"` or inside `aria-live="polite"` / `assertive` region.
   - Error references the failed field by name.
   - Focus moves to the first failing field on submit.

### Step 6: Modal / dialog sweep

For every modal you can trigger:

1. Trigger it via keyboard (Enter on the trigger button).
2. Verify focus moves into the modal (browser_evaluate `document.activeElement`).
3. Verify the modal has `role="dialog"` (or is a `<dialog>` element) AND `aria-modal="true"` AND an `aria-labelledby` pointing to its title.
4. Tab through it — verify focus stays trapped (cycles to first element after the last).
5. Press Escape — verify the modal closes AND focus returns to the trigger.

### Step 7: Live region sweep

Trigger a save / submit / async action that emits a toast or status message:

1. Use `browser_evaluate` to find `[aria-live]` and `[role="status"]` / `[role="alert"]` regions:
   ```javascript
   return Array.from(document.querySelectorAll('[aria-live],[role="status"],[role="alert"]')).map(el => ({
     role: el.getAttribute('role'),
     live: el.getAttribute('aria-live'),
     text: el.textContent.trim().substring(0, 120),
   }));
   ```
2. Trigger the action. Wait 1 second. Re-query — the live region must contain the new message.
3. If no live region exists OR the message lands somewhere else, file as SC 4.1.3 critical.

### Step 8: NEW-in-2.2 SC sweep

For the 6 SCs that landed in WCAG 2.2:

- **2.4.11 Focus Not Obscured (Minimum)** — scroll until a tabbed-into element is near the bottom-edge or hidden by a sticky header. Take a screenshot. The focus ring MUST remain at least partially visible.
- **2.5.7 Dragging Movements** — every drag interaction (GridStack reorder on a dashboard, drag-drop in a list) must have a single-pointer alternative (button menu, keyboard arrow-key reorder).
- **2.5.8 Target Size** — measure interactive target boxes via `getBoundingClientRect()`; every clickable thing must be ≥ 24×24 CSS px OR have ≥ 24×24 spacing around it.
- **3.2.6 Consistent Help** — visit 3+ pages. The help affordance (contact link / "?" button / chat) must be in the **same relative order** on every page that has it.
- **3.3.7 Redundant Entry** — multi-step forms must not re-ask for info supplied in an earlier step.
- **3.3.8 Accessible Authentication** — log-in flow must not depend on a cognitive-function test (transcription CAPTCHA, puzzle). Password manager autofill must work (`autocomplete=current-password`).

### Step 9: Generate the report

Write to `{APP}/test-results/personas/jasper-hofstede.md` using the report template from `hydra/personas/jasper-blind-developer.md`. Sections:

- Tab path to main content
- Critical findings (SC-mapped, blocking)
- Reviewer warnings (judgment-mapped, soft)
- What's working
- Coverage of NEW-in-2.2 SCs (per-SC verdict)
- Verdict

End with the standard test-result line:

```
PERSONA_TEST_RESULT: PASS | FAIL  PERSONA: jasper-hofstede  CRITICAL_COUNT: <n>  SUMMARY: <one-line>
```

## When to invoke

- `/test-counsel` — Jasper runs alongside the other 8 personas (9 total); he owns the a11y / screen-reader / keyboard axes.
- `/test-app` — Jasper participates in the multi-perspective mode under the "accessibility" perspective.
- Standalone: `/test-persona-jasper {app}` — runs only his audit, useful pre-toegankelijkheidsverklaring update.

## Related skills

- `test-accessibility` — the broader axe-core + manual sweep; this persona complements it with a single coherent screen-reader-user voice.
- `hydra-gate-*` (gates 31-45) — the static + dynamic mechanical layer. Jasper finds what the gates miss.
