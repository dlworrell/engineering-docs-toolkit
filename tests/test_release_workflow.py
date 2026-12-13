"""Test the release workflow's actual check-run filter with offline fixtures."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess

import pytest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"
# Read the jq program attached to the check-runs API call, not a second copy.
CHECK_RUNS_FILTER = re.compile(
    r'(?m)^[ ]+runs=\$\(gh api --paginate "[^"\n]*/check-runs\?[^"\n]+"[ ]*\\\n'
    r"[ ]+--jq '([^']+)'\)"
)


def filter_check_runs(rows):
    jq = shutil.which("jq")
    if jq is None:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            pytest.fail("jq must be installed in the GitHub Actions runner")
        pytest.skip("install jq to run the release-filter regression tests")
    programs = CHECK_RUNS_FILTER.findall(WORKFLOW.read_text(encoding="utf-8"))
    assert len(programs) == 1, "Could not find the release workflow's check-run filter"
    output = subprocess.run(
        [jq, "-r", programs[0]],
        input=json.dumps({"check_runs": rows}),
        env={"RELEASE_RUNS": " 111 123 "},
        text=True,
        capture_output=True,
        timeout=5,
        check=True,
    ).stdout
    return [tuple(line.split("\t")) for line in output.splitlines()]


def check(name, details_url, *, status="completed", conclusion="success"):
    return {"name": name, "details_url": details_url, "status": status, "conclusion": conclusion}


def action_run(run_id):
    return f"https://github.com/example/repo/actions/runs/{run_id}/job/99"


def test_excludes_prior_and_current_release_runs_but_keeps_unrelated_run():
    rows = [
        check("prior refused release", action_run(123), conclusion="failure"),
        check("current release", action_run(111), status="in_progress", conclusion=None),
        check("unrelated CI", action_run(456)),
    ]
    assert filter_check_runs(rows) == [("unrelated CI", "completed", "success")]


@pytest.mark.parametrize(
    "url", [action_run(12), None, "https://ci.example/check/7"],
    ids=["run-id-prefix", "null-details-url", "external-details-url"],
)
def test_unrelated_failure_remains_visible(url):
    assert filter_check_runs([check("external check", url, conclusion="failure")]) == [
        ("external check", "completed", "failure")
    ]
