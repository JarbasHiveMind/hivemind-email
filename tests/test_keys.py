"""The private PGP key of a node stays with the account that runs the node."""
import os
import stat

import pytest

from hivemind_email.client import HiveMindEmailClient
from hivemind_email.wormhole import EmailWormhole

CONFIG = {"smtp_host": "localhost", "smtp_user": "node@example.com", "smtp_password": "password"}


@pytest.fixture
def key_dir(tmp_path, monkeypatch):
    """The key folder in the data directory of the user, under the usual umask."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    previous = os.umask(0o022)
    yield tmp_path / "hivemind"
    os.umask(previous)


def _mode(path):
    return stat.S_IMODE(path.stat().st_mode)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="hivemind-email#26")
@pytest.mark.parametrize("node, name", [
    (EmailWormhole, "hivemind_email_wormhole.asc"),
    (HiveMindEmailClient, "hivemind_email_client.asc"),
])
def test_the_default_key_is_in_the_data_directory_and_only_its_owner_reads_it(key_dir, node, name):
    node(config=CONFIG)._build_carrier()

    assert (key_dir / name).is_file()
    assert _mode(key_dir / name) == 0o600


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="hivemind-email#26")
def test_only_the_owner_reads_a_key_made_at_a_configured_path(key_dir, tmp_path):
    key = tmp_path / "node.asc"

    EmailWormhole(config={**CONFIG, "key_path": str(key)})._build_carrier()

    assert _mode(key) == 0o600
