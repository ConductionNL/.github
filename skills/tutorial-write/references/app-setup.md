# App-setup mode — install-and-configure tutorials for Conduction apps

The skill's default mode writes a new tutorial from scratch. **Enrichment mode** extends an existing tutorial. **App-setup mode** is the third option: write a tutorial that walks the reader through installing and configuring an existing Conduction app — OpenRegister, OpenCatalogi, OpenConnector, DocuDesk, LaunchPad, OpenBuild, LarpingApp, ZaakAfhandelApp, ProCest, PipelineQ, ShillinQ, ScholiQ, NL Design, SoftwareCatalog, Hydra, and the ExApp sidecars (OpenKlant, OpenTalk, OpenZaak, Valtimo, n8n-nextcloud).

App-setup tutorials are a recognisable shape across the academy: they cover prerequisites, install, configure, seed sample data, verify, and point at the next thing. The skill knows the shape and helps the writer fill it in without inventing structure.

Use this mode when:

- The reader needs to **end up with a running, configured app** they didn't have before.
- The app already exists in the Conduction fleet (not a tutorial about building a brand-new app — for that, use the default mode with the existing app-create skill chain).
- The tutorial is about the **install + first-real-use** path, not about a single feature inside an already-installed app.

Don't use this mode to:

- Document a single feature inside an installed app — that's a default-mode tutorial.
- Teach how to build a new app from scratch — that's the `/app-create` chain.
- Write per-app journeydoc — that's `/journeydoc-add-story`.

---

## The app-setup workflow (parallel to the main workflow)

### Step 0 (shared) — detect mode

The invocation phrase signals mode:

| Phrase pattern | Mode |
|---|---|
| *"Write a tutorial about X"* / *"Schrijf een tutorial over Y"* | New |
| *"Add a part to the build-an-app-tutorial series"* / *"Tutorial 7 for hydra series"* | New (series part) |
| *"Enrich the build-an-app-tutorial Part 5 with dashboards"* / *"Add a section about X to tutorial Y"* | Enrichment |
| *"Write a setup tutorial for OpenRegister"* / *"Set up DocuDesk tutorial"* / *"Install LaunchPad tutorial"* | App-setup |
| *"How to install <Conduction app>"* / *"Getting started with <Conduction app>"* | App-setup |

When ambiguous, ask: *"New tutorial, enrichment, or app setup?"*

### Step 1-A — Ask four questions

1. **Which app?** Use the canonical slug (e.g. `openregister`, `docudesk`, `launchpad`, `hydra`). The skill confirms the slug exists in `apps-extra/` and pulls the canonical display name from `appinfo/info.xml`.
2. **What does the reader want to end up able to do?** Not just "install it" — *"set up DocuDesk so they can sign their first document"*, *"install OpenRegister and import the pet-store sample"*. This becomes the headline outcome.
3. **Which install path?** The four canonical paths:
   - **Nextcloud app store** — for end users on an existing Nextcloud
   - **Docker compose** — for developers with the conduction-nl/nextcloud-docker-dev setup
   - **OCC command** — for ops/sysadmins on a server
   - **Manual git clone** — for contributors building from source
   Pick the primary path; mention the others as alternatives in a `<HexCard>` grid or a final aside.
4. **Honest duration estimate?** Be realistic. Most app-setup tutorials are 15–30 minutes for the happy path, longer if seeding sample data.

Optionally: which version pin (default = latest stable), which OS / shell, whether to include a troubleshooting section (default: yes for installation tutorials).

### Step 2-A — Read the app + check what already exists

Two threads.

