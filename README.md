# coldfront-ticketing

A ColdFront plugin that opens and resolves ServiceNow incidents for allocation requests and
allocation change requests, and files notices when a project's users change.

It listens for Django signals, re-queries the affected models, and calls the ServiceNow Table API:
an incident is created when a request is submitted and resolved once the storage plugin reports the
approved work done.

## Status

**Not yet deployed.** The ServiceNow client (`client.py`), the incident payload (`tickets.py`), the
tasks (`tasks/`) and the signal receivers (`signals.py`) are written and tested, and the
allocation lifecycles have been trial-run on a development instance. Requests open a ticket when
submitted (unless a ticketing admin submitted them); the storage plugin's success resolves it. See
`docs/design.md` for how it works and why.

`ticketing/tickets.py` holds the `ServiceNowIncident` dataclass and `to_payload`, which turns it
into the Table API body, resolving UTLNs and group names to sys_ids.

`tickets.py` has no Django or ColdFront imports, so its tests run standalone:

```sh
python3 -c "
from ticketing.tests import test_tickets as t
[getattr(t, n)() for n in dir(t) if n.startswith('test_')]
print('ok')
"
```

The full suite runs with `uv run pytest` (`ticketing/tests/settings.py` layers on ColdFront's own
settings). Tests check which template a ticket's text comes from and the data it's given, not its
wording, so editing a template's wording needs no test change. The wording itself is shown in
`docs/servicenow-ticket-examples/`, which the suite regenerates and compares: after changing a
template, refresh the pages with
`UPDATE_TICKET_EXAMPLES=1 uv run pytest ticketing/tests/test_ticket_examples.py` and commit them
with the change.

## Events covered

| Event | Signal | Sender | Action |
|---|---|---|---|
| New allocation request | `allocation_new` | `AllocationCreateView` | Create incident, unless a ticketing admin submitted it |
| Share created | `share_creation_successful` | the storage task | Resolve the allocation's incident (assigned to the admin who approved it) |
| New allocation change request | `allocation_change_created` | `AllocationChangeView` | Create incident, unless a ticketing admin submitted it |
| Quota changed | `quota_update_successful` | the storage task | Resolve the change request's incident (assigned to the admin who approved it) |
| Storage job failed | `share_creation_failed`, `quota_update_failed` | the storage task | File an admin-only child of the request's incident; a later success resolves it |
| Allocation activated, or change approved | `allocation_activate`, `allocation_change_approved` | `AllocationDetailView`, `AllocationChangeDetailView` | If storage won't provision it (non-Storage resources; Storage changes with no quota change), resolve the request's incident with a generic message. Otherwise nothing, unless the approving admin's switch is off (see below) |
| Project users added or removed | `project_activate_user`, `project_remove_user` | any | File a resolved notice for the PI and Approvers, once per project per day |
| A user added to a project | `project_activate_user` | any | File a resolved notice to that user, with how to reach the project's storage, once per user, project and day |
| HPC account requested and not ready yet (today: the user had no UID) | `hpc_account_requested` | the account signup plugin's `create_home` | Open an incident telling the user their request was received and they'll hear when it's ready |
| HPC account provisioned | `hpc_account_provisioned` | the account signup plugin's `create_home` | Welcome the user and resolve the request's incident, or file one already resolved |
| HPC account setup failed | `hpc_account_provisioning_failed` | the account signup plugin's `create_home` | File an admin-only child of the account's incident; a later success resolves it |

A sender view also matches its subclasses: the storage plugin, for one, replaces
`AllocationCreateView` with its own subclass, so matching the class exactly would depend on the
order of `INSTALLED_APPS`.

**Storage requests resolve on storage success, not on approval.** The storage plugin creates
shares and sets quotas in background tasks after approval, and records each outcome in an allocation
attribute. Resolving on approval could tell the customer "done" before, or despite, a failure. A
failure leaves the incident open, and files a child ticket with only the approving admin on it, so
no customer is emailed; it says what failed and why. The resolve runs in the
storage plugin's task, where the approving admin's switch isn't visible, so approving with the
switch off leaves a private `ticketing_suppressed` marker on the allocation and that request's
resolve is skipped. See "Triggers" in `docs/design.md`.

**Everything else resolves on approval:** allocations on non-Storage resources, and Storage change
requests with no quota change (an end-date extension, say). The storage plugin does nothing for
them, so there's no outcome to wait for. They get a generic message: `allocation_new/generic.txt`
or `allocation_change/generic.txt`, unless a template named after the resource, the resource it's an
alias of (`TICKETING_RESOURCE_TEMPLATE_ALIASES`), or its type exists.
Which way a request goes copies the storage plugin's own rule (`storage_will_provision`); see
"What the storage plugin doesn't provision" in `docs/design.md`.

**Project user notices are once per calendar day, by design.** The first add or remove on a project
files a generic, already-resolved notice ("the users on your project have changed"). Every later
change to that project's users the same day files nothing. That includes a removal after a morning
add, so the PI and Approvers aren't told about it. The next day's first change files a new notice.

