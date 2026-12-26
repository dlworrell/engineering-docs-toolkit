import argparse
import json
import sys
from pathlib import Path

from .build import build_project
from .check import check_project
from .config import ConfigError
from .doctor import doctor_project
from .document_reports import generate_document_reports
from .html import write_edom_html
from .init_project import init_project
from .pdf_import import import_pdf
from .project_import import import_project
from .translation_memory import add_term
from .unified_import import materialize_import_manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="edt",
        description="Engineering Documents Toolkit",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("build", help="build the current EDT project")
    sub.add_parser("check", help="check generated project output")
    sub.add_parser("doctor", help="check configured external dependencies")
    sub.add_parser("init", help="initialize an EDT project")
    project_import = sub.add_parser(
        "import",
        help="run the project import pipeline",
    )
    project_import.add_argument("--manifest")
    report = sub.add_parser(
        "report",
        help="validate canonical EDOM and generate document reports",
    )
    report.add_argument(
        "--document",
        default="output/import/edom/canonical-document.edom.json",
    )
    report.add_argument("--output", default="reports/document")
    imp = sub.add_parser("import-pdf", help="write PDF import notes")
    imp.add_argument("source")
    imp.add_argument("output")
    mem = sub.add_parser("tm-add", help="add a translation-memory term")
    mem.add_argument("database")
    mem.add_argument("source")
    mem.add_argument("target")
    args = parser.parse_args()
    try:
        _run(args)
    except ConfigError as error:
        print(f"edt: {error}", file=sys.stderr)
        raise SystemExit(2) from None


def _run(args: argparse.Namespace) -> None:
    if args.command in (None, "build"):
        build_project()
    elif args.command == "check":
        issues = check_project(Path.cwd())
        for issue in issues:
            print(issue)
        raise SystemExit(1 if issues else 0)
    elif args.command == "doctor":
        doctor_report = doctor_project(Path.cwd())
        print(doctor_report.to_text(), end="")
        raise SystemExit(0 if doctor_report.ready else 3)
    elif args.command == "init":
        init_project(Path.cwd())
    elif args.command == "import":
        root = Path.cwd()
        if args.manifest is not None:
            manifest = Path(args.manifest)
        elif (root / "edt.toml").exists():
            manifest = materialize_import_manifest(root)
        else:
            manifest = Path("edt/project.yml")
        result = import_project(root, manifest)
        canonical_path = (
            result.config.output_dir / "canonical-document.edom.json"
        )
        if canonical_path.exists():
            document_payload = json.loads(
                canonical_path.read_text(encoding="utf-8")
            )
            generate_document_reports(
                document_payload,
                result.config.report_dir / "document",
            )
            write_edom_html(
                canonical_path,
                result.config.output_dir.parent / "document.html",
            )
        print(f"wrote {result.report_path}")
    elif args.command == "report":
        document_path = Path(args.document)
        document_payload = json.loads(
            document_path.read_text(encoding="utf-8")
        )
        result = generate_document_reports(
            document_payload,
            Path(args.output),
        )
        print(f"wrote {result.report_dir}")
    elif args.command == "import-pdf":
        import_pdf(Path(args.source), Path(args.output))
    elif args.command == "tm-add":
        add_term(Path(args.database), args.source, args.target)


if __name__ == "__main__":
    main()
