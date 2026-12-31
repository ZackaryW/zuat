"""The private journal must be available to a base Python installation."""

import re
import subprocess
import sys
from importlib.metadata import requires

from packaging.requirements import Requirement


def test_installed_zuat_identifies_a_pinned_gitjournal_provider():
    dependencies = map(Requirement, requires("zuat"))
    journal = next(dep for dep in dependencies if dep.name == "zptf")
    assert "git" in journal.extras
    assert journal.marker is None
    assert journal.url is not None, "A standalone install needs the ZPTF Git URL"
    assert re.fullmatch(r"git\+https://github\.com/ZackaryW/zptf(?:\.git)?@[0-9a-f]{40}", journal.url)


def test_base_install_provides_journal_and_bundle_source_without_cli():
    subprocess.run(
        [sys.executable, "-I", "-c", """
import sys
import zuat.pub
from zuat.utils.bundles.source import acquire
from zptf.git_journal import GitJournal
assert callable(GitJournal.checkout)
assert "click" not in sys.modules and "typer" not in sys.modules
"""],
        check=True,
    )
