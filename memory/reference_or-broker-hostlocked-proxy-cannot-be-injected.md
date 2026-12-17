---
name: or-broker-hostlocked-proxy-cannot-be-injected
description: "OpenRegister's `github` broker credential is a host-locked PROXY credential — resolveInjectable() returns NULL (a routing signal, not a denial) so no app gets its token; the way past it is to let the broker FETCH server-side, and the no-git-history objection applies only to the tree being diffed"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-01T09:58:57.123Z
  hub: or-gotchas
  visibility: public
---

2026-08-01, porting hydra's stages onto the hermiq ExApp. Solved in hermiq#100.

🔑 **`resolveInjectable()` returns `null`, it does not throw** — for any provider
that is not `inject_only`. That null is a **ROUTING SIGNAL** meaning "use
`request()` instead", NOT a denial. Treating it as fatal refuses work that has
everything it needs. (`ProviderFactory::resolveCliToken()` documents this
correctly; copy its handling.)

`inject_only` (e.g. `anthropic-cli` — a CLI needs its token in the process env)
and host-locked-proxy (e.g. `github`) are two different credential SHAPES. They
look alike in the UI; the shape decides. Only the first can ever reach an app.

## The mistake that blocked a change for days

I framed it as a fork: give the app a raw token, OR fetch a tarball and lose the
git history `--scope-to-diff` needs. **Both wrong, because the history objection
applies only to the tree being DIFFED.**

A gate run has two trees, with different needs:

| tree | needs history? | private? | how |
|---|---|---|---|
| TOOL (the gate runner + helpers) | **no** — nothing diffs against it | yes | broker fetches `GET /repos/*/tarball/*` **server-side**; only bytes cross |
| TARGET (the app being gated) | **yes** | no | ordinary full clone, **no credential at all** |

So the secret never leaves OpenRegister AND the diff still works. Nothing traded.
`GET /repos/*/tarball/*` needed no new grant — the existing `GET /repos/*` rule
covered it. Verified: 5.8 MB, `application/x-gzip`, status 200.

⚠️ Forge tarballs wrap everything in `owner-repo-sha/` → extract with
`--strip-components=1`, or every caller has to know the sha.
⚠️ A base64 archive blows a 4 MB request cap — make the body limit per-route.

**How to apply:** before accepting a credential trade-off, ask *which* artefact
actually needs the property you think you are losing. Here "no history" sounded
fatal and applied to neither private thing.

Related: [[brokered-forge-path-traps]],
[[field-dropped-at-http-boundary-both-sides-tested]].
