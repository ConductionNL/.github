---
name: phpcs-tokens-crash-php-parser-under-coverage
description: On PHP below 8.4, a test that loads PHPCS's Util/Tokens.php defines T_PUBLIC_SET as a string and php-parser (coverage) refuses to start; load php-parser's compatibility_tokens.php first
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---
PHPCS polyfills PHP 8.4 tokens (`T_PUBLIC_SET` and friends) as strings on PHP < 8.4. nikic/php-parser emulates the same tokens and throws "Token T_PUBLIC_SET has ID of type string, should be int" if any is already a string. php-code-coverage parses the source with php-parser, so a PHPUnit run with coverage dies (exit 255) once any test (e.g. a custom sniff test) has loaded PHPCS's `Util/Tokens.php`. Without a coverage driver the run looks fine locally, which is why it only showed on CI.

Fix (openregister#15370, 12 Dec 2026): require `vendor/nikic/php-parser/lib/PhpParser/compatibility_tokens.php` before PHPCS's tokens in that test; PHPCS only defines tokens that are still missing, so the integer ids stand.

**How to apply:** any app with sniff tests in its PHPUnit suite and coverage on PHP 8.3 needs the same load order. Related: [[a-green-suite-exits-1-without-a-coverage-driver]].
