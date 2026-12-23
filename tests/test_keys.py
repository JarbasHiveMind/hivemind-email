"""The private PGP key of a node stays with the account that runs the node."""
import os
import stat

import pytest

from remailers.keys import Credentials

from hivemind_email import keys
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


@pytest.fixture
def warnings(monkeypatch):
    logged = []
    monkeypatch.setattr(keys.LOG, "warning", lambda text, *args: logged.append(text % args))
    return logged


def _mode(path):
    return stat.S_IMODE(path.stat().st_mode)


@pytest.mark.parametrize("node, name", [
    (EmailWormhole, "hivemind_email_wormhole.asc"),
    (HiveMindEmailClient, "hivemind_email_client.asc"),
])
def test_the_default_key_is_in_the_data_directory_and_only_its_owner_reads_it(key_dir, node, name):
    node(config=CONFIG)._build_carrier()

    assert (key_dir / name).is_file()
    assert _mode(key_dir / name) == 0o600


@pytest.mark.parametrize("node", [EmailWormhole, HiveMindEmailClient])
def test_only_the_owner_reads_a_key_made_at_a_configured_path(key_dir, tmp_path, node):
    key = tmp_path / "node.asc"

    node(config={**CONFIG, "key_path": str(key)})._build_carrier()

    assert _mode(key) == 0o600


def test_a_key_in_the_shared_folder_is_reported_and_not_used(key_dir, tmp_path, monkeypatch, warnings):
    shared = tmp_path / "shared"
    shared.mkdir()
    planted = Credentials(str(shared / "hivemind_email_wormhole.asc"))
    monkeypatch.setattr(keys, "_SHARED_FOLDER", str(shared))

    first = EmailWormhole(config=CONFIG)._build_carrier().creds
    second = EmailWormhole(config=CONFIG)._build_carrier().creds

    assert first.pubkey != planted.pubkey
    assert second.pubkey == first.pubkey
    assert len(warnings) == 1
    assert str(shared / "hivemind_email_wormhole.asc") in warnings[0]


def test_an_existing_key_at_a_configured_path_is_kept_as_it_is(key_dir, tmp_path, warnings):
    key = tmp_path / "node.asc"
    existing = Credentials(str(key))
    key.chmod(0o640)

    carrier = EmailWormhole(config={**CONFIG, "key_path": str(key)})._build_carrier()

    assert carrier.creds.pubkey == existing.pubkey
    assert _mode(key) == 0o640
    assert len(warnings) == 1
    assert str(key) in warnings[0]


def test_a_link_to_a_missing_file_stays_and_the_key_is_made_at_its_target(tmp_path):
    (tmp_path / "vault").mkdir()
    link = tmp_path / "node.asc"
    link.symlink_to(tmp_path / "vault" / "key.asc")

    keys.load_credentials(str(link))

    assert link.is_symlink()
    assert _mode(tmp_path / "vault" / "key.asc") == 0o600


def test_a_file_that_appears_while_the_key_is_made_is_not_used(tmp_path, monkeypatch):
    key = tmp_path / "node.asc"
    create = keys.create_private_key

    def slow(name):
        key.write_text("planted")
        return create(name=name)

    monkeypatch.setattr(keys, "create_private_key", slow)

    with pytest.raises(FileExistsError):
        keys.load_credentials(str(key))
    assert key.read_text() == "planted"


def test_a_relative_path_without_the_asc_suffix_works(key_dir, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    made = keys.load_credentials("node.key")

    assert _mode(tmp_path / "node.key") == 0o600
    assert keys.load_credentials("node.key").pubkey == made.pubkey
    assert [p.name for p in tmp_path.iterdir()] == ["node.key"]