**Read the app itself:**
- `apps-extra/<app>/appinfo/info.xml` — canonical name, description, dependencies, min Nextcloud version
- `apps-extra/<app>/README.md` — existing install instructions if any
- `apps-extra/<app>/docs/` — per-app docs that may overlap (cite them, don't duplicate)
- `apps-extra/<app>/composer.json` — PHP dependencies
- `apps-extra/<app>/package.json` — JS dependencies
- `apps-extra/<app>/info.xml` `<repair-steps>` — what runs at first install (this is what generates the "expected output" of the install step)

**Check the academy for existing setup tutorials:**
- `ls conduction-website/academy/ | grep -i <app>` — does an install tutorial already exist?
- If yes, **don't write a new one** — propose enrichment of the existing one instead.
- If a related series exists (e.g. build-an-app-tutorial-tutorial), check whether part 1 already covers install — if it does, the new tutorial is the *standalone* version for non-series readers.

### Step 3-A — Component spar (richer than default)

App-setup tutorials lean hard on the design-system primitives (see [components.md](components.md) for the atomic primitives section).

Always:
- `<Outcomes>` — what the reader will have
- `<Prerequisites>` — system state required (OS, Nextcloud version, RAM, disk)
- `<NextSteps>` — first-feature tutorial that this install enables
- `<Troubleshooting>` — known install issues. Required for app-setup; install always has edge cases.

Almost always:
- `<Pill bullet bulletColor="var(--c-orange-knvb)">BETA</Pill>` or `<Pill bullet>STABLE</Pill>` — the app's current status, shown in the opening near the install command
- `<HexCard>` grid of the four install paths, with the primary path highlighted
- `<Tabs groupId="os">` for any OS-specific commands
- `<Tabs groupId="install-path">` if you're showing two paths side-by-side (e.g. Docker vs Nextcloud app store)

Often:
- `<Eyebrow>Installation</Eyebrow>` / `<Eyebrow>Configuration</Eyebrow>` captions above the major sections, to give the tutorial a visible spine
- `<Button href="...">Open the Nextcloud app store</Button>` for the "install it now" CTA at the end of the install section
- `<Button variant="secondary" href="...">View on Codeberg</Button>` for the source-code link

Sometimes:
- `<Details summary="Building from source">` for contributors-only deep paths
- `<Details summary="Troubleshooting on Apple Silicon">` for arch-specific gotchas

See [components.md](components.md) for prop signatures and atomic-primitive usage.

### Step 4-A — Outline the canonical app-setup structure

App-setup tutorials follow a stricter shape than the generic 7-block structure. Use this:

```
1. Frontmatter (with apps: [<app-slug>] required)
2. Imports
3. Opening (2-4 sentences) — what the app does + what the reader will have at the end
   - Inline <Pill> with the app's current release status
4. {/* truncate */}
5. <Outcomes>
6. <Prerequisites>
7. ## Step 1: <pre-install check> — Nextcloud version, disk space, etc.
8. ## Step 2: Install — the primary install path
   - Code block + verification
9. ## Step 3: Enable — occ app:enable or app-store toggle
   - Code block + verification (visit /apps/<app>/, expect specific UI)
10. ## Step 4: Configure — minimum config to make the app usable
    - Could be a single setting or several
11. ## Step 5: Seed sample data (optional)
    - Use the pet-store domain (see canonical-examples.md)
    - Real REST calls or UI clicks, real output
12. ## Step 6: Verify the install — the smoke-test loop
13. ## What you have now — short summary of the working state
14. ## Test yourself — optional, useful for conceptually-rich apps
15. ## Troubleshooting — known issues
16. ## Where to go from here — link to the first-feature tutorial
17. <NextSteps>
18. <ContactCta> — for app-setup tutorials, this is almost always present
    ("Install fails? Bring the error message to a partner.")
```

Confirm the outline with the writer before drafting steps.

### Step 5-A — Draft with sparring (same rhythm as default)

Same 5a/5b/5c/5d breakdown as the default workflow. The differences:

- **5a (frontmatter + opening):** the opening MUST name the app, what it does in one line, and the install path. No throat-clearing. The `<Pill>` showing the app's release status sits in the opening paragraph or just below it.
- **5b (steps):** every install step ends with a verification that the reader can actually run. If Step 2 is "run `docker compose up -d`", the verification is "visit `http://localhost:8080`, see the Nextcloud login page". If Step 3 is "enable the app", verification is "visit `http://localhost:8080/apps/<app>/`, see the empty-state screen".
- **5c (close):** the close is unusually dense for app-setup tutorials. `<Troubleshooting>` is required. `<NextSteps>` should point at the *first feature tutorial* for this app, not at "Part 2 of the same install" (an install tutorial is self-contained).

### Step 6-A — Style sweep (same as default)

Run `style-sweep.md`. Plus three app-setup-specific checks:

**App-setup tell sweep.** Look for:
- *"Easy to install"* / *"Installs in seconds"* — marketing tone, cut
- *"You'll love how simple this is"* — cut
- *"This is the recommended way to install"* — only say "recommended" if it actually is, and name what alternative was rejected
- *"Production-ready"* — only if it actually is; specify what "production" means for this app

**Install-path consistency sweep.** If the tutorial shows multiple install paths, verify the commands are accurate for each, not just copied from the primary. Test the secondary paths in a fresh environment if possible.

**Version-pin sweep.** Every `apt install`, `composer require`, `npm install`, `docker pull` should pin a version (or explicitly say "latest"). Floating versions break tutorials within months.

### Step 7-A — Write the file

Path: `conduction-website/academy/YYYY-MM-DD-install-<app>/index.mdx`

Naming convention for app-setup tutorials:
- `install-<app>` (English) or `installeren-<app>` (Dutch)
- The slug always starts with `install-` so all setup tutorials sort together
- `apps: [<app-slug>]` in frontmatter is required (the academy filters by app)

Use the [assets/app-setup-template.mdx](../assets/app-setup-template.mdx) template (skill creates this from the standalone template the first time it's needed).

### Step 8-A — Quality check

Beyond `npm start`:
- **Run the install path yourself in a clean environment.** App-setup tutorials are uniquely susceptible to "works on my machine" because they assume the writer's local dev state. A clean clone of nextcloud-docker-dev is the calibration target.
- **Verify the verification commands.** Every `curl` should return the documented response. Every "you should see X" should actually be visible in the rendered UI.

### Step 9-A — Reflect on the conversation

Same as default. Plus app-setup-specific signals:

- **Install pain points that aren't in the tutorial yet** — if the writer hit a non-obvious snag, file it as a Troubleshooting addition for the next iteration
- **Documentation gaps in the app itself** — if the app's README was wrong or incomplete, file a Step 9 issue against the app repo (don't fix it in the tutorial; the tutorial documents reality, the README is the writer's job to update)
- **New install paths that should be standardised** — if the writer used a path that other apps would benefit from documenting too

---

## App-specific notes

Some apps have install quirks the skill should know about.

### OpenRegister

- Foundation app. Almost every other Conduction app declares OpenRegister as a dependency. App-setup tutorials for other apps should link to the OpenRegister install tutorial as a `:::tip Recommended first` rather than re-explaining.
- Dev port: 3030 (UI) / 80 (backend). Local-env port: 3000 (UI) / 8080 (backend). Be explicit which environment the tutorial targets.

### Hydra

- Install is multi-step (clone, build images, configure secrets). The tutorial is necessarily longer (45-60 min honest duration). Use sectioned headings (`## 1. Clone`, `## 2. Build images`, `## 3. Configure secrets`, `## 4. Start the supervisor`) rather than one flat list of steps.
- Requires Docker, jq, gh CLI. List exact versions in Prerequisites.

### Hydra (ExApp sidecars: OpenKlant, OpenTalk, OpenZaak, Valtimo, n8n-nextcloud)

- These are Nextcloud ExApps wrapping external services. Install has two layers: the sidecar image and the external service config. Be explicit about which layer each step targets.
- Use `<HexCard>` to lay out the two-layer architecture before steps.

### LaunchPad / OpenBuild

- Recently renamed (mydash → launchpad; openbuilt → openbuild). If a reader is following an older tutorial that uses the old name, link to the rename memory or a migration note.

### NL Design

- Not an app; a theme/config layer that applies across other apps. App-setup tutorials for nldesign are really "enable the theme on app X" tutorials. Frame accordingly.

When a new app joins the fleet, add a note here.

---

## When NOT to use app-setup mode

- Tutorial is about a feature inside an installed app → default mode
- Tutorial is about building a new app → `/app-create` skill chain
- Tutorial is about per-app journeydoc → `/journeydoc-add-story`
- Tutorial is about deploying to production → that's a `deploy-<app>` tutorial, related but distinct shape (more ops, less first-use)

Deploy tutorials may also use this mode as a starting point — the structure is similar — but the audience and depth differ. If unsure, ask the writer.
