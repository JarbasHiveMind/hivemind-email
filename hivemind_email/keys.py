"""The file of the private PGP key of a node."""
import os

from ovos_utils.log import LOG
from ovos_utils.xdg_utils import xdg_data_home
from remailers.keys import Credentials

# Every account can read this folder and put a file in it.
_SHARED_FOLDER = "/tmp"


def load_credentials(path: str) -> Credentials:
    """Load the key at *path*, or make one there that only its owner can read."""
    if not os.path.isfile(path):
        return _make_key(path)
    if os.stat(path).st_mode & 0o077:
        LOG.warning("Other accounts can use the PGP key %s. If they must not, make the account "
                    "of this node the owner of the file, then run `chmod 600` on it. Replace "
                    "the key when they could read it.", path)
    return Credentials(path)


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


def _make_key(path: str) -> Credentials:
    # An empty path keeps the key in memory. The caller gets this object, and
    # not the file, which another account could replace in a shared folder.
    creds = Credentials("", name=os.path.basename(path).split(".")[0])
    # O_EXCL refuses a file that another account put there in the meantime, and
    # with it a link, so a link of the user is resolved first.
    target = os.open(os.path.realpath(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(target, "w") as file:
        file.write(str(creds.private_key))
    LOG.info("Made the PGP key %s. The peer needs the public key of this node.", path)
    return creds
