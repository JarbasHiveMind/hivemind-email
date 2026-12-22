# Configure the server side
<!-- agent-hint
covers: the server.json block of the wormhole and the start of the bridge
source: hivemind_email/wormhole.py, hivemind_email/bridge.py
generated: no
verify: python3 -c "import re,json,sys;s=open('hivemind_email/wormhole.py').read();[sys.exit(k) for b in re.findall(r'\x60{3}json\n(.*?)\x60{3}',open('docs/configure.md').read(),re.S) for k in json.loads(b)['network_protocol']['hivemind-email-wormhole'] if not (chr(34)+k+chr(34) in s)]"
see: connect.md
-->

This page shows the two server surfaces: the wormhole plugin of hivemind-core, and the bridge.

**This transport does not carry a HiveMind session.** With hivemind-core 5.4.1a1 and hivemind-bus-client 1.3.4a1, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Wormhole in hivemind-core

The wormhole links the server to one peer. The file is `~/.config/hivemind-core/server.json`.

```json
{
  "network_protocol": {
    "hivemind-email-wormhole": {
      "my_secret": "to-server-passphrase",
      "peer_secret": "to-satellite-passphrase",
      "smtp_host": "smtp.example.com",
      "smtp_user": "server@example.com",
      "smtp_password": "an-app-password",
      "imap_host": "imap.example.com",
      "peer_email": "satellite@example.com",
      "peer_pubkey": "-----BEGIN PGP PUBLIC KEY BLOCK-----\n...\n-----END PGP PUBLIC KEY BLOCK-----\n",
      "key_path": "/var/lib/hivemind/email-server.asc",
      "poll_seconds": 60
    }
  }
}
```

`my_secret` is the passphrase that the server reads with. `peer_secret` is the passphrase that it sends with. The other node has the two in reverse. Start the server with `hivemind-core listen`. To keep the WebSocket transport, leave its `hivemind-websocket-plugin` key in the block.

The `hivemind-email-wormhole` command runs the wormhole without hivemind-core. It drops each message that it receives, so use the plugin.

## Bridge

The bridge is a client of hivemind-core. It connects over the WebSocket transport.

Add its client on the server:

```bash
hivemind-core add-client --name email-bridge --access-key my-key \
    --password 'correct-horse-battery-staple-42' --allow recognizer_loop:utterance
```

The bridge pins the server key in the shared identity file. It does not create that file. Make it first:

```bash
hivemind-client --shared set-identity --key my-key \
    --password 'correct-horse-battery-staple-42' --host 127.0.0.1 --port 5678
```

```bash
hivemind-email-bridge \
    --imap-host imap.example.com --imap-user assistant@example.com --imap-password 'an-app-password' \
    --smtp-host smtp.example.com \
    --hive-host 127.0.0.1 --hive-key my-key --hive-password 'correct-horse-battery-staple-42' \
    --allowed-senders me@example.com --subject-token 'a-long-token'
```

Each unread mail in the folder becomes one utterance from its sender, and the reply goes back by mail. Without `--allowed-senders`, the bridge answers each sender and logs a warning. `--required-subject` and `--subject-token` demand a text in the subject. The match ignores case.

## Docker

The `Dockerfile` and `docker-compose.yml` of the repository do not give a working image. The base image uses Python 3.14, and the package needs a version below 3.13 ([issue 25](https://github.com/JarbasHiveMind/hivemind-email/issues/25)).

---
[Home](index.md) · [Connect a client →](connect.md)
