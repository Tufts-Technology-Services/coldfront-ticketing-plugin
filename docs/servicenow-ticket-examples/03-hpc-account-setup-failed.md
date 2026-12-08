# HPC account setup failed (admins only)

When: setting up an HPC account fails (`hpc_account_provisioning_failed`).

Only admins are on this ticket; the user isn't emailed. It is a child of the account's own ticket
when there is one (as in this example, where the account was waiting for a UID). A repeat failure
adds a work note instead of another ticket, and a later success resolves it. A failure after
that reopens it, with a work note.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Opened

Opened with no state, so ServiceNow starts it New in the group's queue.

| Field | Value |
|---|---|
| Short description | HPC Account Setup Failed \| jdoe01 |
| Type | Incident |
| Caller (not emailed) | svc_rcrm (`TICKETING_ASSIGNED_TO`) |
| Contact person (emailed) | svc_rcrm (`TICKETING_ASSIGNED_TO`) |
| Channel (contact_type) | monitoring |
| Business service | High Performance Computing (HPC) |
| Action | Activate/Setup/Install |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| Parent incident | INC0000001 |
| State | New (1) |

**Description (not emailed by itself, but ends every email the contact person and watch list get)**

```text
Setting up an HPC account failed in RCRM. The user hasn't been told.

User:     Jordan Doe (jdoe01)
Email:    jordan.doe@tufts.edu
Reason:   Could not create home directory /cluster/home/jdoe01: permission denied
Request:  INC0000001

When setting it up succeeds, RCRM welcomes the user and resolves this ticket.
```

Nothing customer-visible: no one is emailed.

<details>

<summary>Table API request</summary>

```http
POST /api/now/v1/table/incident?sysparm_fields=sys_id,number&sysparm_exclude_reference_link=true
```

```json
{
  "u_incident_type": "Incident",
  "u_contact_person": "<sys_id of svc_rcrm>",
  "caller_id": "<sys_id of svc_rcrm>",
  "contact_type": "monitoring",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of High Performance Computing (HPC)>",
  "short_description": "HPC Account Setup Failed | jdoe01",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "parent": "<sys_id of INC0000001>",
  "u_action": "Activate/Setup/Install",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "description": "Setting up an HPC account failed in RCRM. The user hasn't been told.\n\nUser:     Jordan Doe (jdoe01)\nEmail:    jordan.doe@tufts.edu\nReason:   Could not create home directory /cluster/home/jdoe01: permission denied\nRequest:  INC0000001\n\nWhen setting it up succeeds, RCRM welcomes the user and resolves this ticket.\n",
  "correlation_id": "coldfront:hpc-account:jdoe01:failed"
}
```

</details>

### On a repeat failure

**Work note (internal, not emailed)**

```text
Setting up the HPC account failed again: Could not create home directory /cluster/home/jdoe01: permission denied
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "work_notes": "Setting up the HPC account failed again: Could not create home directory /cluster/home/jdoe01: permission denied"
}
```

</details>

### Resolved when a later attempt succeeds

| Field | Value |
|---|---|
| Assigned to | svc_rcrm (`TICKETING_ASSIGNED_TO`) |
| State | Resolved (6) |
| Close code | Solved Remotely (Permanently) |
| Close notes | Setting up the HPC account succeeded on a later attempt. |

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "assigned_to": "<sys_id of svc_rcrm>",
  "state": "6",
  "close_code": "Solved Remotely (Permanently)",
  "close_notes": "Setting up the HPC account succeeded on a later attempt."
}
```

</details>

### Reopened if it fails again after that

| Field | Value |
|---|---|
| State | Active (2) |

**Work note (internal, not emailed)**

```text
Setting up the HPC account failed again: Could not create home directory /cluster/home/jdoe01: permission denied
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "work_notes": "Setting up the HPC account failed again: Could not create home directory /cluster/home/jdoe01: permission denied",
  "state": "2"
}
```

</details>
