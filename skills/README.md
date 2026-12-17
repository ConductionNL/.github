# Conduction skills (mirror)

Claude Code skills of the Conduction fleet: the OpenSpec workflow (opsx-*), the Hydra quality gates, the testing and team agents, create-pr and the writing skills. The source is the private ConductionNL/hydra repository (`.claude/skills/`); this folder is a public mirror so cloud workers and contributors can install them without access to hydra.

Install for one user: copy or link the folders into `~/.claude/skills/`. The cloud workers' setup script does this from a checkout of this repository.

`.gitleaksignore` lists the documented `curl -u admin:admin` recipes against a local test Nextcloud; they are stock defaults, not secrets.
