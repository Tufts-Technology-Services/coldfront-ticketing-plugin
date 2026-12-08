"""File test incidents on a dev ServiceNow instance through the plugin's own client, and check what it stored.

Checks the fields ColdFront sets on every ticket and the duplicate marking:

  A  a request ticket: caller --caller -> Type Request, P4 (impact 3, urgency 2), the caller's location
  B  a failure ticket: caller --admin, Type Incident, Channel monitoring -> the admin's location
  C  a failure ticket with the service account as caller -> no location
  D  marked a duplicate of A, as linking does -> u_duplicate_of and parent both A

WRITES to the instance in the env file (default ~/.servicenow-test.env): four incidents, then resolves
them unless --keep. It refuses a URL without "dev" in it. Contact person on all four is --contact
(default --admin), with no watch list, so any email ServiceNow sends goes to them, not to --caller.

    uv run python scripts/dev_ticket_check.py --caller jdoe01 --admin admin01 --service-account svc_account
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

from servicenow_fields import DEFAULT_ENV_FILE, read_env_file

from ticketing.client import ServiceNowClient
from ticketing.tickets import (
    CLOSE_CODE_SOLVED_REMOTELY,
    CONTACT_TYPE_EMAIL,
    CONTACT_TYPE_MONITORING,
    INCIDENT_TYPE_INCIDENT,
    STATE_RESOLVED,
    ServiceNowIncident,
)

SHOWN_FIELDS = [
    "number",
    "u_incident_type",
    "priority",
    "impact",
    "urgency",
    "contact_type",
    "caller_id",
    "u_contact_person",
    "location",
    "parent",
    "u_duplicate_of",
    "state",
]


def read_back(client, sys_id) -> dict:
    """The incident's fields as {name: (stored value, label)}."""
    response = client.session.get(
        f"{client.base_url}/api/now/v1/table/incident/{sys_id}",
        params={"sysparm_fields": ",".join(SHOWN_FIELDS), "sysparm_display_value": "all"},
        timeout=client.timeout,
    )
    response.raise_for_status()
    result = response.json()["result"]
    return {
        name: ((result.get(name) or {}).get("value"), (result.get(name) or {}).get("display_value"))
        for name in SHOWN_FIELDS
    }


def user_location(client, utln) -> tuple:
    """(sys_id, label) of the user's sys_user.location, for comparing with what the incident got."""
    response = client.session.get(
        f"{client.base_url}/api/now/v1/table/sys_user",
        params={"sysparm_query": f"user_name={utln}", "sysparm_fields": "location", "sysparm_display_value": "all"},
        timeout=client.timeout,
    )
    if response.status_code == 404:
        return (None, None)
    response.raise_for_status()
    location = (response.json()["result"] or [{}])[0].get("location") or {}
    return (location.get("value") or None, location.get("display_value") or None)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV_FILE)
    parser.add_argument("--caller", required=True, help="UTLN of a user with a location, the affected client")
    parser.add_argument("--admin", required=True, help="UTLN of an admin, caller on the failure ticket")
    parser.add_argument("--service-account", required=True, help="TICKETING_ASSIGNED_TO's UTLN")
    parser.add_argument("--contact", help="UTLN set as contact person on every ticket (default --admin)")
    parser.add_argument("--keep", action="store_true", help="leave the incidents open")
    args = parser.parse_args()
    contact = args.contact or args.admin

    env = read_env_file(args.env_file)
    url = env.get("SERVICENOW_URL", "")
    if "dev" not in url:
        sys.exit(f"Refusing to write to {url!r}: this script is for a dev instance")
    client = ServiceNowClient(
        url, env["SERVICENOW_USERNAME"], env["SERVICENOW_PASSWORD"], no_location_for=[args.service_account]
    )
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    def file_incident(label, **fields):
        incident = ServiceNowIncident(
            u_contact_person=contact,
            short_description=f"ColdFront dev check {stamp} {label} (test, please ignore)",
            description="Filed by coldfront-ticketing's scripts/dev_ticket_check.py to check the fields it sets.",
            correlation_id=f"coldfront-devcheck:{stamp}:{label}",
            **fields,
        )
        ref = client.create_incident(incident)
        print(f"Filed {label}: {ref.number}")
        return ref

    a = file_incident("A-request", caller_id=args.caller, contact_type=CONTACT_TYPE_EMAIL)
    b = file_incident(
        "B-failure-admin",
        caller_id=args.admin,
        contact_type=CONTACT_TYPE_MONITORING,
        u_incident_type=INCIDENT_TYPE_INCIDENT,
    )
    c = file_incident(
        "C-failure-service-account",
        caller_id=args.service_account,
        contact_type=CONTACT_TYPE_MONITORING,
        u_incident_type=INCIDENT_TYPE_INCIDENT,
    )
    d = file_incident("D-duplicate", caller_id=args.caller, contact_type=CONTACT_TYPE_EMAIL)
    # what linking.link_ticket sends for ColdFront's own incident
    client.update_incident(d.sys_id, {"correlation_id": "", "u_duplicate_of": a.sys_id, "parent": a.number})

    caller_location = user_location(client, args.caller)
    admin_location = user_location(client, args.admin)
    print(f"\n{args.caller}'s location: {caller_location[1]!r}; {args.admin}'s: {admin_location[1]!r}")

    expected = {
        a: {"u_incident_type": "Request", "location": caller_location[0]},
        b: {"u_incident_type": "Incident", "contact_type": "monitoring", "location": admin_location[0]},
        c: {"u_incident_type": "Incident", "location": None},
        d: {"location": caller_location[0], "parent": a.sys_id, "u_duplicate_of": a.sys_id},
    }
    failures = 0
    for ref, checks in expected.items():
        stored = read_back(client, ref.sys_id)
        checks = {"priority": "4", "impact": "3", "urgency": "2", **checks}
        print(f"\n{ref.number}")
        for name in SHOWN_FIELDS[1:]:
            value, label = stored[name]
            verdict = ""
            if name in checks:
                ok = (value or None) == checks[name]
                failures += not ok
                verdict = "ok  " if ok else f"FAIL (expected {checks[name]!r})"
            print(f"  {verdict:6} {name:18} {value!r:36} {label!r}")

    if not args.keep:
        for ref in (a, b, c, d):
            client.update_incident(
                ref.sys_id,
                {
                    "state": STATE_RESOLVED,
                    "close_code": CLOSE_CODE_SOLVED_REMOTELY,
                    "close_notes": "ColdFront dev check, resolved by the script.",
                    "assigned_to": args.service_account,
                },
            )
        print("\nResolved all four (pass --keep to leave them open).")
    print(f"\n{failures} check(s) failed" if failures else "\nAll checks passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
