---
name: iptables-allowlist-dns-rotation-silent-drop
description: An egress allowlist pinned to IPs resolved once at container start silently drops traffic when DNS rotates mid-run; the ~134s TCP SYN ceiling reads like a network outage
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-28T10:41:46.203Z
  hub: dev-environment
  visibility: public
---

Resolving allowlisted hosts ONCE in a container's root phase and pinning
`iptables -A OUTPUT -d <ip> ... ACCEPT` rules is **unsound**. Load-balanced hosts
rotate their address pool *during* a run. Measured inside one container on
`hydra-net` (2026-07-28):

    t=0s 140.82.121.4 · t=60s .4 · t=120s .3 · t=180s .4 · t=240s .3

🔑🔥 **A DROP is silent, so this does NOT fail fast.** The connection sits in TCP
SYN retries to the `tcp_syn_retries=6` ceiling and dies with
`Failed to connect to github.com port 443 after 134762 ms`. **~130s ≈ your own
firewall dropping the SYN.** It reads like a network outage, which sent the first
investigation at the network for three wasted dispatches.

Diagnostic that settles it in seconds: `curl` to the address → `rc=28` (timeout,
no RST) = DROP. `rc=7` (refused, instant) = something else entirely.

**Why a short probe "clears" the fence and lies.** A probe resolves and connects
inside one rotation window, so it never crosses the boundary that breaks a real
run. Only a long-lived stage hits it. Don't accept a passing probe as evidence.

🔑 **Sampling DNS a few times at startup narrows the window but does NOT close
it** — a pool member that never appears in the samples is still unseen. The fix
that works is a **root-side refresher** that re-resolves declared hosts on a
timer and appends rules for uncovered addresses. It only ADDS, only for already
declared hostnames, and never touches the DROP policy, so it adds no trust
assumption the root-phase lookup didn't already make. The agent stays
gosu-dropped without `CAP_NET_ADMIN` and still cannot see or alter the rules.

⚠️ A background refresher must NOT write to shared stdout — that is the same fd
carrying Claude's `--output-format stream-json`, which the supervisor parses for
the verdict footer. Redirect it to a file or a rotation event mid-turn can
interleave plain text into the JSONL.

Fixed in hydra#393 (`6f3a0f6c`); regression test `scripts/test-egress-refresh.sh`
asserts the *timeout* specifically, since timeout-vs-refusal is the diagnosis.
See [[hydra-forge-config-never-crossed-container-boundary]].
