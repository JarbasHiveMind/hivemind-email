# Reference
<!-- agent-hint
covers: each configuration key, command flag, the frame format and the tests
source: hivemind_email/
generated: no
verify: python3 -c "import re,glob,sys;s=''.join(open(f).read() for f in glob.glob('hivemind_email/*.py'));[sys.exit(k) for k in re.findall(r'(--[a-z][a-z-]+)',''.join(l for l in open('docs/reference.md') if l.startswith(chr(124)+' \x60hivemind-'))) if chr(34)+k+chr(34) not in s]"
see: index.md
-->

This page lists the settings, the commands and the frame format.

## Wormhole keys

| Key | Default | Effect |
| :--- | :--- | :--- |
| `my_secret` | required | Passphrase that the node reads with. |
| `peer_secret` | required | Passphrase that the node sends with. |
| `peer_email` | required | Address of the peer. |
| `peer_pubkey` | required | PGP public key of the peer, as text. |
| `peer_id` | `email-peer` | Access key that the connection carries. |
| `key_path` | `/tmp/hivemind_email_wormhole.asc` | PGP private key. Made when missing. |
| `smtp_host`, `smtp_user`, `smtp_password` | required | Sending account. |
| `smtp_port` | `465` | SMTP over TLS. |
| `imap_host`, `imap_user`, `imap_password` | the SMTP values | Receiving account. |
| `imap_port` | `993` | IMAP over TLS. |
| `folder` | `inbox` | Folder to read. |
| `poll_seconds` | `60` | Poll interval. |
| `poll_limit` | `200` | Largest number of mails that one poll processes. |

## Client keys

| Key | Default | Effect |
| :--- | :--- | :--- |
| `my_secret` | required | Passphrase that the client reads with. |
| `hub_secret` | required | Passphrase that the client sends with. |
| `hub_email` | required | Address of the server. |
| `hub_pubkey` | required | PGP public key of the server, as text. |
| `key_path` | `/tmp/hivemind_email_client.asc` | PGP private key. Made when missing. |
| `smtp_host`, `smtp_user`, `smtp_password` | required | Sending account. |
| `imap_host`, `imap_user`, `imap_password` | the SMTP values | Receiving account. |
| `folder` | `inbox` | Folder to read. |
| `poll_seconds` | `60` | Poll interval. |
| `poll_limit` | `200` | Largest number of mails that one poll processes. |

The client always uses ports 465 and 993. A keyword argument of the constructor has priority over the `config` dictionary. `folder` has no keyword argument.

## Commands

| Command | Flags |
| :--- | :--- |
| `hivemind-email-wormhole` | `--config --my-secret --peer-secret --peer-email --peer-pubkey --key-path --smtp-host --smtp-user --smtp-password --smtp-port --imap-host --imap-user --imap-password --imap-port --folder --poll-seconds` |
| `hivemind-email-client` | `--config --my-secret --hub-secret --hub-email --hub-pubkey --key-path --smtp-host --smtp-user --smtp-password --imap-host --imap-user --imap-password --poll-seconds` |
| `hivemind-email-bridge` | `--imap-host --imap-user --imap-password` (required), `--imap-port --smtp-host --smtp-user --smtp-password --smtp-port --folder --hive-host --hive-port --hive-key --hive-password --poll-seconds --allowed-senders --required-subject --subject-token --max-body-size` |

The wormhole and client commands take `--config`, a JSON file with the keys above. `--peer-pubkey` and `--hub-pubkey` take the path of a key file, but the JSON keys take the key text. A flag replaces the value of the file.

The wormhole command always replaces `smtp_port`, `imap_port`, `folder` and `poll_seconds` of the file. The client command always replaces `poll_seconds`. When you omit one of these flags, its default applies.

### Bridge defaults

| Flag | Default |
| :--- | :--- |
| `--smtp-host`, `--smtp-user`, `--smtp-password` | the IMAP values |
| `--imap-port`, `--smtp-port` | `993`, `465` |
| `--folder` | `inbox` |
| `--hive-host`, `--hive-port` | `127.0.0.1`, `5678` |
| `--hive-key`, `--hive-password` | the values of the bridge identity |
| `--poll-seconds` | `30` |
| `--max-body-size` | `16384` characters |

The bridge processes at most 200 mails from one poll. No flag changes this limit.

## Frame format

The carrier cuts a message into parts of at most 6000 bytes. Each part is one mail with this JSON, encrypted with PGP:

| Field | Content |
| :--- | :--- |
| `v` | carrier version, `1` |
| `mid` | message id, shared by the parts |
| `seq`, `n` | part number from 0, and number of parts |
| `kind` | `hive` or `nl`. The plugin and the client send `hive` and ignore `nl`. |
| `data` | the part, in base64 |

The receiver drops a repeated `(mid, seq)` pair and joins the message when all parts are there.

## Tests

```bash
uv venv --python 3.12
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest tests/
```

The tests need no mail server. `tests/test_identity.py` starts a hivemind-core on the loopback interface.

---
[← Security](security.md) · [Home](index.md)
