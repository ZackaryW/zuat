"""Process-lifetime registry exclusion, including abrupt process termination."""

from contextlib import ExitStack, contextmanager
from pathlib import Path

from zuuu.u6 import exclusive_lock

from zuat.gitcore.errors import RegistryLockedError


@contextmanager
def registry_lock(path: Path):
    """Translate contention only during acquisition, leaving caller errors intact."""
    with ExitStack() as stack:
        try:
            stack.enter_context(exclusive_lock(path))
        except BlockingIOError as error:
            raise RegistryLockedError(f"registry is locked: {path}") from error
        yield
