# Connect a client
<!-- agent-hint
covers: how the satellite client is built and what it needs from the server
source: hivemind_email/client.py
generated: no
verify: grep -q 'class HiveMindEmailClient' hivemind_email/client.py && python3 -c "import re;s=open('hivemind_email/client.py').read();t=open('docs/connect.md').read();b=re.findall(r'\x60{3}python\n(.*?)\x60{3}',t,re.S)[0];compile(b,'page','exec');assert all(k+':' in s for k in re.findall(r'^    (\w+)=',b,re.M))"
see: security.md
-->

This page shows the key exchange and the satellite client.

**This transport does not carry a HiveMind session.** With hivemind-core 5.4.1a1 and hivemind-bus-client 1.3.4a1, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Exchange keys first

The two nodes agree on two passphrases, one for each direction, and exchange their PGP public keys by another channel. There is no key exchange inside the transport. Each node makes its key with the command of the [README](../README.md#quickstart).

## The client

```python
from hivemind_email.client import HiveMindEmailClient

client = HiveMindEmailClient(
    my_secret="to-satellite-passphrase",
    hub_secret="to-server-passphrase",
    hub_email="server@example.com",
    hub_pubkey=open("server.asc").read(),
    smtp_host="smtp.example.com", smtp_user="satellite@example.com",
    smtp_password="an-app-password", imap_host="imap.example.com",
    key_path="satellite.asc",
)
client.connect()
client.start()
print(client.wait_for_handshake(timeout=600))
```

The names `hub_secret`, `hub_pubkey`, `hub_email` are identifiers in the code. They mean the passphrase, key and address of the server.

With hivemind-core 5.4.1a1 the last line prints `False`: the server sends no handshake. A run of the real server plugin and client over an in-memory stand-in for the network gives:

```text
handshake completed: False
frames on the fake network: 0
connected peers on the server: []
```

The package also has a `hivemind-email-client` command. It reads the identity from the shared identity file and prints nothing that a user can act on.

---
[← Configure](configure.md) · [Home](index.md) · [Security →](security.md)
