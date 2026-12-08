# Storage job failed: new share (admins only)

When: the storage plugin fails to create a share after an allocation is activated
(`share_creation_failed`).

Only admins are on this ticket; the customer isn't emailed, and the request's ticket stays open. It
is a child of the [allocation request](04-allocation-request.md)'s ticket, with the admin who
activated the allocation as caller and contact person: unlike the customer tickets, the PI isn't the
caller, so the ticket stays out of their view. A repeat failure adds a work note, and a later success resolves
it (and the request's ticket, with the customer's message). A failure after that reopens it, with a
work note.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Opened

Opened with no state, so ServiceNow starts it New in the group's queue.

| Field | Value |
|---|---|
| Short description | Tier 1 HPC: Storage Job Failed \| Smith Lab |
| Type | Incident |
| Caller (not emailed) | privera04 |
| Contact person (emailed) | privera04 |
| Channel (contact_type) | monitoring |
| Business service | Research Data Storage |
| Action | Activate/Setup/Install |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| Parent incident | INC0000001 |
| State | New (1) |

**Description (not emailed by itself, but ends every email the contact person and watch list get)**

```text
A storage job failed after approval in RCRM. The customer hasn't been told.

Job:          Share creation
State:        failed: VAST API timed out creating /cluster/tufts/smithlab
Project:      Smith Lab
Owner:        Alex Smith (asmith02)
Resource:     Tier 1 HPC
Path:         /cluster/tufts/smithlab
Quota:        10 TB
Approved by:  privera04
Request:      INC0000001

When the job succeeds, RCRM resolves the request's ticket and this one.

In RCRM: https://rcrm.it.tufts.edu/allocation/1/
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
  "u_contact_person": "<sys_id of privera04>",
  "caller_id": "<sys_id of privera04>",
  "contact_type": "monitoring",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of Research Data Storage>",
  "short_description": "Tier 1 HPC: Storage Job Failed | Smith Lab",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "parent": "<sys_id of INC0000001>",
  "u_action": "Activate/Setup/Install",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "description": "A storage job failed after approval in RCRM. The customer hasn't been told.\n\nJob:          Share creation\nState:        failed: VAST API timed out creating /cluster/tufts/smithlab\nProject:      Smith Lab\nOwner:        Alex Smith (asmith02)\nResource:     Tier 1 HPC\nPath:         /cluster/tufts/smithlab\nQuota:        10 TB\nApproved by:  privera04\nRequest:      INC0000001\n\nWhen the job succeeds, RCRM resolves the request's ticket and this one.\n\nIn RCRM: https://rcrm.it.tufts.edu/allocation/1/\n",
  "correlation_id": "coldfront:allocation:1:storage-failed"
}
```

</details>

### On a repeat failure

**Work note (internal, not emailed)**

```text
Share creation failed again: failed: VAST API timed out creating /cluster/tufts/smithlab
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "work_notes": "Share creation failed again: failed: VAST API timed out creating /cluster/tufts/smithlab"
}
```

</details>

### Resolved when the job succeeds

| Field | Value |
|---|---|
| Assigned to | privera04 |
| State | Resolved (6) |
| Close code | Solved Remotely (Permanently) |
| Close notes | Share creation succeeded on a later attempt. |

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "assigned_to": "<sys_id of privera04>",
  "state": "6",
  "close_code": "Solved Remotely (Permanently)",
  "close_notes": "Share creation succeeded on a later attempt."
}
```

</details>

### Reopened if it fails again after that

| Field | Value |
|---|---|
| State | Active (2) |

**Work note (internal, not emailed)**

```text
Share creation failed again: failed: VAST API timed out creating /cluster/tufts/smithlab
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000002>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "work_notes": "Share creation failed again: failed: VAST API timed out creating /cluster/tufts/smithlab",
  "state": "2"
}
```

</details>
