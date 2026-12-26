"""The supported output profile, exercised end to end (examples/canonical-document)."""

import hashlib
import shutil
import sys
import tomllib
from pathlib import Path

import pytest

from edt.build import build_project
from edt.check import check_project
from edt.cli import main
from edt.config import ConfigError

REPOSITORY = Path(__file__).resolve().parents[1]
EXAMPLE = REPOSITORY / "examples" / "canonical-document"


@pytest.fixture
def project(tmp_path):
    canonical = tmp_path / "output" / "import" / "edom" / "canonical-document.edom.json"
    canonical.parent.mkdir(parents=True)
    shutil.copy(EXAMPLE / "document.edom.json", canonical)
    shutil.copy(EXAMPLE / "edt.toml", tmp_path)
    return tmp_path


def _digests():
    lines = (EXAMPLE / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    return {name: digest for digest, name in (line.split("  ") for line in lines)}


def test_example_rebuilds_to_the_retained_files(project):
    build_project(project)

    assert check_project(project) == []
    built = {
        path.name: path
        for path in (*(project / "output").glob("book.*"), *(project / "reports/document").iterdir())
        if path.name != "book.hash"
    }
    retained = {path.name for path in (EXAMPLE / "expected").iterdir()}
    assert set(built) == retained
    for name in retained:
        assert built[name].read_bytes() == (EXAMPLE / "expected" / name).read_bytes(), name


def test_retained_files_match_their_digests():
    digests = _digests()
    files = {
        path.relative_to(EXAMPLE).as_posix()
        for path in (EXAMPLE / "document.edom.json", EXAMPLE / "edt.toml", *(EXAMPLE / "expected").iterdir())
    }
    assert set(digests) == files
    for name, digest in digests.items():
        assert hashlib.sha256((EXAMPLE / name).read_bytes()).hexdigest() == digest, name


def test_unsupported_input_type_is_refused_before_anything_is_written(project):
    settings = project / "edt.toml"
    settings.write_text(
        settings.read_text(encoding="utf-8")
        + '\n[[sources]]\nid = "manual"\ntype = "docx"\npath = "manual.docx"\n',
        encoding="utf-8",
    )
    with pytest.raises(
        ConfigError,
        match=r"sources\[1\]\.type must be one of: markdown, pdf; got docx",
    ):
        build_project(project)
    assert not (project / "output" / "book.html").exists()
    assert not (project / "reports").exists()


def test_cli_reports_unsupported_input_without_a_traceback(project, monkeypatch, capsys):
    settings = project / "edt.toml"
    settings.write_text(
        '[[sources]]\nid = "manual"\ntype = "docx"\npath = "manual.docx"\n', encoding="utf-8"
    )
    monkeypatch.chdir(project)
    monkeypatch.setattr(sys, "argv", ["edt", "build"])
    with pytest.raises(SystemExit) as stopped:
        main()
    assert stopped.value.code == 2
    assert capsys.readouterr().err == (
        "edt: sources[1].type must be one of: markdown, pdf; got docx\n"
    )


def test_every_package_folder_is_installed():
    settings = tomllib.loads((REPOSITORY / "pyproject.toml").read_text(encoding="utf-8"))
    folders = {
        ".".join(path.parent.relative_to(REPOSITORY).parts)
        for path in (REPOSITORY / "edt").rglob("__init__.py")
    }
    assert set(settings["tool"]["setuptools"]["packages"]) == folders
