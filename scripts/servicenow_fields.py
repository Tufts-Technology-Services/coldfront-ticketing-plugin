"""Show incident fields' allowed values on a ServiceNow instance, and what existing incidents hold. Read-only.

Credentials come from an env file with SERVICENOW_URL, SERVICENOW_USERNAME and SERVICENOW_PASSWORD, read
literally (no shell expansion, so a password with `$` survives). Defaults to ~/.servicenow-test.env.

    uv run python scripts/servicenow_fields.py
    uv run python scripts/servicenow_fields.py --fields priority impact urgency
    uv run python scripts/servicenow_fields.py --incident INC1399838 INC1400001
    uv run python scripts/servicenow_fields.py --find-columns location building
    uv run python scripts/servicenow_fields.py --table sys_user --find-columns location building --user jdoe01
"""

import argparse
import sys
from pathlib import Path

import requests

DEFAULT_ENV_FILE = Path.home() / ".servicenow-test.env"
DEFAULT_FIELDS = ["priority", "impact", "urgency", "contact_type", "u_incident_type", "short_description"]
TIMEOUT = 30


def read_env_file(path: Path) -> dict:
    """KEY=VALUE lines, taken literally; blank lines, comments and `export ` prefixes are skipped."""
    values = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        values[key] = value
    return values


def build_session(env: dict) -> tuple[requests.Session, str]:
    missing = [k for k in ("SERVICENOW_URL", "SERVICENOW_USERNAME", "SERVICENOW_PASSWORD") if not env.get(k)]
    if missing:
        sys.exit(f"Missing from the env file: {', '.join(missing)}")
    session = requests.Session()
    session.auth = (env["SERVICENOW_USERNAME"], env["SERVICENOW_PASSWORD"])
    session.headers["Accept"] = "application/json"
    return session, env["SERVICENOW_URL"].rstrip("/")


def table_columns(session, base_url, table):
    response = session.get(f"{base_url}/api/now/ui/meta/{table}", timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()["result"]["columns"]


def find_columns(columns, words):
    """Names of the columns whose name or label contains any of `words`, case aside."""
    words = [word.lower() for word in words]
    return sorted(
        name
        for name, column in columns.items()
        if any(word in name.lower() or word in (column.get("label") or "").lower() for word in words)
    )


def show_field_metadata(columns, fields):
    """Type, flags, referenced table, default and choices (stored value -> label) for each field."""
    for name in fields:
        column = columns.get(name)
        if column is None:
            print(f"\n{name}: not an incident column")
            continue
        flags = [flag for flag in ("mandatory", "read_only") if column.get(flag)]
        print(f"\n{name} ({column.get('label')}): type={column.get('type')}", *flags)
        if column.get("reference"):
            print(f"  references: {column['reference']}")
        if column.get("max_length"):
            print(f"  max_length: {column['max_length']}")
        if column.get("default_value"):
            print(f"  default: {column['default_value']!r}")
        if column.get("dependent_on_field"):
            print(f"  depends on: {column['dependent_on_field']}")
        for choice in column.get("choices", []):
            print(f"  {choice.get('value')!r:40} {choice.get('label')}")


def show_records(session, base_url, table, key, values, fields):
    """Stored value and display label of each field on the records of `table` whose `key` is one of `values`."""
    for number in values:
        response = session.get(
            f"{base_url}/api/now/table/{table}",
            params={
                "sysparm_query": f"{key}={number}",
                "sysparm_fields": ",".join([key, *fields]),
                "sysparm_display_value": "all",
                "sysparm_limit": 1,
            },
            timeout=TIMEOUT,
        )
        if response.status_code == 404:  # an empty result is a 404 on this API
            print(f"\n{table} {number}: not found")
            continue
        response.raise_for_status()
        record = response.json()["result"][0]
        print(f"\n{table} {number}")
        for name in fields:
            field = record.get(name) or {}
            print(f"  {name:20} value={field.get('value')!r:34} label={field.get('display_value')!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV_FILE)
    parser.add_argument("--table", default="incident", help="table whose columns to describe (default incident)")
    parser.add_argument("--fields", nargs="+", help=f"columns to show (default {' '.join(DEFAULT_FIELDS)})")
    parser.add_argument(
        "--find-columns", nargs="+", default=[], metavar="WORD", help="show the columns whose name or label has WORD"
    )
    parser.add_argument("--incident", nargs="+", default=[], help="incident numbers to show these fields for")
    parser.add_argument("--user", nargs="+", default=[], help="UTLNs (sys_user.user_name) to show these fields for")
    args = parser.parse_args()

    session, base_url = build_session(read_env_file(args.env_file))
    print(f"Instance: {base_url}, table: {args.table}")
    columns = table_columns(session, base_url, args.table)
    fields = list(args.fields or [])
    if args.find_columns:
        fields += [name for name in find_columns(columns, args.find_columns) if name not in fields]
    elif not fields:
        fields = DEFAULT_FIELDS
    show_field_metadata(columns, fields)
    if args.incident:
        show_records(session, base_url, "incident", "number", args.incident, fields)
    if args.user:
        show_records(session, base_url, "sys_user", "user_name", args.user, fields)


if __name__ == "__main__":
    main()
