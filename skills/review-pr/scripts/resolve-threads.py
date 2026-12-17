# /tmp/resolve_threads.py — populate thread_ids from {THREAD_NODE_MAP}
# IMPORTANT: only pass thread node ids belonging to {RESOLVED_SELF}
# (threads whose top-level comment was authored by {CURRENT_USER}).
# Threads in {RESOLVED_OTHER} get an acknowledgment reply via
# post-inline-comments.md "Step 3 — reply-only on {RESOLVED_OTHER}",
# NOT the mutation below. Resolving a co-reviewer's thread on their
# behalf misrepresents their sign-off (Remko rule, 2026-09-03).
import subprocess, json

thread_ids = ["PRRT_...", ...]  # node IDs for every thread in {RESOLVED_SELF}

for tid in thread_ids:
    mutation = f'mutation {{ resolveReviewThread(input: {{threadId: "{tid}"}}) {{ thread {{ id isResolved }} }} }}'
    result = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={mutation}"],
        capture_output=True, text=True
    )
    data = json.loads(result.stdout)
    resolved = data["data"]["resolveReviewThread"]["thread"]["isResolved"]
    print(f"{tid}: resolved={resolved}")
