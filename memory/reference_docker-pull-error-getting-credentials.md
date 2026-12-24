---
name: docker-pull-error-getting-credentials
description: docker pull on this WSL box can fail with "error getting credentials"; point DOCKER_CONFIG at a dir with an empty config.json
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---
`docker pull` of a public image (e.g. `mysql:8.4`) failed on this box with "error getting credentials", from the credential helper in `~/.docker/config.json`. Workaround (12 Dec 2026, openregister CI lane): `mkdir -p ~/lanes-1212/dockercfg && echo '{}' > ~/lanes-1212/dockercfg/config.json && DOCKER_CONFIG=~/lanes-1212/dockercfg docker pull <image>`. Only for public images; ghcr pulls still need the real config.
