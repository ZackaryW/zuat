"""Upgrade and continue one registry through the public service."""

import json
import subprocess
import sys

import pytest
from git import Repo

from zuat.gitcore import GitRegistry, RegistryError
from zuat.pub import Zuat


def legacy_tree(root):
    # Build an existing checkout independently of the current registry writer.
    with Repo.init(root, initial_branch="zuat-journal") as repo:
        (root / "catalog.json").write_text("{}\n")
        (root / "selected-profile").write_text("work\n")
        for name in ("default", "work"):
            folder = root / "profiles" / name
            folder.mkdir(parents=True)
            (folder / ".profile.json").write_text(json.dumps({"name": name}))
        ops = root / "operations"
        ops.mkdir()
        for seq, kind, key, profile, earlier in (
            (1, "profile-create", "op_new", "work", None),
            (2, "profile-switch", "op_select", "default", None),
            (3, "revert", "op_revert", "work", "op_select"),
        ):
            doc = dict(operation_id=key, sequence=seq, kind=kind, outcome="success",
                       profile=profile, forced=False, before=[], after=[], reverts=earlier,
                       completeness="complete", diagnostics=[], metadata={})
            (ops / f"{seq:012d}-{key}.json").write_text(json.dumps(doc))
        repo.git.add("-A")
        repo.index.commit("existing registry")
    return {p: p.read_bytes() for p in ops.iterdir()}


def test_upgrade_continues_the_host_checkout_in_place(tmp_path, monkeypatch):
    from zptf import Registry
    from zptf.git_journal import GitJournal

    root = tmp_path / "registry"
    monkeypatch.setenv("HOME", str(tmp_path))
    old = legacy_tree(root)
    external = Registry(namespace="app")
    with GitRegistry(root) as registry, registry.operation():
        assert registry.event("op_revert").reverts == "op_select"
        created = registry.create_profile("next")
        assert created.sequence == 4
    with Zuat(root=root, home=tmp_path / "home") as service:
        result = service.history()
        assert result.profile == "work"
        assert result.history[-1] == created and len(result.history) == 4
    assert all(p.read_bytes() == data for p, data in old.items())
    assert not external.has(GitJournal)
    assert not (tmp_path / ".zptf").exists()
    assert (root / ".git/zuat/binding.json").is_file()
    with Repo(root) as repo:
        assert len(list(repo.iter_commits())) == 2
        assert not repo.is_dirty()


def test_upgrade_rejects_staged_data_and_broken_history_before_mutation(tmp_path):
    root = tmp_path / "registry"
    old = legacy_tree(root)
    with Repo(root) as repo:
        (root / "private").write_text("unrelated")
        repo.index.add(["private"])
        with pytest.raises(RegistryError):
            with GitRegistry(root) as registry:
                registry.create_profile("new")
        assert repo.git.diff("--cached", "--name-only") == "private"
        assert not (root / "profiles/new").exists()
        repo.index.remove(["private"])
        sorted(old)[1].unlink()
        with pytest.raises(RegistryError):
            with GitRegistry(root) as registry:
                registry.create_profile("new")
        assert not (root / "profiles/new").exists()
        assert len(list(repo.iter_commits())) == 1


def test_second_process_cannot_append_even_without_an_explicit_transaction(tmp_path):
    root = tmp_path / "registry"
    with GitRegistry(root) as registry, registry.operation():
        result = subprocess.run([sys.executable, "-c", """
import sys
from zuat.gitcore import GitRegistry, RegistryLockedError
try:
    with GitRegistry(sys.argv[1]) as r:
        r.append_event("install", "success")
except RegistryLockedError:
    sys.exit(0)
sys.exit(1)
""", str(root)], capture_output=True, timeout=20)
        assert result.returncode == 0, result.stderr
        assert registry.history() == ()
