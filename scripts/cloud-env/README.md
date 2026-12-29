# Cloud sandbox environment

`setup.sh` prepares a cloud session and calls `stack.sh`, which installs Nextcloud 35 at `/opt/nextcloud-35` with OpenRegister enabled and writes the helper scripts below to `/opt/stack/`.

| Script | What it does |
|---|---|
| `serve.sh` | Starts the instance on http://127.0.0.1:8080 (`--restart` starts a fresh server). |
| `occ.sh` | Runs `occ` for the instance. |
| `enable-app.sh <app> [checkout]` | Links an app checkout and enables it. |
| `signed-in.sh`, `shot.sh` | A signed-in browser session and full-page screenshots. |
| `stub-antivirus.sh` | Installs `files_antivirus` and points it at a stub scanner that calls every file clean. |

## The stub scanner

A stack refuses every upload to OpenRegister with 503 `malware-scan-unavailable`, because there is no scanner (REQ-UMS-001 fails closed). That is the default and stays so. To measure or test an upload in the sandbox, run `/opt/stack/stub-antivirus.sh` once: uploads are then stored and answer 200. Running it again changes nothing, and `stub-antivirus.sh --off` turns the scanner off again so uploads are refused as before.

The stub reports every file clean without looking at it. It exists for measurement in this sandbox only and must never run anywhere else.
