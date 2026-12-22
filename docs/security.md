# Security
<!-- agent-hint
covers: what protects a message and what the transport cannot do
source: hivemind_email/carrier.py, hivemind_email/bridge.py
generated: no
verify: grep -q 'CHUNK_SIZE = 6_000' hivemind_email/carrier.py && grep -q '/tmp/hivemind_email' hivemind_email/wormhole.py && grep -q '/tmp/' docs/security.md
see: reference.md
-->

This page states what protects a message and where the transport stops.

**This transport does not carry a HiveMind session.** With hivemind-core 5.4.1a1 and hivemind-bus-client 1.3.4a1, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Layers

- **PGP.** Each frame is encrypted to the public key of the receiver.
- **hSub.** The subject is a salted hash of the passphrase. A reader without the passphrase cannot tell which messages are for you.

No HiveMind encryption is under these layers, because no session starts.

## Keys

The default key path is under `/tmp`, for example `/tmp/hivemind_email_wormhole.asc`. The private key has no passphrase, and the file is readable by other users under the usual umask. Set `key_path` to a private folder and run `chmod 600` on the file ([issue 26](https://github.com/JarbasHiveMind/hivemind-email/issues/26)).

## One direction that does pass

The wormhole gives its peer the key `email-peer`, or `peer_id`. If the server has a client with that access key, hivemind-core accepts the satellite bus messages that its rules allow. No password or handshake is checked, and no reply reaches the satellite. Do not create such a client.

## The bridge

The bridge reads plain text mail. It uses no PGP. A sender address can be forged, so the allow list alone stops only casual abuse. Add a subject token and keep it secret. The bridge ignores a mail with a body of more than 16384 characters (`--max-body-size`).

## What this transport cannot do

- It does not complete a HiveMind handshake, so no Noise session protects a message.
- The server cannot send a message to the satellite.
- It does not sign frames. A message proves that the sender has the public key and the passphrase, not who the sender is.
- It does not resend a lost frame. A message with a missing frame never completes.
- It is slow: each node polls, and the default interval is 60 seconds (30 for the bridge).
- It uses TLS from the start of the connection only (SMTP port 465, IMAP port 993). It does not support STARTTLS.
- It marks each unread message in the folder as read, also mail that is not for it. Use a mailbox of its own.
- It processes at most `poll_limit` messages (200) from one poll. The rest are marked as read and dropped.
- The bridge does not detect automatic replies or mailing lists, so two automatic mailers can answer each other without end.

---
[← Connect a client](connect.md) · [Home](index.md) · [Reference →](reference.md)
