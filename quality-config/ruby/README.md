# quality-config/ruby: RuboCop for OpenProject plugins

One RuboCop configuration for every Conduction OpenProject plugin (ADR-146, Decision 12). A
plugin inherits it at the tip, so a change here reaches every plugin without a pull request in
each. A plugin adds no cops and changes no thresholds.

## Use it in a plugin

`.rubocop.yml` in the plugin root is these two lines:

```yaml
inherit_from:
  - https://raw.githubusercontent.com/ConductionNL/.github/main/quality-config/ruby/rubocop.yml
  - .rubocop_todo.yml
```

The plugin's Gemfile needs `rubocop`, `rubocop-rails`, `rubocop-performance` and
`rubocop-minitest` in its development group. A plugin on RSpec adds `rubocop-rspec` there and
asks for it in this file's `plugins` list in a pull request here, not in its own config.

## What it enforces on top of the core style

| Cop | Why |
| --- | --- |
| `Style/FrozenStringLiteralComment: always` | Every Ruby file starts with the magic comment (ADR-146, Decision 4). |
| `Rails/Output` | `puts` and `p` in `app/`, `config/`, `db/` and `lib/` report. `lib/tasks`, `script` and `bin` are exempt. |
| `Lint/Debugger` | No `binding.pry` or `debugger` left in. |

The rest follows OpenProject core: double quotes, trailing commas in multiline literals,
bracketed symbol and word arrays, no `Metrics` cops, no class documentation requirement.

## The todo baseline

A plugin that starts with offences generates its baseline once:

```sh
bundle exec rubocop --auto-gen-config --no-auto-gen-timestamp --exclude-limit 1000
```

That writes `.rubocop_todo.yml`. Its header names the tracking issue that lists every entry,
and the file only shrinks. The `Ruby Quality (rubocop)` check stays green on inherited code and
turns red on a new offence.

## Test

`quality-config/tests/test-ruby-rubocop.sh` runs the configuration against a planted file and a
clean file and checks that `Rails/Output` and `Style/FrozenStringLiteralComment` report on the
planted one and nothing reports on the clean one.

## Provenance

The core settings were written from OpenProject 17.9's style as the plugins use it. They were
not diffed against core's own `.rubocop.yml`, because that repository is outside what the
pool's workers may read. When someone with access diffs the two, differences are fixed here.
