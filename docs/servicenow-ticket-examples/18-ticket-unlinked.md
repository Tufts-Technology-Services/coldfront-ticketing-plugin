# Ticket unlinked

When: a ticketing admin undoes a link with the "unlink" control on the ticket card, for a ticket
linked to the wrong request. Only possible until the ticket is resolved.

ColdFront clears the incident's correlation id, with an internal work note saying who unlinked it,
and forgets the link. The request can then be linked again; left unlinked, ColdFront files its own
ticket, already resolved, when the request is done. Nothing is emailed. A duplicate that linking
marked stays marked.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Unlinked

**Work note (internal, not emailed)**

```text
Unlinked from RCRM (coldfront:allocation:1) by privera04.
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000001>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "correlation_id": "",
  "work_notes": "Unlinked from RCRM (coldfront:allocation:1) by privera04."
}
```

</details>
