# Security
<!-- agent-hint
covers: what protects a message and what the transport cannot do
source: hivemind_email/carrier.py, hivemind_email/wormhole.py, hivemind_email/bridge.py
generated: no
verify: grep -q '/tmp/hivemind_email' hivemind_email/wormhole.py && sed '1,/--[>]/d' docs/security.md | grep -q 'default key path is in `/tmp`' && grep -q 'default=16384' hivemind_email/bridge.py && sed '1,/--[>]/d' docs/security.md | grep -q '16384 characters'
see: reference.md
-->

This page states what protects a message and where the transport stops.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail that it accepts with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Layers

These layers apply to the wormhole and the client.

- **PGP.** Each frame is encrypted to the public key of the receiver.
- **hSub.** The subject is a salted hash of the passphrase of the receiver. A node reads only the mails with a matching subject. The mail headers still show the sender address and the recipient address.

No HiveMind encryption is under these layers, because no session starts.

## Keys

The default key path is in `/tmp`, a folder that all users of the machine share. The package sets no passphrase on the private key. Set `key_path` to a file in a private folder, and run `chmod 600` on that file ([issue 26](https://github.com/JarbasHiveMind/hivemind-email/issues/26)).

## Server clients

Do not add a hivemind-core client for the wormhole peer (`email-peer`, or the value of `peer_id`).

## The bridge

The bridge reads plain text mail. It uses no PGP and no hSub. A sender address can be forged, so the allow list alone stops only casual abuse. Add a subject token and keep it secret. The bridge ignores a mail with a body of more than 16384 characters (`--max-body-size`).

## What this transport cannot do

- It does not complete a HiveMind handshake, so no Noise session protects a message.
- The server cannot send a message to the satellite.
- It does not sign frames, so a message does not prove who the sender is.
- It does not resend a lost frame. A message with a missing frame never completes.
- It is slow: each node polls, and the default interval is 60 seconds (30 for the bridge).
- It uses TLS from the start of the connection only (SMTP port 465, IMAP port 993). It does not support STARTTLS.
- It marks each unread message in the folder as read, also mail that is not for it. Use a mailbox of its own.
- It processes at most `poll_limit` messages (200) from one poll. The rest are marked as read and dropped.
- The bridge does not detect automatic replies or mailing lists, so two automatic mailers can answer each other without end.

---
[← Connect a client](connect.md) · [Home](index.md) · [Reference →](reference.md)
