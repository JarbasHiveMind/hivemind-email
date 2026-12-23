"""The bridge and the email client each have an identity of their own.

hivemind-core pins the key of a client on first contact and refuses that
client with another key.
"""
from queue import Queue
from unittest.mock import MagicMock

import pytest
from hivemind_bus_client import HiveMessageBusClient
from hivemind_bus_client.identity import NodeIdentity
from hivescope import TopologyBuilder
from json_database import JsonStorage
from ovos_bus_client.message import Message

from hivemind_email.bridge import EmailBridge
from hivemind_email.client import HiveMindEmailClient

KEY = "test-access-key"
PASSWORD = "pinned-horse-battery-staple-92"


class Server:
    """A real hivemind-core on a loopback port."""

    def __init__(self):
        self._builder = TopologyBuilder()
        master = self._builder.add_master("M0", use_loopback=True)
        master.register_satellite(KEY, password=PASSWORD,
                                  allowed_types=["recognizer_loop:utterance"])
        self._builder.start_all()
        self.port = int(master.network_protocol.url.rstrip("/").rsplit(":", 1)[1])
        self._received = Queue()
        master.agent_protocol.bus.on("recognizer_loop:utterance", self._received.put)

    def assert_accepts(self, client):
        """The server refuses a wrong key after connect() returned, so send."""
        client.emit_mycroft(Message("recognizer_loop:utterance", {"utterances": ["hello"]}))
        assert self._received.get(timeout=30).data["utterances"] == ["hello"]

    def stop(self):
        self._builder.stop_all()


@pytest.fixture
def config_home(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    return tmp_path / "hivemind"


@pytest.fixture
def server(config_home):
    server = Server()
    yield server
    server.stop()


def _provision(identity_file, server):
    """What `hivemind-client set-identity` stores."""
    identity = NodeIdentity(identity_file=JsonStorage(str(identity_file)))
    identity.access_key = KEY
    identity.password = PASSWORD
    identity.default_master = "ws://127.0.0.1"
    identity.default_port = server.port
    identity.save()


def _start_and_stop(server):
    bridge = EmailBridge(MagicMock(from_addr=""), hive_host="ws://127.0.0.1", hive_port=server.port,
                         hive_key=KEY, hive_password=PASSWORD)
    client = bridge._get_hm_client()
    server.assert_accepts(client)
    client.close()


def test_the_first_start_creates_a_key_and_the_next_start_uses_it(server, config_home):
    key_file = config_home / "email-bridge" / "unnamed-node_noise.key"

    _start_and_stop(server)
    created = key_file.read_bytes()
    _start_and_stop(server)

    assert key_file.read_bytes() == created
    assert not (config_home / "_identity.json").exists()


def test_an_installation_with_only_the_shared_file_keeps_its_key(server, config_home):
    config_home.mkdir(exist_ok=True)
    _provision(config_home / "_identity.json", server)
    # the server pins the key of the shared identity
    client = HiveMessageBusClient(identity=NodeIdentity())
    client.connect(handshake_max_retries=2)
    server.assert_accepts(client)
    client.close()

    _start_and_stop(server)

    assert not (config_home / "email-bridge").exists()


def test_the_client_creates_its_own_key_and_uses_it_again(config_home):
    key_file = config_home / "email-client" / "unnamed-node.pem"

    HiveMindEmailClient(_carrier=MagicMock()).connect()
    created = key_file.read_bytes()
    HiveMindEmailClient(_carrier=MagicMock()).connect()

    assert key_file.read_bytes() == created
    assert list(config_home.iterdir()) == [config_home / "email-client"]
