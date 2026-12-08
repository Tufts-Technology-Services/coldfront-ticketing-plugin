# Allocation request

When: someone requests a new allocation in ColdFront (`allocation_new`), for any resource.

This is the admins' ticket for the request. It waits New in the queue; the description is for
admins. When the allocation is ready, ColdFront resolves this same ticket with the message for its
resource (see the "New allocation" pages). In this example the PI asked for Tier 1 HPC storage, so
the Approver is watch-listed.

If an admin with ticketing rights submits a request, nothing opens yet; the ticket is filed resolved
when the allocation is activated, assigned to whoever activated it.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Opened

Opened with no state, so ServiceNow starts it New in the group's queue.

| Field | Value |
|---|---|
| Short description | Tier 1 HPC: New Allocation Request \| 10 TB \| Smith Lab |
| Type | Request |
| Caller (not emailed) | asmith02 |
| Contact person (emailed) | asmith02 |
| Watch list (emailed) | bjones03 |
| Channel (contact_type) | self-service |
| Business service | Research Data Storage |
| Action | Activate/Setup/Install |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| State | New (1) |

**Description (not emailed by itself, but ends every email the contact person and watch list get)**

```text
New allocation requested in RCRM.

Project:            Smith Lab
Owner:              Alex Smith (asmith02)
Requested by:       Alex Smith (asmith02)
Resource:           Tier 1 HPC
Storage Quota (TB): 10

Reason for request:
Sequencing data for the 2026-27 NIH R01 project.

View in RCRM: https://rcrm.it.tufts.edu/allocation/1/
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
  "u_contact_person": "<sys_id of asmith02>",
  "caller_id": "<sys_id of asmith02>",
  "contact_type": "self-service",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of Research Data Storage>",
  "short_description": "Tier 1 HPC: New Allocation Request | 10 TB | Smith Lab",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "watch_list": "<sys_id of bjones03>",
  "u_action": "Activate/Setup/Install",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "description": "New allocation requested in RCRM.\n\nProject:            Smith Lab\nOwner:              Alex Smith (asmith02)\nRequested by:       Alex Smith (asmith02)\nResource:           Tier 1 HPC\nStorage Quota (TB): 10\n\nReason for request:\nSequencing data for the 2026-27 NIH R01 project.\n\nView in RCRM: https://rcrm.it.tufts.edu/allocation/1/",
  "correlation_id": "coldfront:allocation:1"
}
```

</details>
