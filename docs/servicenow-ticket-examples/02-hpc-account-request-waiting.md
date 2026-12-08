# HPC account request that has to wait

When: someone signs up for an HPC account that can't be set up straight away, because it is
waiting for a UID (`hpc_account_requested`).

A ticket opens in the queue and the user is told there will be a wait. When the account is set up,
ColdFront resolves that ticket with the same welcome as
[HPC account created](01-hpc-account-created.md).

<!-- Generated below this line by ticketing/tests/test_ticket_examples.py. To refresh: UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py -->

### Opened

Opened with no state, so ServiceNow starts it New in the group's queue.

| Field | Value |
|---|---|
| Short description | HPC Account Request |
| Type | Request |
| Caller (not emailed) | jdoe01 |
| Contact person (emailed) | jdoe01 |
| Channel (contact_type) | self-service |
| Business service | High Performance Computing (HPC) |
| Action | Activate/Setup/Install |
| Category | Research |
| Subcategory | Research Systems |
| Assignment group | TTS Research Technology |
| State | New (1) |

**Description (not emailed by itself, but ends every email the contact person and watch list get)**

```text
HPC account requested in RCRM for Jordan Doe (jdoe01).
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
  "u_contact_person": "<sys_id of jdoe01>",
  "caller_id": "<sys_id of jdoe01>",
  "contact_type": "self-service",
  "category": "Research",
  "subcategory": "Research Systems",
  "u_business_service": "<sys_id of High Performance Computing (HPC)>",
  "short_description": "HPC Account Request",
  "assignment_group": "<sys_id of TTS Research Technology>",
  "u_action": "Activate/Setup/Install",
  "priority": "4",
  "impact": "3",
  "urgency": "2",
  "description": "HPC account requested in RCRM for Jordan Doe (jdoe01).",
  "correlation_id": "coldfront:hpc-account:jdoe01"
}
```

</details>

### Request message posted

**Additional comments (customer-visible: ServiceNow emails the contact person and watch list)**

```text
Hello,

We have received your request for an HPC account. Setting up a new account takes some time, so
there will be a wait before you can use it. You will receive a follow-up message once your account
has been provisioned.

Thank you,

Tufts Technology Services (TTS)
Research Technology (RT)
it.tufts.edu/research-technology
```

<details>

<summary>Table API request</summary>

```http
PATCH /api/now/v1/table/incident/<sys_id of INC0000001>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "comments": "Hello,\n\nWe have received your request for an HPC account. Setting up a new account takes some time, so\nthere will be a wait before you can use it. You will receive a follow-up message once your account\nhas been provisioned.\n\nThank you,\n\nTufts Technology Services (TTS)\nResearch Technology (RT)\nit.tufts.edu/research-technology"
}
```

</details>

### Resolved when the account is set up

| Field | Value |
|---|---|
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
PATCH /api/now/v1/table/incident/<sys_id of INC0000001>?sysparm_fields=sys_id&sysparm_exclude_reference_link=true
```

```json
{
  "assigned_to": "<sys_id of svc_rcrm>",
  "state": "6",
  "close_code": "Solved Remotely (Permanently)",
  "close_notes": "Cluster account created!",
  "comments": "Hello,\n\nWELCOME\nto the Tufts HPC cluster provided by Tufts Technology Services.\nPlease go to the link below to review IMPORTANT information on:\nCluster Access, User Guides, Storage, and User Support.\nhttps://go.tufts.edu/cluster\n \nTufts Network -- 2FA\n2FA via DUO is required before you can utilize the Tufts HPC Cluster when work on Tufts network.\nDetails about 2FA on Tufts HPC cluster can be found at:\nhttps://tufts.app.box.com/file/835895377130?v=2FAonTuftsHPC\nIf assistance is needed with Tufts 2FA, please contact TTS Service Desk at 617-627-3376.\n \nOutside Tufts Network -- VPN\nTufts VPN (https://access.tufts.edu/vpn) is required before you can utilize the Tufts HPC Cluster and OnDemand web interface when work outside Tufts network.\nIf assistance is needed with Tufts VPN, please contact TTS Service Desk at 617-627-3376.\n \nNew User Guides\nNew users of the Tufts HPC cluster should utilize the support documents within the links below.\nThe contents are comprised of the following information: login, file transfer, job submission, using applications/software, updated workshop information, etc.\nHPC User Guide (https://go.tufts.edu/cluster)\n\nThank you,\n\nTufts Technology Services (TTS)\nResearch Technology (RT)\nit.tufts.edu/research-technology"
}
```

</details>
