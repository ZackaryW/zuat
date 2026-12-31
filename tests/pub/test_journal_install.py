"""The private journal must be available to a base Python installation."""

import subprocess
import sys


def test_base_install_provides_journal_and_bundle_source_without_cli():
    subprocess.run(
        [sys.executable, "-I", "-c", """
import sys
from importlib.metadata import requires
import zuat.pub
from zuat.utils.bundles.source import acquire
from zptf.git_journal import GitJournal
assert callable(GitJournal.checkout)
assert any(r.startswith("zptf[git]") for r in requires("zuat"))
assert "click" not in sys.modules and "typer" not in sys.modules
"""],
        check=True,
    )
