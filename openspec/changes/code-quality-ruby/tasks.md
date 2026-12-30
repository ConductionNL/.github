# Tasks: code-quality-ruby

Each group is one story under the epic "OpenProject plugins follow the fleet rules".

## 1. Runner and workflow

- [x] 1.1 Stack detection in `run-hydra-gates.sh` (`HYDRA_STACK`), the per-gate stack list (`scripts/lib/gate-stacks.tsv`, in place of a header line in each of the 120 gate blocks), NOT APPLICABLE by stack, the stack on the COVERAGE line
- [ ] 1.2 `quality-ruby.yml` with the jobs of design.md Decision 3, actions pinned by SHA
- [ ] 1.3 Edition routing and the two enterprise legs; the secret masked and passed only as a step environment variable
- [ ] 1.4 `templates/plugin-workflows/` (`ci.yml`, `release.yml`, `mirror.yml`) and the `openproject-plugins` list in `fleet-apps.json`; the sync renders them
- [ ] 1.5 Fixture plugin under `hydra-gates/scripts/lib/fixtures/openproject-plugin/` (clean and planted arms)

## 2. Ruby forms of existing gates

- [ ] 2.1 Gate 1 `spdx-headers` Ruby reader, REUSE exemptions
- [ ] 2.2 Gate 2 `forbidden-patterns` Ruby masker and patterns, exemptions for `lib/tasks`, `script`, `bin`
- [ ] 2.3 Gate 28 `license-triangle` and gate 93 cooldown on a plugin
- [ ] 2.4 Gates 16 and 46 read `# @spec`; gates 19 and 58 read `HYDRA_E2E_DIR`

## 3. New gates

- [ ] 3.1 `locale-parity-yaml`
- [ ] 3.2 `rails-route-auth`
- [ ] 3.3 `rails-route-reachability`
- [ ] 3.4 `rails-object-lookup` (WARN)
- [ ] 3.5 `core-override-guard`
- [ ] 3.6 `openproject-licence-guard`
- [ ] 3.7 `public-endpoint-hardening` (WARN)

Every gate: a planted and a clean fixture arm that differ only in the defect (ADR-115 Decision 5), and a printed count on every run.

## 4. Shared configuration

- [ ] 4.1 `quality-config/ruby/rubocop.yml` from OpenProject 17.9's own configuration plus the fleet settings
- [ ] 4.2 `quality-config/ruby/README.md`: the two-line plugin `.rubocop.yml`, the todo baseline and its tracking issue

## 5. Release

- [ ] 5.1 Plugin `release.yml`: gem asset and `ghcr.io` image on a `vX.Y.Z` tag, licence-key refusal in the build context