**Adding or removing the PI files nothing.** Tufts' project-create view sends
`project_activate_user` for the new project's PI, so without this every new project would get a
notice that its users had changed. A PI isn't otherwise added to or removed from a project.
Ticketing admins (see "Ticketing admins" below) are skipped too: they aren't project members
to notify. See "Project user notices" in `docs/design.md`.

**Each user added also gets a notice of their own.** It's a separate already-resolved incident with
the added user as contact person, so ServiceNow emails them the message (it emails the contact
person and watch list, not the caller, who is the PI as on every project ticket)
(`project_user_added_notification.txt`): they've been added to the project, where the storage access
guides are, and that access can take an hour or two to appear. Nobody is watch-listed, since the PI
and Approvers get the project notice instead. Adding five users files five of these. Removed users
get nothing.

If the project has storage that needs an HPC account and the added user has none, the notice also
says how to request one. Which storage needs one is up to admins: set the Yes/No resource attribute
`requires_hpc_account` (migration 0007 creates the type) to Yes on those resources. Until a resource
is set, nobody is told. See "Project user notices" in `docs/design.md` for the other conditions.

Denials send no signal; their incidents stay open for admins to handle manually. Allocation renewals
and account upgrade requests are unused at Tufts and out of scope. See "Out of scope" in
`docs/design.md`.

## Requires a companion ColdFront change

All these signals already exist in ColdFront. A companion PR to the ColdFront fork adds the
`requestor_pk` kwarg to the two request signals (until then the receivers take the submitter from
the current request, which works only while the signal is sent from a view) and
the `EMAIL_TICKET_SYSTEM_NOTIFICATIONS_ENABLED` gate that switches off ColdFront's own ticket-queue
emails. See "Companion ColdFront change" in `docs/design.md`.

## Install

Add the package to the deployment's dependencies, then in ColdFront's `local_settings.py`:

```python
import os

INSTALLED_APPS += ["ticketing"]

TICKETING_ENABLE_SIGNALS = True
# Assignee of resolved tickets no admin is responsible for (HPC accounts), or whose admin isn't known
# (and, as caller of a ticket, the one user whose location isn't looked up)
TICKETING_ASSIGNED_TO = "<service-account-utln>"
# What ticket text calls this site ("View in ColdFront: ..."); default "ColdFront".
# TICKETING_SITE_NAME = "RCRM"
# Tickets show attribute names like slurm_account_name as words ("Slurm account name"), writing
# known terms their own way ("GPU", "FreeIPA"; see KNOWN_TERMS in ticketing/allocation_updates.py).
# Add terms, or respell a default:
# TICKETING_KNOWN_TERMS = ["NetApp", "SLURM"]
# Customer messages are chosen by resource name, then resource type (see "What tickets say" in
# docs/design.md). Let variants of a resource share its messages instead of copying them:
# TICKETING_RESOURCE_TEMPLATE_ALIASES = {"Staff - Tier 1 HPC": "Tier 1 HPC"}

# ServiceNow connection. Read credentials from the environment rather than committing them.
SERVICENOW_URL = os.environ["SERVICENOW_URL"]
SERVICENOW_USERNAME = os.environ["SERVICENOW_USERNAME"]
SERVICENOW_PASSWORD = os.environ["SERVICENOW_PASSWORD"]

# Hand ticket creation over to this plugin
EMAIL_TICKET_SYSTEM_NOTIFICATIONS_ENABLED = False

# django-q2: retry must exceed timeout or slow API calls get re-run while still in flight
Q_CLUSTER["retry"] = 600

# The admin ticketing switch in the menu bar
TEMPLATES[0]["OPTIONS"]["context_processors"].append("ticketing.context_processors.ticketing_toggle")
```

and in `local_urls.py`:

```python
from django.urls import include, path
from coldfront.config.urls import urlpatterns

urlpatterns.append(path("ticketing/", include("ticketing.urls")))
```

### Ticketing admins

The plugin's controls are for **ticketing admins**: superusers, and users granted the
`ticketing.manage_ticketing` permission ("Can use the ServiceNow ticketing controls"), directly or
through a group, in Django admin. Django's `is_staff` alone doesn't count. Ticketing admins:

- get the ticketing switch, the ticket card and its link form;
- can view filed tickets in Django admin (which itself admits only `is_staff` users);
- open no ticket when they submit an allocation or change request (see the link form, below);
- file no project user notices when they're added to or removed from a project.

### Admin ticketing switch

Ticketing admins get a "Ticket filing on / off" item in the user menu. With it off, nothing they do
files or resolves a ticket, until they switch it back on or their session ends. The switch is rarely
used, so the menu bar shows something only while ticketing is off (a small yellow "off" button,
which turns it back on) or when the switch can't work. The site's navbar template includes both,
guarded so the template still renders where the plugin isn't installed: the first inside the user
menu's dropdown, the second in the menu bar.

```django
{% if ticketing_toggle %}{% include 'ticketing/user_menu_toggle.html' %}{% endif %}
{% if ticketing_toggle %}{% include 'ticketing/navbar_off_indicator.html' %}{% endif %}
```

Both post a plain form, which the toggle view redirects back, so the page reloads showing the new
state in both places.

