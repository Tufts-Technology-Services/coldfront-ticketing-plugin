# Added to a project (the new member)

When: someone is added to a project (`project_activate_user`). Sent as well as the
[project users changed](15-project-users-changed.md) notice.

One per person, project and day, filed already resolved. The person added is the contact person,
so ServiceNow emails them; the PI is the caller, as on every project ticket; no one is watch-listed.
Whoever added them isn't on the ticket. When it's the Owner or an Approver, the message names them
(here "by Bea Jones") and the source is self-service. Staff aren't named, and the source is email; nor
is anyone named when it isn't known who made the change, such as a sync outside a web request.
Nothing is sent to people who are removed, to the PI, or to ticketing admins.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Filed resolved

| Field | Value |
|---|---|
| Short description | Added to Project \| Smith Lab \| slee05 |
| Type | Request |
| Caller (not emailed) | asmith02 |
| Contact person (emailed) | slee05 |
| Channel (contact_type) | self-service |
| Business service | Research Data Storage |
| Action | Move/Add/Change |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| Assigned to | no one |
| State | Resolved (6) |
| Close code | Solved Remotely (Permanently) |
| Close notes | User added to project. |

**Additional comments (customer-visible: ServiceNow emails the contact person and watch list)**

```text
Hello,

You have been added to the project "Smith Lab" by Bea Jones. Please reference the self-service guide below for storage access. NOTE: It may take 1-2 hrs for your Tufts credentials to propagate, before you can access the storage.

Tiered Storage Allocation Self-Service Access Guides
Tier 1 HPC (https://rtguides.it.tufts.edu/storage/systems/10-tier1-hpc.html#access-methods)
Tier 1 RStore (https://rtguides.it.tufts.edu/storage/systems/20-tier1-rstore.html#access-methods)
Tier 2 Research (https://rtguides.it.tufts.edu/storage/systems/30-tier2.html#access-method-globus)

Research Computing Resource Manager (RCRM): The RCRM is now available at https://rcrm.it.tufts.edu/, providing owners and approvers with self-service tools to manage user access, request research storage quota adjustment, and update billing information for tiered research storage charge-backs. Please see the Research Technology Guides RCRM for detailed instructions. https://rtguides.it.tufts.edu/storage/rcrm/index.html

Interested in a quick demo? Go to the link below to schedule an RCRM consultation to learn how to make the most of these self-service features.
https://outlook.office.com/book/RDMSSupport@tufts.edu

Tiered Research Storage Charge-Back: Storage owners and approvers should manage research storage resources, plan and budget accordingly for any potential storage charges. For complete details about the charge-back model, including frequently asked questions, please visit the resources below:

https://it.tufts.edu/research-data-storage#changes
https://it.tufts.edu/research-data-storage-faq

Please email TTS-Research@tufts.edu for additional support.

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
  "u_contact_person": "<sys_id of slee05>",
  "caller_id": "<sys_id of asmith02>",
  "contact_type": "self-service",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of Research Data Storage>",
  "short_description": "Added to Project | Smith Lab | slee05",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "u_action": "Move/Add/Change",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "state": "6",
  "close_code": "Solved Remotely (Permanently)",
  "close_notes": "User added to project.",
  "correlation_id": "coldfront:project-user-added:1:slee05:2026-12-08",
  "comments": "Hello,\n\nYou have been added to the project \"Smith Lab\" by Bea Jones. Please reference the self-service guide below for storage access. NOTE: It may take 1-2 hrs for your Tufts credentials to propagate, before you can access the storage.\n\nTiered Storage Allocation Self-Service Access Guides\nTier 1 HPC (https://rtguides.it.tufts.edu/storage/systems/10-tier1-hpc.html#access-methods)\nTier 1 RStore (https://rtguides.it.tufts.edu/storage/systems/20-tier1-rstore.html#access-methods)\nTier 2 Research (https://rtguides.it.tufts.edu/storage/systems/30-tier2.html#access-method-globus)\n\nResearch Computing Resource Manager (RCRM): The RCRM is now available at https://rcrm.it.tufts.edu/, providing owners and approvers with self-service tools to manage user access, request research storage quota adjustment, and update billing information for tiered research storage charge-backs. Please see the Research Technology Guides RCRM for detailed instructions. https://rtguides.it.tufts.edu/storage/rcrm/index.html\n\nInterested in a quick demo? Go to the link below to schedule an RCRM consultation to learn how to make the most of these self-service features.\nhttps://outlook.office.com/book/RDMSSupport@tufts.edu\n\nTiered Research Storage Charge-Back: Storage owners and approvers should manage research storage resources, plan and budget accordingly for any potential storage charges. For complete details about the charge-back model, including frequently asked questions, please visit the resources below:\n\nhttps://it.tufts.edu/research-data-storage#changes\nhttps://it.tufts.edu/research-data-storage-faq\n\nPlease email TTS-Research@tufts.edu for additional support.\n\nThank you,\n\nTufts Technology Services (TTS)\nResearch Technology (RT)\nit.tufts.edu/research-technology"
}
```

</details>
