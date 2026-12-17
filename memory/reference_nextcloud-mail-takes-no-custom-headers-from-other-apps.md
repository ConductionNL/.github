---
name: nextcloud-mail-takes-no-custom-headers-from-other-apps
description: "An app sending through a user's Nextcloud Mail account cannot add headers such as List-Unsubscribe (RFC 8058); only OCP IMailer can, and it sends via server SMTP outside the user's Sent folder (checked 10 Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Checked on nextcloud/mail main e18af6c:
- `POST /message/send` (MessageApiController) has no headers parameter; `MailService::sendMessage(IMessage, array $options)` ignores `$options` ("reserved for future use"); `IMessage` has no header setter; `MailTransmission` builds a fixed header set.
- `OCP\Mail\IMailer` can set headers but uses the server SMTP config, so the mail is not in the user's Sent folder nor from their identity.
- No upstream issue existed; draft at `~/memcap-work/build-all/dossiq/nextcloud-mail-headers-issue.md`, for Ruben to post himself under the Nextcloud AI policy.
- dossiq interim: `MailTransportPolicy` (`mail_transport_by_kind`) keeps IMailer for notice mail that needs the headers.

Related: [[nextcloud-ai-contribution-policy]]
