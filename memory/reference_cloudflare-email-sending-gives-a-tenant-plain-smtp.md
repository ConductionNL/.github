---
name: cloudflare-email-sending-gives-a-tenant-plain-smtp
description: "Cloudflare Email Sending offers plain SMTP (smtp.mx.cloudflare.net:465, implicit TLS, user api_token, an Email Sending: Edit token as password) that Nextcloud can use directly; needs Workers Paid; chosen route for noreply@zuiddrecht.nl in Oct 2026"
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Researched 14 Oct 2026 (runbook `~/memcap-work/zuiddrecht-demo/tenant-setup/20-mail.md`). Nothing was signed up for.

- Host `smtp.mx.cloudflare.net`, port 465 with TLS from the start (no 587/STARTTLS), username `api_token`, password an API token scoped to "Email Sending: Edit" with an expiry. Nextcloud: `mail_smtpsecure=ssl`. Sends to any address once the domain is set up.
- Requires the Workers Paid plan ($5/month, 3,000 mails included, then $0.35 per 1,000); 5 MiB per message, 50 recipients.
- Domain setup adds MX x3 on `cf-bounce` (`route1/2/3.mx.cloudflare.net`), SPF `v=spf1 include:_spf.mx.cloudflare.net ~all` on `cf-bounce`, and DKIM at `cf-bounce._domainkey`. Keep exactly one `_dmarc` (setup may add its own `p=reject`); Ruben chose rua `dmarc@conduction.nl`. Root SPF optional.
- Fallback without Workers Paid: Postmark on 587. Conduction had no SMTP anywhere and no Nextcloud-base tenant had mail switched on; Ruben said his own SMTP server may replace this later.

Related: [[nextcloud-base-tenant-install-and-config-traps]]
