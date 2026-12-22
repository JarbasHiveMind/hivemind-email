# hivemind-email
<!-- agent-hint
covers: what the package is, what works, and how to install it
source: pyproject.toml, hivemind_email/
generated: no
verify: grep -q 'requires-python = ">=3.10,<3.13"' pyproject.toml && sed '1,/-->/d' README.md | grep -q 'hivemind-email-wormhole' && grep -q 'hivemind-email-wormhole' pyproject.toml
see: docs/index.md
-->

A HiveMind transport over an SMTP and IMAP mailbox, for nodes with no direct network path. The package has a server plugin (`hivemind-email-wormhole`), a satellite client and a bridge that reads plain text.

**This transport does not carry a HiveMind session.** With hivemind-core 5.4.1a1 and hivemind-bus-client 1.3.4a1, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Install

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-email
```

Python must be 3.11 or 3.12. The package needs a version below 3.13, and hivemind-core 5 needs 3.11 or later.

## Quickstart

Each node needs a PGP key. This command makes `node.asc` and prints the public key to give to the other node:

```bash
uv run python -c "from remailers.keys import Credentials; print(Credentials('node.asc').pubkey)"
chmod 600 node.asc
```

```text
-----BEGIN PGP PUBLIC KEY BLOCK-----

xsFNBGsqw/4BEADsTNxxD+/kEGjOKR5n/L4W5dj+BLIC0OFoCLO6E1r/anDG97PL
...
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configure](docs/configure.md) | the server plugin in hivemind-core, and the bridge |
| [Connect a client](docs/connect.md) | the satellite client and the key exchange |
| [Security](docs/security.md) | what protects a message, and what the transport cannot do |
| [Reference](docs/reference.md) | each option, key and the frame format |

## License

Apache-2.0
