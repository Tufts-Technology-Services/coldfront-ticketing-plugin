# Ticket linked from ServiceNow

When: a ticketing admin links an incident filed in ServiceNow directly (by email or the portal) to
the request it's for, with the "Link a ServiceNow ticket" form on an allocation or project page.

ColdFront gives the customer's incident the request's correlation id, so it resolves that incident,
with the usual customer message, instead of filing its own. Nothing is emailed when linking.

Here the PI had also submitted the request in RCRM, so ColdFront had already opened its own
incident (INC0000001) for it. That one is marked as a duplicate of the customer's (INC0000002) and
left open, assigned to the admin who linked it unless someone already picked it up, for staff to
close in ServiceNow: ColdFront never sets the Closed state. When ColdFront hadn't opened one, such
as for a request an admin submitted, linking is the second step alone.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### ColdFront's own ticket marked as a duplicate

| Field | Value |
|---|---|
| Duplicate of | INC0000002 |
| Assigned to | privera04 |

**Work note (internal, not emailed)**

```text
Duplicate of INC0000002, which privera04 linked to this request in RCRM. RCRM will resolve INC0000002; close this one in ServiceNow.
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000001>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "assigned_to": "<sys_id of privera04>",
  "correlation_id": "",
  "u_duplicate_of": "<sys_id of INC0000002>",
  "work_notes": "Duplicate of INC0000002, which privera04 linked to this request in RCRM. RCRM will resolve INC0000002; close this one in ServiceNow."
}
```

</details>

### The customer's ticket linked

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "correlation_id": "coldfront:allocation:1"
}
```

</details>
