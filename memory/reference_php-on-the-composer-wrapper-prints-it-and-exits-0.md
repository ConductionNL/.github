---
name: php-on-the-composer-wrapper-prints-it-and-exits-0
description: "`php -d memory_limit=2G $(command -v composer) check:strict` runs nothing: `composer` on this box is a bash wrapper, php prints it as text and exits 0, so a strict run reads green in under a second."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

`composer` on this box is `~/.local/bin/composer`. It is a bash script that runs `/usr/bin/php8.3 ~/.local/share/composer.phar "$@"`. It is not the phar.

Handing it to php, as in `php -d memory_limit=2G $(command -v composer) check:strict`, makes php read the bash text as inline HTML. php prints that text and exits 0. Nothing ran.

Seen 12 Nov 2026 (lane CGC, pipelinq): "strict exit=0" was logged in the same second the previous step finished. The log was the wrapper's 12 comment lines.

**How to apply:** call `composer check:strict` directly, with `COMPOSER_PROCESS_TIMEOUT=0` in the environment. To raise PHP memory, pass it to the tools, not to the wrapper. A strict run that takes less than a minute did not run, so read the log before trusting the exit code.

Related: [[overriding-home-for-cache-isolation-breaks-the-composer-wrapper]] · [[hub_ci-local-verdicts]]
