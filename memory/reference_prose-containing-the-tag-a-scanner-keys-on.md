---
name: prose-containing-the-tag-a-scanner-keys-on
description: "An explanatory comment that wrote <version> literally in its prose made the release read \" in the\" as the app version — and the rewrite warning about it reproduced the bug"
metadata:
  node_type: memory
  type: reference
  originSessionId: 51d38a8e-4c1b-41a0-8de0-911b56dfa310
  modified: 2026-08-21T09:07:18.122Z
  hub: hub_release-and-branch-protection
  visibility: public
---

The fleet's release workflows read an app's version with a lookbehind that takes
the **first** match in the file:

```
grep -oP '(?<=<version>)[^<]+' appinfo/info.xml | head -1
```

Adding an explanatory XML comment ABOVE the real element, whose prose contained
the literal opening version tag, made that grep return **`" in the"`** — the
words following the tag inside the comment.

🔥 **The rewrite that quoted the grep command IN ORDER TO WARN about the problem
reintroduced it**, because the command string itself contains the tag. It then
read **`")[^"`**. The warning reproduced the bug it described, twice.

🔑 **ASSERT ON THE EXTRACTED VALUE, NOT ON HOW THE FILE LOOKS.** The file was
XSD-valid and visually correct in both broken states. What caught it:

```
v=$(grep -oP '(?<=<version>)[^<]+' appinfo/info.xml | head -1)
[ "$v" = "1.1.0" ] || echo FAIL
grep -o '<version>' appinfo/info.xml | wc -l    # must be 1
```

Same family as [[a-*/-in-docblock-prose-truncates-the-file]] — prose containing
the syntax a comment-blind scanner keys on. The scanner does not know the
difference between documentation and data.

⚠️ `sed 's|<version>.*</version>|…|'` is line-based and was NOT affected, so a
sed-based check passes while the grep-based one is broken. **Two tools reading
the "same" field disagreed**, and only one of them was the one that ships.

Applied on nldesign#367 (caught) and deliberately avoided on opencatalogi#984,
whose comment says what it needs to without ever writing the tag.
