# Quota change request

When: someone submits a change request for an allocation (`allocation_change_created`).

The admins' ticket for the request; it waits New in the queue. When the change is made, ColdFront
resolves this same ticket with the [quota change made](11-quota-change-made-tier-1-hpc.md) message.
In this example the Approver asked, so the PI is watch-listed.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Opened

Opened with no state, so ServiceNow starts it New in the group's queue.

| Field | Value |
|---|---|
| Short description | Tier 1 HPC: Quota Change Request \| 20 TB \| smithlab |
| Type | Request |
| Caller (not emailed) | asmith02 |
| Contact person (emailed) | bjones03 |
| Watch list (emailed) | asmith02 |
| Channel (contact_type) | self-service |
| Business service | Research Data Storage |
| Action | Move/Add/Change |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| State | New (1) |

**Description (not emailed by itself, but ends every email the contact person and watch list get)**

```text
Allocation change requested in RCRM.

Project:      Smith Lab
Owner:        Alex Smith (asmith02)
Requested by: Bea Jones (bjones03)
Resource:     Tier 1 HPC
Path:         /cluster/tufts/smithlab

Requested changes:
- Storage Quota (TB): 10 -> 20

Reason for change:
New imaging instrument doubles our data rate this year.

View in RCRM: https://rcrm.it.tufts.edu/allocation/change-request/1/
```

Nothing customer-visible: no one is emailed.

<details>

<summary>Table API request</summary>

```http
POST /api/now/v1/table/incident?sysparm_fields=sys_id,number&sysparm_exclude_reference_link=true
```

```json
{
  "u_incident_type": "Request",
  "u_contact_person": "<sys_id of bjones03>",
  "caller_id": "<sys_id of asmith02>",
  "contact_type": "self-service",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of Research Data Storage>",
  "short_description": "Tier 1 HPC: Quota Change Request | 20 TB | smithlab",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "watch_list": "<sys_id of asmith02>",
  "u_action": "Move/Add/Change",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "description": "Allocation change requested in RCRM.\n\nProject:      Smith Lab\nOwner:        Alex Smith (asmith02)\nRequested by: Bea Jones (bjones03)\nResource:     Tier 1 HPC\nPath:         /cluster/tufts/smithlab\n\nRequested changes:\n- Storage Quota (TB): 10 -> 20\n\nReason for change:\nNew imaging instrument doubles our data rate this year.\n\nView in RCRM: https://rcrm.it.tufts.edu/allocation/change-request/1/\n",
  "correlation_id": "coldfront:allocation-change:1"
}
```

</details>
