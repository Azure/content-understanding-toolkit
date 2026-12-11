# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("signature", "expected_code"),
    [("cu analyze", 0), ("az cu analyze", 0), ("az account show", 1), ("az custom show", 1)],
)
def test_requires_command_signature_under_expected_prefix(tmp_path, signature, expected_code):
    log = tmp_path / "refdoc.log"
    log.write_text("FOUND 1 command(s) from the extension.", encoding="utf-8")
    (tmp_path / "index.xml").write_text(
        '<document><desc objtype="clicommand"><desc_signature>'
        f"<desc_addname>{signature}</desc_addname></desc_signature>"
        "<desc_content><paragraph>See also az cu.</paragraph></desc_content>"
        "</desc></document>",
        encoding="utf-8",
    )
    result = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).with_name("verify_refdoc_result.py")),
            "--log", str(log),
            "--output-dir", str(tmp_path),
            "--command-prefix", "az cu",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == expected_code, result.stderr
    if expected_code:
        assert "no clicommand with prefix: az cu" in result.stderr
