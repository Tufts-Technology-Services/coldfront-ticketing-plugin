# Design

How coldfront-ticketing works, and why. The [README](../README.md) covers installing and using it;
this is the reasoning behind it, for anyone adopting or maintaining the plugin.

## The idea

ColdFront requests (a new allocation, an allocation change) become ServiceNow incidents, and those
incidents are resolved, with a message to the customer, once the work is actually done. The plugin
listens for ColdFront's Django signals, re-queries the models involved, and calls the ServiceNow
Table API from a background task (django-q2).

## Why signals, not ColdFront's emails

ColdFront already emails a ticket queue when a request is submitted. Those emails render from a very
narrow context: the helper that sends them passes a formatted PI name, the resource and a URL, and
drops everything else about the request. Making them richer would mean threading data through the
email plumbing at every call site.

Hooking the domain events instead decouples the ticket from whatever an email template needs. A
receiver gets a primary key, the task re-queries the model, and it has the whole ORM: the project,
the PI, the attributes requested, the justification. ColdFront's own ticket-queue emails are then
switched off (see [Companion ColdFront change](#companion-coldfront-change)), so each request
produces one ticket, not an email and an incident.

## Why the REST API, not email intake

A first design filed tickets by email, with a block of `key: value` fields for ServiceNow's inbound
email rules to parse. It was dropped because email can create a ticket but can't reliably update
it: ColdFront never learns the number of the incident its email created, and ServiceNow doesn't
thread inbound mail on arbitrary subject text. The Table API returns the new incident's `sys_id` and
number, and incidents can be found again by a field the plugin sets (`correlation_id`, below), so
the same incident is resolved later.

## Ticket slots

Each request or event has exactly one ticket: its **slot** (`ticketing/slots.py`). A slot is
identified by a deterministic `correlation_id`:

| Ticket | `correlation_id` |
|---|---|
| A new allocation | `coldfront:allocation:<pk>` |
| An allocation change request | `coldfront:allocation-change:<pk>` |
| A storage job failing for either | the request's, plus `:storage-failed` |
| A day's changes to a project's users | `coldfront:project-users:<project pk>:<YYYY-MM-DD>` |
| A user added to a project, that day | `coldfront:project-user-added:<project pk>:<username>:<YYYY-MM-DD>` |
| An HPC account | `coldfront:hpc-account:<username>` |

The plugin writes the `correlation_id` onto the incident it files, so every task can find "the
incident for this request" in ServiceNow by that one field. It's what lets the resolve task find
the incident the create task opened, and what makes every task safe to re-run: before filing, a task
checks for an incident with its `correlation_id` (locally first, then in ServiceNow) and uses that
instead. That matters because django-q2 re-queues a task whose run outlasts `retry`, so a slow API
call can be run twice.

Whichever incident fills a slot (one the plugin filed, or a customer's an admin linked; see
[Linking](#linking-tickets-filed-in-servicenow)) is recorded locally as a `FiledTicket`. That record
drives the ticket links in ColdFront and lets file-only tasks skip a ServiceNow lookup. Resolving
always asks ServiceNow, which has the incident's current state.

`AllocationTicketSlot` adds the allocation or change request a slot is for, which the six allocation
tasks and linking all use, so each kind of request is described in one place.

## Triggers

| When | What happens |
|---|---|
| An allocation or change request is submitted | An incident opens, unassigned, with an admin-facing summary. Not if a ticketing admin submitted it (below). |
| The storage plugin reports that it provisioned the request | The incident is resolved with a customer message. |
| A request the storage plugin doesn't provision is approved | The incident is resolved with a generic customer message. |
| The storage plugin reports a failure | An admin-only child ticket is filed. A later success resolves it too. |
| A project's users change | One already-resolved notice per project per day, for the PI and Approvers. |
| A user is added to a project | An already-resolved notice to that user, telling them how to reach the project's storage. |
| An HPC signup has to wait because the user had no UID | A ticket opens, telling the user their request was received. |
| An HPC account is provisioned | The user is welcomed, and the request's ticket resolved (or one filed already resolved). |
| Setting up an HPC account fails | An admin-only child ticket is filed. A later success resolves it too. |

### Requests open on submission

`allocation_new` and `allocation_change_created` queue the create task. The requestor is
`requestor_pk` if ColdFront sends it, else the logged-in user: these signals are sent from inside
the view, and simple-history's `HistoryRequestMiddleware` keeps the request where a receiver can
read it.

A sender view also matches its subclasses. Plugins replace core views (the storage plugin swaps in
its own `AllocationCreateView`), and matching one class exactly would depend on `INSTALLED_APPS`
order.

**Requests submitted by a ticketing admin open no ticket.** An admin usually submits a request on a
customer's behalf, for something the customer already asked for in ServiceNow. The request's
`correlation_id` only exists once it's submitted, so a ticket opened then would email the PI and
Managers about a second ticket before the customer's could be linked. The resolve still goes out: it
resolves the linked ticket, or files one already resolved, assigned to the admin who approved the
request.

### Storage requests resolve when the storage job succeeds

The storage plugin creates shares and sets quotas in background tasks after approval. Resolving on
approval could tell the customer "done" before, or despite, a failure, so the plugin resolves on the
outcome the storage plugin sends when a job finishes: `share_creation_successful`,
`quota_update_successful`, `share_creation_failed` or `quota_update_failed`, defined in coldfront-utils
(`coldfront_utils.signals`) so that this plugin doesn't depend on the storage plugin. Each job sends
one outcome; a retry it schedules for itself sends nothing until it finishes. The plugin used to watch
the allocation attributes the storage plugin records its state in, which also let a hand edit of one
resolve a ticket; now only a storage job can.

A quota reaches the storage system only through an approved change request: the storage plugin's
attribute edit page shows the quota read-only, with a link to make a change request. So every quota
change has an incident to resolve, and a quota set with no approved change request asking for it
(changed in the Django admin, say) is logged and resolves nothing.

### What the storage plugin doesn't provision

Allocations on other resource types, and Storage change requests that don't change the quota (an
end-date extension, say), get no outcome signal: the storage plugin does nothing for them.
They're resolved when approved (`allocation_activate`, `allocation_change_approved`) instead.

`storage_will_provision` (`ticketing/allocation_updates.py`) decides which way a request goes, and
which message it gets. It copies the storage plugin's own conditions, and has to stay in step with
them: if it says "won't provision" when the plugin does act, the customer hears "done" before the
storage exists. Ideally the storage plugin would expose that rule itself.

### When a storage job fails

A failure (`share_creation_failed` or `quota_update_failed`) files a child of the request's incident
(ServiceNow's `parent` field), with only the approving admin on it, as caller and contact person,
so no customer is emailed or sees it. (It's the one allocation ticket whose caller isn't the PI.) Its
text is internal: what failed, the reason the storage plugin gave, and the project and resource,
not how to fix it (a quota update on an allocation with no share fails with the storage
system's own error, filed against the change request). There's one per request: a repeat
failure adds a work note (reopening the ticket if it was resolved), and the success that resolves
the request resolves the failure ticket too.

### Project user notices

Adding or removing a project's users files one generic, already-resolved notice ("the users on your
project have changed") per project per day, adds and removes together. ColdFront's
`project_activate_user` and `project_remove_user` signals, from any sender, queue
`create_project_users_ticket` (`ticketing/tasks/project_users.py`). Later changes that day file
nothing. Within one request only the first signal queues a task, since tasks queued together could
each look for the day's ticket before any had filed it. Changes to ticketing admins, and to the
project's PI, file nothing.

Each user added also gets a notice of their own, from `create_project_user_added_ticket`, queued
for every `project_activate_user` with the same skips. A comment emails the contact person and the
watch list alike, so a message for the new member can't share a ticket with the PI and Approvers'
notice. It's a separate incident, filed already resolved, with the added user as contact person
(ServiceNow emails the contact person, not the caller), the PI as caller as on every project ticket,
and nobody watch-listed. Whoever added them
decides `contact_type` but isn't on the ticket. Its message
(`project_user_added_notification.txt`) says they've been added, and by whom when that's the project's
owner or an Approver, people the new member knows (staff, and an unknown requestor, aren't named). It points to the storage access guides
and RCRM, and warns that access can take an hour or two to appear. One per user, project and day, so
a re-run or a same-day re-add sends nothing more; each user's ticket is its own, so the tasks don't
race as the project notice's would. It has no `parent`: it stands on its own, as the HPC account
ticket does. Removed users get no notice of their own.

Someone without an HPC account, on a project whose storage needs one, is also told how to request
one, with a link to the site. The task first asks
`coldfront_utils.util.hpc_access.project_requires_hpc_account`: whether the project has an Active, New
or Renewal Requested allocation on a resource whose Yes/No `requires_hpc_account` resource attribute is
Yes. Migration 0007 creates that type, admins set it on the resources (at Tufts, the Tier 1 HPC family,
not RStore or Tier 2/3), and check `ticketing.W001` warns if the type is missing. Only then does it ask
`has_hpc_access` (an LDAP search, set by `HPC_ACCESS_LDAP_FILTER`), so a project without such storage
costs no search, and check a signup page is installed by its URL name, `account-signup`, so this
plugin doesn't import the signup plugin. The paragraph is left out when the project's storage doesn't
need an account, for someone with an account, when it couldn't be checked (not knowing isn't the same
as having no account), and when no signup page is installed. So this plugin needs coldfront-utils' `ad`
extra, ColdFront's `LDAP_USER_SEARCH_*` settings and `HPC_ACCESS_LDAP_FILTER`; without the filter, or
without a resource set to Yes, nobody is told to request an account.

The project is looked at when the member is added. A member added before the project has HPC storage
isn't told later, when its allocation is requested or becomes Active.

### HPC account tickets

`hpc_account_requested` (`coldfront_utils.signals`) says an HPC account has been requested and can't
be set up straight away, with the username. It's generic, so other workflows can send it too. Today's sender is the account signup plugin's
`create_home`, and only when the user has no UID: the campus UID service had none for them and has
just created one. It isn't sent when a UID exists but hasn't reached the cluster yet, so it goes out
once per account. It queues `create_hpc_account_ticket`, which opens a ticket with a one-line
description saying whose account it is, then posts a generic message to the user as a
customer-visible comment that ServiceNow emails them: their request has been received, there will
be a wait, and they'll hear again once the account has been provisioned. The ticket waits unassigned
in the group queue.

Most users now get their UID when their ColdFront account is first created, before they sign up for
HPC, so these tickets are uncommon.

`hpc_account_provisioned` follows once the account is ready, with the username and the account's home
and scratch paths. It queues `resolve_hpc_account_ticket`, which posts the welcome as a customer-visible
comment and resolves the ticket, or, with no ticket waiting (the usual case), files one already
resolved. So every new account gets the welcome from ServiceNow. The account signup plugin also emails
its own welcome on that signal, through ColdFront's mail, but only where `EMAIL_ENABLED` is on; with it
off, the ticket's comment is the only welcome.

`hpc_account_provisioning_failed` works like a storage job's failure. The account signup plugin sends
it when setting an account up fails, with the reason and the exception (none when the user couldn't
be added to the access group), and still raises. It files an admin-only ticket, a child of the
account's own ticket if it had to wait for a UID, with the service account as caller, so the user
isn't emailed; its text says what failed and why, not how to fix it. There's one per account
(`coldfront:hpc-account:<username>:failed`): a repeat failure adds a work note, reopening the ticket if
it was resolved, and the success that welcomes the user resolves it too.

### The admin switch

Ticketing admins can switch ticketing off for their own actions, from the menu bar or the user
menu: a site picks either the one menu-bar control or a user-menu item paired with a menu-bar
sign that shows only while ticketing is off. It's kept in their session. Off means no ServiceNow calls for anything they do, resolves included.

Where the storage plugin resolves the request later, in its own task, the admin's request (and so
their switch) is no longer visible. So an approval made with the switch off leaves a private
`ticketing_suppressed` attribute on the allocation, holding the request's `correlation_id`. The
success that follows finds it, deletes it and resolves nothing. A failure in between leaves it in
place and files nothing.

### Out of scope

- **Denials** send no signal. Their incidents stay open for an admin, who usually needs to discuss
  the specifics with the requester anyway.
- **Allocation renewals and account upgrade requests** have no receivers.

## Who is on a ticket

- **Who is emailed:** ServiceNow emails a customer-visible comment to the contact person and the
  watch list, **not the caller** (Tufts' "End User" incident notifications). So anyone who must
  hear is one of those. A comment sent with the new incident isn't emailed, only one posted on it
  afterwards, so a ticket that tells the customer something when it opens posts the comment as a
  second request. Every customer email ends with the ticket's description.
- **Contact person** (`u_contact_person`): the requestor, whoever submitted the request. On a
  notice for one person (an added project member), that person.
- **Caller** (`caller_id`): the project's PI, on every ticket about an allocation or a project.
  Tufts calls this field the Affected Client. The exceptions are admin-only failure tickets, whose
  caller is the approving admin, and HPC account tickets, which have no project and have the user.
- **Location** ("Building/Location"): the caller's, copied from their ServiceNow user record when the
  ticket is filed (both are `cmn_location` references). Left off when the caller has none, when the
  lookup fails, and when the caller is the service account.
- **Without a known requestor** (outside a web request) the PI stands in as contact person too.
- **Watch list:** the project's PI and its Managers, less the contact person.
  Managers count only while Active with notifications enabled, the same filter ColdFront's own
  project emails use; the PI is always included. A watcher ServiceNow doesn't know is left off
  rather than failing the ticket.
- **`contact_type`:** `self-service` when the requestor is the project's PI or one of its Managers,
  `email` when someone else (in practice an admin) files on their behalf. Membership is tested
  directly, because ColdFront's `project.has_perm()` is true for every superuser. It's always sent:
  left unset, ServiceNow records `phone`.
- **Type** (`u_incident_type`): `Incident` on the failure tickets, `Request` on everything else.
- **Priority:** P4 on every ticket, sent as `priority` `4` with `impact` `3` and `urgency` `2`, since
  ServiceNow works priority out from impact and urgency.
- **Assignee:** request tickets open unassigned, waiting in the assignment group's queue. A ticket
  someone has picked up keeps its assignee when ColdFront resolves it, except an admin's own request,
  which goes to the approving admin. Otherwise the assignee is the admin responsible: whoever
  activated or approved an allocation or change request (also for a storage failure ticket resolved
  by a later success). A project
  user notice goes to whoever made the change if they're a ticketing admin, and is otherwise left
  unassigned. Everything else, and these when the admin can't be found or ServiceNow doesn't know
  them, goes to the service account, `TICKETING_ASSIGNED_TO`: HPC account tickets, mainly.

## Ticketing admins

Superusers, and users granted the `ticketing.manage_ticketing` permission (directly or through a
group). One test, `is_ticketing_admin`, decides who gets the controls (the switch, the ticket card,
the link form), whose requests open no ticket, and who is left out of project notices. Django's
`is_staff` alone doesn't count, matching ColdFront, whose admin views check `is_superuser`.

## What tickets say

- **Request descriptions** (`allocation_request.txt`, `allocation_change_request.txt`)
  summarise the request: project, owner (the PI), requester, resource, attributes and the
  justification, with a link back to ColdFront. Admins work from them, and customers see them too:
  every email ServiceNow sends the contact person and watch list ends with the description.
- **Customer messages end at "Thank you,"** with no signature of ours. ServiceNow appends its own
  to every customer email: a signature (on resolved tickets, the assignee's name first), the
  group's contact details and a footer. A signature in the template would come out twice.
- **One paragraph per line** in the templates. Emails keep every line break as written, so a
  paragraph wrapped by hand breaks mid-sentence; blank lines must be empty, not hold a space.
- **Roles are named as Tufts names them:** ticket text says "Owner" for ColdFront's PI and
  "Approver" for its Manager role, never "PI" or "Manager".
- **The site's name** in ticket text ("View in RCRM: ...") is `TICKETING_SITE_NAME`, default
  "ColdFront", given to every template as `site_name`. Site-specific prose that names the site on
  purpose, like Tufts' RCRM paragraph (`partials/rcrm.txt`), is changed by overriding the template.
- **Customer messages** are chosen by resource: the first of `<folder>/<resource name>.txt`,
  `<folder>/<alias>.txt`, `<folder>/<resource type>.txt` and `<folder>/generic.txt` that exists
  (names slugified). The alias is another resource's name, from `TICKETING_RESOURCE_TEMPLATE_ALIASES`,
  so variants of a resource (a staff or course copy of a storage tier) share its messages rather
  than each needing a copy. Everything else gets the generic ones, so a resource that needs its own
  wording only needs a template named after it or its type.
- **Storage messages:** a new allocation on each storage tier has its own message
  (`allocation_new/tier-1-hpc.txt`, `tier-1-rstore.txt`, `tier-2-research.txt`), with the tier's
  access guide, and HPC course storage has `allocation_new/course-tier-1-hpc.txt`, which explains
  the class folders and names the class and admin groups (the allocation's or else the project's
  `Group`, and that plus `admin`, as the storage plugin creates them). Other storage resources get
  `allocation_new/storage.txt`. Every quota change gets
  `allocation_update/storage.txt`, naming the resource and the old and new quota. They share the
  RCRM and charge-back paragraphs (`partials/rcrm.txt`, `partials/charge_back.txt`; the charge-back
  only for a resource that `requires_payment`) and list the
  allocation's path (`Storage Path`) and quota where it has them. On RStore, `Storage Path` holds
  the SMB URL (`smb://...`) and `Storage Path (Windows)` the Windows form; the RStore message lists
  them as the Mac OS and Windows OS paths, leaving out whichever the allocation doesn't have.
- **Customer messages link the allocation's page** ("View this allocation in <site name>: ..."), new
  allocations and completed changes alike, generic messages included (`partials/allocation_link.txt`).
  Links are built from ColdFront's `CENTER_BASE_URL`, so it has to be ColdFront's own address.
- **Only attributes the customer can see** (whose type isn't marked private) are listed, in
  customer messages and request descriptions alike: the PI and Managers are on those tickets.
- **Attribute names are made readable:** `slurm_account_name` becomes "Slurm account name". Known
  terms keep their own spelling (GPU, FreeIPA), and `TICKETING_KNOWN_TERMS` adds a site's own.

## Linking tickets filed in ServiceNow

Some requests reach ServiceNow first, by email or the portal, and an admin then makes the change in
ColdFront. From the ticket card on an allocation or project page, the admin links that incident to
the request it's for. Linking writes the request's `correlation_id` onto the incident and records
it, so the tasks treat it as their own: the create task finds it and files nothing, and the resolve
task resolves it with the customer message.

If the plugin had already opened its own incident for the request, that one is marked as a
duplicate of the linked one: the plugin sets `u_duplicate_of`, and `parent` to the linked incident,
and nothing else (no state, assignee or notes), and ServiceNow's own duplicate process takes it from
there. Linking is refused for an incident linked to something else, or one already resolved. A
link can be undone until the ticket is resolved: unlinking clears the `correlation_id` (with an
internal work note) and forgets the record, so the request can be linked again, or the plugin files
its own when it resolves.

## ServiceNow notes

- **The plugin never closes an incident.** It resolves them (state `6`) and leaves closing to staff
  in ServiceNow. The client refuses any incident write that sets state Closed (`7`), before anything
  is sent.
- **Reference fields** (caller, contact, assignee, watch list, assignment group, business service,
  parent) take `sys_id`s. The payload (`ServiceNowIncident`) holds ColdFront's terms (usernames,
  group names, incident numbers) and resolves them when it's sent.
- **Invalid choice values are dropped without an error**: the API returns 200 and leaves the field
  empty. Check every choice value against `/api/now/ui/meta/incident` on your instance; the plugin's
  are in `ticketing/tickets.py`, with the payload's defaults (category, assignment group, business
  service), which are site-specific.
- **Unknown fields are dropped silently too**, so check field names against that endpoint as well.
- **Omit, don't null:** sending `null` on an update blanks the field, so payloads leave out unset
  fields.
- **Empty queries return 404** ("No Record found"), not an empty result.

### ServiceNow requests instead of incidents

Everything is filed as an incident today. A slot already records which table holds its ticket
(`table`, always `incident`), and nothing on the slot is incident-specific, so moving a kind of
ticket to Service Catalog requests would be a change to its slot. The rest would need a small
strategy per record type behind `open_ticket` and `resolve_or_file`, chosen by the slot's table:

- **creating:** request items are ordered through the Service Catalog API (which returns a request
  whose item is then looked up), not the Table API;
- **finding and updating:** by `correlation_id` in that table;
- **resolving:** request items close with "Closed Complete" and no close code, rather than
  "Resolved" with one;
- **building:** a request item has `requested_for` rather than a caller, and none of the incident's
  custom classification fields, so it needs its own payload class.

A catalog item and flow would also be needed on the ServiceNow side.

## Companion ColdFront change

The plugin works with stock ColdFront signals. A small change to ColdFront itself completes it:

- **`EMAIL_TICKET_SYSTEM_NOTIFICATIONS_ENABLED`** (default `True`), gating the helper that emails
  the ticket queue, so core's ticket-queue emails can be switched off once the plugin takes over.
  Without it, every request produces an emailed ticket as well as an incident.
- **`requestor_pk`** on the two request signals (optional). The receivers already read the
  submitter from the current request; this would make it explicit, and independent of the request
  middleware.
- **`approver_pk`** on the two approval signals (optional), for recording who approved.

## Operations

- **Raise django-q2's `retry` above `timeout`.** ColdFront sets both to 120 seconds, and a task is
  re-queued once `retry` elapses, so a slow ServiceNow call can be run again while still in flight.
  The `correlation_id` check makes that safe, but it's wasted work.
- **Queueing never breaks the user's request.** `enqueue_ticket` queues after the transaction
  commits, and logs rather than raises if the broker (Redis) is down, so a submission doesn't fail
  because ticketing couldn't be queued.
- **If `qcluster` isn't running, tasks queue silently** and no ticket is filed. Once core's emails
  are gated off there's no backstop, so either keep the gate on until `qcluster` is running
  reliably, or run django-q2 synchronously for a while.
- **A task that raises** (ServiceNow down, say) is recorded as a django-q2 failure, not retried.
- **Rolling out:** leave core's ticket emails on at first, check incidents are created and resolved
  correctly while accepting an extra emailed ticket per request, then switch the emails off.
