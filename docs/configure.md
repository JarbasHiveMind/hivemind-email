# Configure the server side
<!-- agent-hint
covers: the server.json block of the wormhole and the start of the bridge
source: hivemind_email/wormhole.py, hivemind_email/bridge.py
generated: no
verify: python3 -c "import re,json,sys;s=open('hivemind_email/wormhole.py').read();[sys.exit(k) for b in re.findall(r'\x60{3}json\n(.*?)\x60{3}',open('docs/configure.md').read(),re.S) for k in json.loads(b)['network_protocol']['hivemind-email-wormhole'] if not (chr(34)+k+chr(34) in s)]"
see: connect.md
-->

This page shows the two server surfaces: the wormhole plugin of hivemind-core, and the bridge.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 23](https://github.com/JarbasHiveMind/hivemind-email/issues/23)). The bridge answers each mail that it accepts with an error text ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

## Mail account

Each node needs a mailbox that offers SMTP and IMAP over TLS. Turn on IMAP access when your provider has that setting. In the examples, `an-app-password` is an app password of the mail account. For Gmail, make an [app password](https://myaccount.google.com/apppasswords) and do not use the account password.

## Server

hivemind-core passes each utterance to its agent. The default agent is OVOS on `127.0.0.1:8181`. Without a running agent, a question gets no answer.

## Wormhole in hivemind-core

The wormhole links the server to one peer. Install `hivemind-email` in the environment of hivemind-core. Add the `hivemind-email-wormhole` key to the `network_protocol` block of `~/.config/hivemind-core/server.json`.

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

Make the key as the user that runs the server, because that user must be able to read the file. When the file is missing, the server makes it, and then the folder must be writable by that user. [Connect a client](connect.md#exchange-keys-first) shows how to make the two keys.

`my_secret` is the passphrase that the server reads with. `peer_secret` is the passphrase that it sends with. The other node has the two in reverse. Start the server with `hivemind-core listen`. To keep the WebSocket transport, leave its `hivemind-websocket-plugin` key in the block.

The `hivemind-email-wormhole` command runs the wormhole without hivemind-core. It drops each message that it receives, so use the plugin.

## Bridge

The bridge is a client of hivemind-core. It connects over the WebSocket transport when it accepts the first mail.

Add its client on the server:

```bash
hivemind-core add-client --name email-bridge --access-key my-key \
    --password 'correct-horse-battery-staple-42' --allow recognizer_loop:utterance
```

Then start the bridge with the same access key and password:

```bash
hivemind-email-bridge \
    --imap-host imap.example.com --imap-user assistant@example.com --imap-password 'an-app-password' \
    --smtp-host smtp.example.com \
    --hive-host 127.0.0.1 --hive-key my-key --hive-password 'correct-horse-battery-staple-42' \
    --allowed-senders me@example.com --subject-token 'a-long-token'
```

The bridge takes each unread mail that passes its filters as one utterance of the sender. It sends a reply by mail. The reply is `Sorry, something went wrong processing your request.` ([issue 24](https://github.com/JarbasHiveMind/hivemind-email/issues/24)).

Without `--allowed-senders`, the bridge answers each sender and logs a warning. `--required-subject` and `--subject-token` demand a text in the subject. The match ignores case.

The bridge has an identity of its own in `~/.config/hivemind/email-bridge/`. It keeps its keys and the pinned server key there. When that folder has no `_identity.json` and the shared `~/.config/hivemind/_identity.json` exists, the bridge uses the shared file.

## Docker

The `Dockerfile` and `docker-compose.yml` of the repository do not give a working image. The base image uses Python 3.14, and the package needs a version below 3.13. The compose file also has no variable for the HiveMind password of the bridge ([issue 25](https://github.com/JarbasHiveMind/hivemind-email/issues/25)).

---
[Home](index.md) · [Connect a client →](connect.md)
