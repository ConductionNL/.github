---
name: go-runs-in-the-golang-image-because-the-host-has-no-go
description: "This box has no Go; keepiq's cli/, sdk/go and integrations were tested in the golang:1.22 image, with GOTOOLCHAIN=go1.25.13 for Go 1.25, and a module cache inside the clone broke prettier."
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

Measured 2026-10-02..04 (keepiq CLI, SDK, Kubernetes operator, Terraform provider, SSH agent):

- `go` is not installed on the host. `golang:1.22` is present locally; run `docker run --rm -v <clone>:/src -w /src/cli golang:1.22 go vet ./... && go test ./...`.
- For a module that needs Go 1.25 (`go 1.25.0` in go.mod), the same image works with `-e GOTOOLCHAIN=go1.25.13`; it downloads the toolchain.
- Keep `GOMODCACHE`/`GOCACHE` OUTSIDE the clone. A cache under `<clone>/.lane/gocache` made `npm run format` (prettier) scan it and fail.
- Files the container writes are root-owned, and the module cache is read-only by design. To delete it, `chmod -R u+w` first, or remove it from inside a container.
- `sshd` is not in the golang image, so an sshd integration test skips there; CI installs OpenSSH. A macOS check needs a GitHub `macos-latest` runner (keepiq #1142).

Related: [[shared-analyser-caches-lie-under-parallel-lanes]]
