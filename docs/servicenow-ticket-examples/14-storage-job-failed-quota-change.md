# Storage job failed: quota change (admins only)

When: the storage plugin fails to apply an approved quota change (`quota_update_failed`).

As for a [failed new share](13-storage-job-failed-new-share.md), but a child of the
[quota change request](10-quota-change-request.md)'s ticket, with the admin who approved the change
as caller and contact person.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Opened

Opened with no state, so ServiceNow starts it New in the group's queue.

| Field | Value |
|---|---|
| Short description | Tier 1 RStore: Storage Job Failed \| Smith Lab |
| Type | Incident |
| Caller (not emailed) | privera04 |
| Contact person (emailed) | privera04 |
| Channel (contact_type) | monitoring |
| Business service | Research Data Storage |
| Action | Move/Add/Change |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| Parent incident | INC0000001 |
| State | New (1) |

**Description (not emailed by itself, but ends every email the contact person and watch list get)**

```text
A storage job failed after approval in RCRM. The customer hasn't been told.

Job:          Quota change
State:        failed: quota below current usage
Project:      Smith Lab
Owner:        Alex Smith (asmith02)
Resource:     Tier 1 RStore
Path:         smb://rstore.it.tufts.edu/smithlab$
Quota:        8 TB
Approved by:  privera04
Request:      INC0000001

When the job succeeds, RCRM resolves the request's ticket and this one.

In RCRM: https://rcrm.it.tufts.edu/allocation/change-request/1/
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
  "short_description": "Tier 1 RStore: Storage Job Failed | Smith Lab",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "parent": "<sys_id of INC0000001>",
  "u_action": "Move/Add/Change",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "description": "A storage job failed after approval in RCRM. The customer hasn't been told.\n\nJob:          Quota change\nState:        failed: quota below current usage\nProject:      Smith Lab\nOwner:        Alex Smith (asmith02)\nResource:     Tier 1 RStore\nPath:         smb://rstore.it.tufts.edu/smithlab$\nQuota:        8 TB\nApproved by:  privera04\nRequest:      INC0000001\n\nWhen the job succeeds, RCRM resolves the request's ticket and this one.\n\nIn RCRM: https://rcrm.it.tufts.edu/allocation/change-request/1/\n",
  "correlation_id": "coldfront:allocation-change:1:storage-failed"
}
```

</details>
