---
name: the-issued-certificate-sits-beside-the-csr
description: "Nextcloud commits the issued .crt into nextcloud/app-certificate-requests next to the .csr, so a merged certificate PR is the delivery. Two of the fleet's requests are deadlocked on a reviewer asking to delete a CSR that never existed."
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

🔑 **A merged certificate request IS the delivery.** `nextcloud/app-certificate-requests`
holds `<id>/<id>.csr` **and** `<id>/<id>.crt`. Fetch it from
`raw.githubusercontent.com/nextcloud/app-certificate-requests/master/<id>/<id>.crt`.
Nothing arrives by mail, and nothing needs requesting a second time. Read the merged PR's
directory, not the PR body.

The earlier assumption that the certificate came back out of band is what left five fleet
apps red for two days after they had already been unblocked upstream on 2026-09-04.
See [[seven-fleet-apps-cannot-publish-a-release]].

## Verify before writing a signing secret

The private key is ours; only the certificate is issued. They must be a pair:

```
openssl x509 -in <id>.crt -noout -subject -enddate
diff <(openssl x509 -in <id>.crt -noout -modulus) <(openssl rsa -in <id>.key -noout -modulus)
```

`CN` must equal the app's `<id>` in `appinfo/info.xml`, because Nextcloud issues one
certificate per id. A modulus match is the only thing that proves the pair; a cert that
merely *parses* signs nothing.

## The two that are still stuck are stuck on a person

`humaniq` (#1201) and `planninq` (#1203) are blocked on one reviewer request repeated
twice: remove the obsolete certificate signing request. **There is nothing to remove.**
Listing all 907 directories at the repo root on 2026-09-06 returns no `hrmq/` and no
`planix/`; neither predecessor was ever published, so neither ever had a certificate. That
is why the sibling PRs could satisfy the request and these two cannot: the other renames
were of *published* apps.

⚠️ **Do not answer this a fifth time.** Four comments already say it, with the listing.
Repeating a correct argument that has not landed is not progress; it needs a human on the
Nextcloud side or a different channel.
