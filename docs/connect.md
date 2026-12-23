# Connect a client
<!-- agent-hint
covers: how the satellite client is built and what it needs from the server
source: hivemind_email/client.py
generated: no
verify: grep -q 'class HiveMindEmailClient' hivemind_email/client.py && python3 -c "import re;s=open('hivemind_email/client.py').read();t=open('docs/connect.md').read();b=re.findall(r'\x60{3}python\n(.*?)\x60{3}',t,re.S)[0];compile(b,'page','exec');assert all(k+':' in s for k in re.findall(r'^    (\w+)=',b,re.M))"
see: security.md
-->

This page shows the key exchange and the satellite client.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail that it accepts with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Exchange keys first

The two nodes agree on two passphrases, one for each direction, and exchange their PGP public keys by another channel. There is no key exchange inside the transport.

On the server, do this step as the user that runs the server. Make the key at the `key_path` of the wormhole, and print its public half:

```bash
uv run python -c "from remailers.keys import Credentials; print(Credentials('/var/lib/hivemind/email-server.asc').pubkey)"
```

On the satellite, do the same for the key of the client:

```bash
uv run python -c "from remailers.keys import Credentials; print(Credentials('satellite.asc').pubkey)"
```

Run `chmod 600` on each key file. The server takes the public key of the satellite as the `peer_pubkey` text. The example below reads the public key of the server from `server-public.asc`.

## The client

```python
from hivemind_email.client import HiveMindEmailClient

client = HiveMindEmailClient(
    my_secret="to-satellite-passphrase",
    hub_secret="to-server-passphrase",
    hub_email="server@example.com",
    hub_pubkey=open("server-public.asc").read(),
    smtp_host="smtp.example.com", smtp_user="satellite@example.com",
    smtp_password="an-app-password", imap_host="imap.example.com",
    key_path="satellite.asc",
)
client.connect()
client.start()
print(client.wait_for_handshake(timeout=600))
```

The names `hub_secret`, `hub_pubkey`, `hub_email` are identifiers in the code. They mean the passphrase, key and address of the server.

With hivemind-core 5 the last line prints `False` after 600 seconds, because the server sends no handshake ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)).

The client has an identity of its own, in `~/.config/hivemind/email-client/`. It takes its access key and password from `_identity.json` in that folder. When that file does not exist and the shared `~/.config/hivemind/_identity.json` exists, the client uses the shared file. No value in the identity makes the handshake complete.

The package also has a `hivemind-email-client` command. It connects and polls the mailbox until you stop it. It takes no utterance, so it sends no question.

---
[← Configure](configure.md) · [Home](index.md) · [Security →](security.md)
