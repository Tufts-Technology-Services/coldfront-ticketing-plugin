# Ticket linked from ServiceNow

When: a ticketing admin links an incident filed in ServiceNow directly (by email or the portal) to
the request it's for, with the "Link a ServiceNow ticket" form on an allocation or project page.

ColdFront gives the customer's incident the request's correlation id, so it resolves that incident,
with the usual customer message, instead of filing its own. Nothing is emailed when linking.

Here the PI had also submitted the request in RCRM, so ColdFront had already opened its own
incident (INC0000001) for it. ColdFront marks that one as a duplicate of the customer's
(INC0000002), setting `u_duplicate_of`, and `parent` to the customer's, and nothing else, and
ServiceNow's own duplicate process takes it from there. ColdFront never sets the Closed state. When ColdFront hadn't opened one, such
as for a request an admin submitted, linking is the second step alone.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### ColdFront's own ticket marked as a duplicate

| Field | Value |
|---|---|
| Parent incident | INC0000002 |
| Duplicate of | INC0000002 |

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000001>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "correlation_id": "",
  "u_duplicate_of": "<sys_id of INC0000002>",
  "parent": "<sys_id of INC0000002>"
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
