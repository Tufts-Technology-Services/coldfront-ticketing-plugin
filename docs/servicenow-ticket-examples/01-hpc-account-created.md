# HPC account created

When: an HPC account is set up for someone who signed up (`hpc_account_provisioned`).

Usually the account is set up straight away, so there's no earlier ticket: this one is filed
already resolved, and ServiceNow emails the user the welcome.

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Filed resolved

| Field | Value |
|---|---|
| Short description | HPC Account Creation \| /cluster/home/jdoe01 |
| Type | Request |
| Caller (not emailed) | jdoe01 |
| Contact person (emailed) | jdoe01 |
| Channel (contact_type) | self-service |
| Business service | High Performance Computing (HPC) |
| Action | Activate/Setup/Install |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| Assigned to | svc_rcrm (`TICKETING_ASSIGNED_TO`) |
| State | Resolved (6) |
| Close code | Solved Remotely (Permanently) |
| Close notes | Cluster account created! |

**Additional comments (customer-visible: ServiceNow emails the contact person and watch list)**

```text
Hello,

WELCOME
to the Tufts HPC cluster provided by Tufts Technology Services.
Please go to the link below to review IMPORTANT information on:
Cluster Access, User Guides, Storage, and User Support.
https://go.tufts.edu/cluster
 
Tufts Network -- 2FA
2FA via DUO is required before you can utilize the Tufts HPC Cluster when work on Tufts network.
Details about 2FA on Tufts HPC cluster can be found at:
https://tufts.app.box.com/file/835895377130?v=2FAonTuftsHPC
If assistance is needed with Tufts 2FA, please contact TTS Service Desk at 617-627-3376.
 
Outside Tufts Network -- VPN
Tufts VPN (https://access.tufts.edu/vpn) is required before you can utilize the Tufts HPC Cluster and OnDemand web interface when work outside Tufts network.
If assistance is needed with Tufts VPN, please contact TTS Service Desk at 617-627-3376.
 
New User Guides
New users of the Tufts HPC cluster should utilize the support documents within the links below.
The contents are comprised of the following information: login, file transfer, job submission, using applications/software, updated workshop information, etc.
HPC User Guide (https://go.tufts.edu/cluster)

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
  "u_contact_person": "<sys_id of jdoe01>",
  "caller_id": "<sys_id of jdoe01>",
  "contact_type": "self-service",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of High Performance Computing (HPC)>",
  "short_description": "HPC Account Creation | /cluster/home/jdoe01",
  "assigned_to": "<sys_id of svc_rcrm>",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "u_action": "Activate/Setup/Install",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "state": "6",
  "close_code": "Solved Remotely (Permanently)",
  "close_notes": "Cluster account created!",
  "correlation_id": "coldfront:hpc-account:jdoe01",
  "comments": "Hello,\n\nWELCOME\nto the Tufts HPC cluster provided by Tufts Technology Services.\nPlease go to the link below to review IMPORTANT information on:\nCluster Access, User Guides, Storage, and User Support.\nhttps://go.tufts.edu/cluster\n \nTufts Network -- 2FA\n2FA via DUO is required before you can utilize the Tufts HPC Cluster when work on Tufts network.\nDetails about 2FA on Tufts HPC cluster can be found at:\nhttps://tufts.app.box.com/file/835895377130?v=2FAonTuftsHPC\nIf assistance is needed with Tufts 2FA, please contact TTS Service Desk at 617-627-3376.\n \nOutside Tufts Network -- VPN\nTufts VPN (https://access.tufts.edu/vpn) is required before you can utilize the Tufts HPC Cluster and OnDemand web interface when work outside Tufts network.\nIf assistance is needed with Tufts VPN, please contact TTS Service Desk at 617-627-3376.\n \nNew User Guides\nNew users of the Tufts HPC cluster should utilize the support documents within the links below.\nThe contents are comprised of the following information: login, file transfer, job submission, using applications/software, updated workshop information, etc.\nHPC User Guide (https://go.tufts.edu/cluster)\n\nThank you,\n\nTufts Technology Services (TTS)\nResearch Technology (RT)\nit.tufts.edu/research-technology"
}
```

</details>
