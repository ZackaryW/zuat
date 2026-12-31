import os
from pathlib import Path

import pytest

from zuat.gitcore import (
    GitRegistry,
    InvalidRegistryPathError,
    OperationKind,
    OperationOutcome,
    RegistryLockedError,
)
from zuat.gitcore.locking import registry_lock


def test_lock_resource_failure_is_not_contention(tmp_path, monkeypatch):
    failure = OSError("no locks available")

    def unavailable(*args):
        raise failure

    lock_call = "msvcrt.locking" if os.name == "nt" else "fcntl.flock"
    monkeypatch.setattr(lock_call, unavailable)
    with pytest.raises(OSError) as caught:
        with registry_lock(tmp_path / "registry.lock"):
            pytest.fail("entered transaction without a lock")
    assert caught.value is failure


def test_nested_work_preserves_blocking_error_and_releases_lock(tmp_path):
    failure = BlockingIOError("operation would block")
    with (
        GitRegistry(tmp_path / "registry") as first,
        GitRegistry(first.root) as second,
    ):
        with pytest.raises(BlockingIOError) as caught:
            with first.operation(), first.operation():
                raise failure
        assert caught.value is failure
        with second.operation():
            assert second.history() == ()


def test_second_registry_cannot_interleave_a_domain_transaction(
    tmp_path: Path,
) -> None:
    with GitRegistry(tmp_path / "registry") as first:
        with first.operation():
            with GitRegistry(first.root) as second:
                with pytest.raises(RegistryLockedError):
                    with second.operation():
                        second.append_event(
                            OperationKind.INSTALL, OperationOutcome.SUCCESS
                        )
        assert first.history() == ()


@pytest.mark.parametrize(
    "locator",
    ("../escape", "/absolute/path", r"C:\absolute\path", "skills/../escape"),
)
def test_hostile_native_locators_are_rejected_before_state_changes(
    tmp_path: Path, locator: str
) -> None:
    with GitRegistry(tmp_path / "registry") as registry:
        before = registry.projected_state()
        with pytest.raises(InvalidRegistryPathError):
            registry.ensure_asset_ref(
                agent="codex", kind="skill", scope="user", locator=locator
            )
        assert registry.projected_state() == before
        assert registry.history() == ()
