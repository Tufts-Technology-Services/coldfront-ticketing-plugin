# Project users changed (PI and Approvers)

When: someone is added to or removed from a project (`project_activate_user`,
`project_remove_user`).

At most one a day per project, filed already resolved: later changes that day send nothing more. It
doesn't say who changed; it links to the project's page. Whoever made the change is the contact
person, and the PI and other Approvers are watch-listed. Here an Approver made the change.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Filed resolved

| Field | Value |
|---|---|
| Short description | Project Users Changed \| Smith Lab |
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
| Assigned to | no one |
| State | Resolved (6) |
| Close code | Solved Remotely (Permanently) |
| Close notes | Project users updated. |

**Additional comments (customer-visible: ServiceNow emails the contact person and watch list)**

```text
Hello,

The users on your project "Smith Lab" in RCRM have changed. Access to the project's
resources is being updated to match.

To see who is on the project, visit: https://rcrm.it.tufts.edu/project/1/

Thank you,

Tufts Technology Services (TTS)
Research Technology (RT)
it.tufts.edu/research-technology
```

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
  "short_description": "Project Users Changed | Smith Lab",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "watch_list": "<sys_id of asmith02>",
  "u_action": "Move/Add/Change",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "state": "6",
  "close_code": "Solved Remotely (Permanently)",
  "close_notes": "Project users updated.",
  "correlation_id": "coldfront:project-users:1:2026-12-08",
  "comments": "Hello,\n\nThe users on your project \"Smith Lab\" in RCRM have changed. Access to the project's\nresources is being updated to match.\n\nTo see who is on the project, visit: https://rcrm.it.tufts.edu/project/1/\n\nThank you,\n\nTufts Technology Services (TTS)\nResearch Technology (RT)\nit.tufts.edu/research-technology"
}
```

</details>
