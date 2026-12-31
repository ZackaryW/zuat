from pathlib import Path

from zuat.gitcore import (
    AssetEvidence,
    Authority,
    GitRegistry,
    OperationKind,
    OperationOutcome,
)


def test_interrupted_operation_becomes_an_indeterminate_recovery_event(
    tmp_path: Path,
) -> None:
    root = tmp_path / "registry"
    with GitRegistry(root) as registry:
        ref = registry.ensure_asset_ref(
            agent="codex",
            kind="skill",
            scope="user",
            locator="skills/reviewer",
        )
        before = AssetEvidence(ref, "sha256:before", Authority.UNAUTHORITATIVE)
        interrupted_id = registry.begin_operation(
            OperationKind.INSTALL,
            profile="default",
            before=(before,),
        )
        assert registry.recovery_marker.exists()
        assert registry.projected_state().profile("default").assets == ()

    with GitRegistry(root) as recovered:
        event = recovered.history()[-1]
        assert event.kind is OperationKind.RECOVERY
        assert event.outcome is OperationOutcome.INDETERMINATE
        assert event.metadata["interrupted_operation_id"] == interrupted_id
        assert event.before == (before,)
        assert recovered.projected_state().profile("default").assets == ()
        assert not recovered.recovery_marker.exists()


def test_abrupt_exit_before_or_after_switch_publication(tmp_path):
    import subprocess
    import sys

    for published in (False, True):
        root = tmp_path / str(published)
        with GitRegistry(root) as registry:
            registry.create_profile("work")
        result = subprocess.run([sys.executable, "-c", """
import os, sys
from zuat.gitcore import GitRegistry
with GitRegistry(sys.argv[1]) as registry, registry.operation():
    key = registry.begin_operation("profile-switch", profile="work")
    print(key, flush=True)
    if sys.argv[2] == "True":
        registry.record_profile_switch("work", "success", operation_id=key)
    os._exit(23)
""", str(root), str(published)], text=True, capture_output=True, timeout=20)
        assert result.returncode == 23, result.stderr
        key = result.stdout.strip()
        for _ in range(2):
            with GitRegistry(root) as recovered:
                assert not recovered.recovery_marker.exists()
                created, final = recovered.history()
                assert created.kind is OperationKind.PROFILE_CREATE
                if published:
                    assert final.operation_id == key
                    assert final.outcome is OperationOutcome.SUCCESS
                    assert recovered.projected_state().selected_profile == "work"
                else:
                    assert final.metadata["interrupted_operation_id"] == key
                    assert final.outcome is OperationOutcome.INDETERMINATE
                    assert recovered.projected_state().selected_profile == "default"
