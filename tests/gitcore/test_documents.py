import os

import pytest

from zuat.gitcore import GitRegistry


@pytest.mark.parametrize(
    ("write", "value", "expected"),
    [
        (GitRegistry._atomic_text, "révision\n", "révision\n"),
        (GitRegistry._atomic_json, {"z": 2, "a": 1}, '{\n  "a": 1,\n  "z": 2\n}\n'),
    ],
)
def test_private_documents_keep_their_format(tmp_path, write, value, expected):
    path = tmp_path / "nested" / "document"
    write(path, value)
    assert path.read_bytes() == expected.replace("\n", os.linesep).encode("utf-8")
    if os.name == "posix":
        assert path.stat().st_mode & 0o077 == 0


@pytest.mark.parametrize(
    ("write", "value"),
    [
        (GitRegistry._atomic_text, "next\n"),
        (GitRegistry._atomic_json, {"name": "next"}),
    ],
)
def test_failed_replacement_keeps_only_the_previous_document(
    tmp_path, monkeypatch, write, value
):
    path = tmp_path / "document"
    path.write_bytes(b"previous\n")

    def fail_replace(source, target):
        raise OSError("replacement failed")

    monkeypatch.setattr(os, "replace", fail_replace)
    with pytest.raises(OSError, match="replacement failed"):
        write(path, value)
    assert path.read_bytes() == b"previous\n"
    assert list(tmp_path.iterdir()) == [path]
