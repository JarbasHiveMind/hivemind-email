# hivemind-email documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

A HiveMind transport over SMTP and IMAP mailboxes. The figure shows the design of the wormhole link between a satellite and hivemind-core.

```mermaid
flowchart LR
    S[Satellite] <-- "PGP frames" --> M[Mailboxes]
    M <-- "PGP frames" --> C[hivemind-core with the wormhole plugin]
```

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail that it accepts with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Quickstart

Install the package with Python 3.11 or 3.12. Then make the PGP key of a wormhole node and print its public half:

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-email
uv run python -c "from remailers.keys import Credentials; print(Credentials('node.asc').pubkey)"
chmod 600 node.asc
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Configure](configure.md) | the server plugin in hivemind-core, and the bridge |
| [Connect a client](connect.md) | the satellite client and the key exchange |
| [Security](security.md) | what protects a message, and what the transport cannot do |
| [Reference](reference.md) | each option, key and the frame format |
