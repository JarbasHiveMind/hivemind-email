# hivemind-email
<!-- agent-hint
covers: what the package is, what works, and how to install it
source: pyproject.toml, hivemind_email/
generated: no
verify: grep -q 'requires-python = ">=3.10,<3.13"' pyproject.toml && sed '1,/--[>]/d' README.md | grep -q 'hivemind-email-wormhole' && grep -q 'hivemind-email-wormhole' pyproject.toml
see: docs/index.md
-->

A HiveMind transport over an SMTP and IMAP mailbox, for nodes with no direct network path. The package has a server plugin (`hivemind-email-wormhole`), a satellite client and a bridge that reads plain text.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail that it accepts with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Install

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-email
```

Use Python 3.11 or 3.12. The package needs a version below 3.13, and hivemind-core 5.4 needs 3.11 or later.

## Quickstart

Each end of a wormhole link needs a PGP key. This command makes `node.asc` when the file is missing, and prints the public key to give to the other node:

```bash
uv run python -c "from remailers.keys import Credentials; print(Credentials('node.asc').pubkey)"
chmod 600 node.asc
```

Give the path of this file as `key_path` on the same node. The bridge needs no PGP key.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configure](docs/configure.md) | the server plugin in hivemind-core, and the bridge |
| [Connect a client](docs/connect.md) | the satellite client and the key exchange |
| [Security](docs/security.md) | what protects a message, and what the transport cannot do |
| [Reference](docs/reference.md) | each option, key and the frame format |

## License

Apache-2.0
