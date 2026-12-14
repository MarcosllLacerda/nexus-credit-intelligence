"""Command-line entry points for local and container workflows."""

import argparse
import json

from nexus import data


def main():
    parser = argparse.ArgumentParser(prog="python -m nexus")
    parser.add_argument(
        "command",
        choices=[
            "acquire",
            "ingest",
            "warehouse",
            "train",
            "evaluate",
            "publish-data",
            "export",
            "verify-data",
            "audit-development",
            "all",
        ],
    )
    parser.add_argument("--profile", choices=["demo", "development", "full"], default="development")
    parser.add_argument("--zip", dest="archive")
    args = parser.parse_args()
    if args.command == "acquire":
        if not args.archive:
            parser.error("acquire exige --zip")
        data.acquire(args.archive)
        return
    if args.command == "verify-data":
        from nexus.audit import verify_data

        print(json.dumps(verify_data(args.archive), ensure_ascii=False, indent=2), flush=True)
        return
    if args.command in ("ingest", "all"):
        print(data.ingest(args.profile, args.archive), flush=True)
    if args.command in ("warehouse", "all"):
        from nexus.warehouse import build

        build()
    if args.command in ("train", "all"):
        from nexus.model import train

        print(train(args.profile), flush=True)
    if args.command in ("evaluate", "all"):
        from nexus.model import evaluate

        print(evaluate()["metrics"], flush=True)
    if args.command in ("publish-data", "all"):
        from nexus.analytics import materialize

        print(f"Tabelas no warehouse: {materialize()['table_count']}", flush=True)
    if args.command in ("audit-development", "all"):
        from nexus.research import audit_development

        audit = audit_development()
        print(f"Auditoria de desenvolvimento: {audit['folds']} folds.", flush=True)
    if args.command in ("export", "all"):
        from nexus.warehouse import export

        export()


if __name__ == "__main__":
    main()
