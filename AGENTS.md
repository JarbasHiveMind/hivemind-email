# AGENTS.md: hivemind-email

A HiveMind transport over an SMTP and IMAP mailbox: a carrier, a server plugin, a satellite client and a text bridge.

## Map

| Path | Content |
| :--- | :--- |
| `hivemind_email/carrier.py` | chunks, PGP, hSub subjects, reassembly |
| `hivemind_email/wormhole.py` | the `NetworkProtocol` plugin `hivemind-email-wormhole` |
| `hivemind_email/client.py` | the satellite client |
| `hivemind_email/bridge.py` | the text bridge |
| `tests/` | tests with a fake in-memory mail transport, `test_identity.py` with a hivemind-core on loopback |
| `docs/` | user pages, start at `docs/index.md` |

## Setup and test

```bash
uv venv --python 3.12
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest tests/
```

## Rules

- Keep the Python cap `<3.13`. PGPy imports `imghdr`, which Python 3.13 removed.
- `my_secret` is the passphrase a node reads with, `peer_secret` or `hub_secret` the one it sends with. A rename can swap the directions.
- The bridge and the client each have an identity of their own (`app_name` `email-bridge` and `email-client`). `tests/test_identity.py` checks this.
- No test may use an external network or a real mail account.
- The bridge keeps one queue for each sender (`_get_session_queue`), so the replies to one sender stay in order. Send each inbound mail through it.
- The bridge limits the handshake retries of its client. `tests/test_bridge.py` checks this.

## What the tests do not show

- The wormhole and client tests use a fake server protocol. They do not show that a session works ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)).
- The bridge tests use a fake client with an `ask` method. `HiveMessageBusClient` has no such method ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).