The switch relies on simple-history's `HistoryRequestMiddleware`, which is in ColdFront's default
`MIDDLEWARE`. If it's missing, the control shows "Ticket switch unavailable" and refuses to switch.

### Links to filed tickets

Each ticket the plugin files is recorded as a `FiledTicket` (run `manage.py migrate` after
installing): the incident number and `sys_id`, what it's about, and when the plugin resolved it.
Ticketing admins can see them in two places:

- **Django admin**, under Ticketing, read-only. This is the only place HPC account tickets show,
  since ColdFront has no page for a user.
- **A "ServiceNow Tickets" card** on allocation and project pages, linking each ticket. A project's
  card includes its allocations' tickets, and an allocation's includes its change requests'. The
  site's `allocation/allocation_detail.html` and `project/project_detail.html` overrides include it,
  guarded like the switch:

  ```django
  {% if ticketing_toggle %}{% include 'ticketing/filed_tickets.html' with subject=allocation %}{% endif %}
  {% if ticketing_toggle %}{% include 'ticketing/filed_tickets.html' with subject=project %}{% endif %}
  ```

  The card also has a **"Link a ServiceNow ticket"** form, for requests filed in ServiceNow directly
  (by email or the portal). Give it the incident number and what it's for: on an allocation's page,
  its request or a change request; on a project's page, today's project user changes or any of its
  allocations' requests, grouped by allocation (Denied, Expired and Revoked allocations are left out
  there; their own pages still offer them). ColdFront then resolves that incident instead of
  filing its own. Any incident ColdFront had already opened for the request is marked as a
  duplicate of it: ColdFront sets `u_duplicate_of`, and `parent` to the linked incident, and nothing
  else; ServiceNow's own duplicate process takes it from there.
  The card shows for ticketing admins even with no tickets, for the form.

  Each row names what the ticket is for, such as "RStore allocation (New, 2026-10-14)", linked to
  its page, so two requests on one project are easy to tell apart. A storage-failure ticket also
  shows the request ticket it's a child of. Hovering over a linked ticket's "linked" badge shows
  who linked it and when. Until it's resolved, a linked ticket has an **unlink** control beside the
  badge, for a ticket linked to the wrong request: ColdFront clears the incident's correlation_id
  (adding an internal work note) and forgets the link, so the request can be linked again.

  Requests submitted by ticketing admins open no ticket, since one would email
  the PI and Approvers before the customer's ServiceNow ticket could be linked. They're still
  resolved, assigned to the admin who approved them. See "Linking tickets filed in ServiceNow" in
  `docs/design.md`.

Links are built from `SERVICENOW_URL` when shown, so they follow the instance the site is configured
for. Records survive deleting what they're about (the link is cleared, the `correlation_id` stays).
Deleting a record only forgets the link; the ticket stays in ServiceNow.

## Layout

```
ticketing/
  apps.py       AppConfig; ready() registers the checks, and imports signals when TICKETING_ENABLE_SIGNALS
  checks.py     W001: the requires_hpc_account resource attribute type exists
  signals.py    requests, storage success, project user changes, HPC accounts -> enqueue_ticket
  dispatch.py   enqueue_ticket: the one way tasks get queued; honours the admin switch
  toggle.py     the admin switch, kept in the session
  permissions.py   is_ticketing_admin: superusers and holders of ticketing.manage_ticketing
  views.py, urls.py, context_processors.py   the menu-bar control (htmx)
  slots.py      TicketSlot: the one ticket kept per request or event; correlation ids
  tasks/        the tasks, re-exported as ticketing.tasks.<name>, which is how they're queued:
    allocations.py, storage_failures.py, project_users.py, hpc_accounts.py
                one module per kind of ticket
    filing.py   open, resolve or file, and record the incident that fills a slot
    people.py   who is on a ticket, and who approved a request
  models.py     FiledTicket: each ticket filed, what it's about, and its ServiceNow link
  admin.py      FiledTicket, read-only
  linking.py    adopt a ticket filed in ServiceNow (the card's link form, LinkTicketView)
  templatetags/ticketing_tags.py   filed_tickets_for, link_form_for, for the ticket card
  client.py     ServiceNow Table API client (requests)
  tickets.py    ServiceNowIncident (the incident payload) and ServiceNow's choice values
                (adapted from rt-ticket-utils)
  text.py       render_ticket_text: renders a ticket template, adding site_name
  templates/ticketing/   Django templates for incident description and resolution text
  tests/        settings.py layers on coldfront's real settings; conftest.py fixtures
docs/
  design.md         how it works and why
  email_usage.md    inventory of ColdFront's existing email behavior
  servicenow-ticket-examples/   every ticket the plugin files, generated by the test suite
scripts/        for checking against a dev instance; credentials come from an env file
                (SERVICENOW_URL, SERVICENOW_USERNAME, SERVICENOW_PASSWORD; see each --help)
  servicenow_fields.py   read-only: a table's fields and their choice values, and what
                         given incidents or users hold in them
  dev_ticket_check.py    files test incidents through the plugin's client, checks what
                         ServiceNow stored, then resolves them; refuses non-dev URLs
```
