"""The file of the private PGP key of a node."""
import os
import tempfile

from ovos_utils.log import LOG
from ovos_utils.xdg_utils import xdg_data_home
from remailers.keys import Credentials

# Every account can read this folder and put a file in it.
_SHARED_FOLDER = "/tmp"


def load_credentials(path: str) -> Credentials:
    """Load the key at *path*, or make one there that only its owner can read."""
    if os.path.isfile(path):
        _close_to_others(path)
        return Credentials(path)
    # Credentials writes a new key with the permissions of the umask, so the
    # key is made in a folder with mode 0700 and moved when it has mode 0600.
    with tempfile.TemporaryDirectory(dir=os.path.dirname(path) or ".") as private:
        new = os.path.join(private, os.path.basename(path))
        credentials = Credentials(new)
        os.chmod(new, 0o600)
        os.replace(new, path)
    return credentials


def load_default_credentials(name: str) -> Credentials:
    """Load the key *name* in the data directory of the user, or make one there."""
    folder = os.path.join(xdg_data_home(), "hivemind")
    path = os.path.join(folder, name)
    shared = os.path.join(_SHARED_FOLDER, name)
    if not os.path.isfile(path) and os.path.lexists(shared):
        LOG.warning("The PGP key %s is not used, because other accounts can read or replace a "
                    "file there. This node makes a new key at %s. Give the new public key to "
                    "the peer, then delete %s.", shared, path, shared)
    os.makedirs(folder, mode=0o700, exist_ok=True)
    return load_credentials(path)


def _close_to_others(path: str) -> None:
    if not os.stat(path).st_mode & 0o077:
        return
    try:
        os.chmod(path, 0o600)
    except OSError as exc:  # a read-only mount, or a file of another account
        LOG.warning("Other accounts can read the PGP key %s, and its mode cannot be changed: %s",
                    path, exc)
    else:
        LOG.warning("Other accounts could read the PGP key %s. Its mode is now 0600. Replace "
                    "the key if you do not trust them.", path)
