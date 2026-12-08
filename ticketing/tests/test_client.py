import json
import logging

import pytest
import responses
from responses import matchers

from ticketing.client import IncidentRef, ServiceNowClient, ServiceNowError, UnknownReference, client_from_settings
from ticketing.tickets import ServiceNowIncident

BASE = "https://servicenow.example"
TABLE = f"{BASE}/api/now/v1/table"


@pytest.fixture
def client():
    return ServiceNowClient(BASE + "/", "svc_user", "secret")


@pytest.fixture
def api():
    with responses.RequestsMock() as rsps:
        yield rsps


def user_lookup(api, utln, sys_id):
    api.get(
        f"{TABLE}/sys_user",
        match=[
            matchers.query_param_matcher(
                {"sysparm_query": f"user_name={utln}", "sysparm_fields": "sys_id"}, strict_match=False
            )
        ],
        json={"result": [{"sys_id": sys_id}]},
    )


def location_lookup(api, utln, location, status=200):
    """The user's sys_user.location: a cmn_location sys_id, or "" when they have none."""
    return api.get(
        f"{TABLE}/sys_user",
        match=[
            matchers.query_param_matcher(
                {"sysparm_query": f"user_name={utln}", "sysparm_fields": "location"}, strict_match=False
            )
        ],
        json={"result": [{"location": location}]},
        status=status,
    )


def other_lookups(api):
    """The non-person references every ticket() resolves."""
    user_lookup(api, "svc_test", "u-svc")
    api.get(f"{TABLE}/sys_user_group", json={"result": [{"sys_id": "g-rt"}]})
    api.get(f"{TABLE}/cmdb_ci_service", json={"result": [{"sys_id": "s-hpc"}]})


def incident_create(api):
    return api.post(f"{TABLE}/incident", json={"result": {"sys_id": "i-1", "number": "INC0000001"}}, status=201)


def ticket():
    return ServiceNowIncident(
        u_contact_person="jdoe01",
        caller_id="jdoe01",
        short_description="New allocation request",
        assigned_to="svc_test",
        correlation_id="coldfront:allocation:7",
    )


def test_create_incident_resolves_references_and_returns_number(client, api):
    user_lookup(api, "jdoe01", "u-jdoe")
    location_lookup(api, "jdoe01", "")
    user_lookup(api, "svc_test", "u-svc")
    api.get(f"{TABLE}/sys_user_group", json={"result": [{"sys_id": "g-rt"}]})
    api.get(f"{TABLE}/cmdb_ci_service", json={"result": [{"sys_id": "s-hpc"}]})
    create = api.post(
        f"{TABLE}/incident",
        match=[matchers.query_param_matcher({"sysparm_fields": "sys_id,number"}, strict_match=False)],
        json={"result": {"sys_id": "i-1", "number": "INC0000001"}},
        status=201,
    )

    incident = client.create_incident(ticket())

    assert incident == IncidentRef(sys_id="i-1", number="INC0000001")
    body = json.loads(create.calls[0].request.body)
    assert body["caller_id"] == body["u_contact_person"] == "u-jdoe"
    assert body["assigned_to"] == "u-svc"
    assert body["assignment_group"] == "g-rt"
    assert body["u_business_service"] == "s-hpc"
    assert body["correlation_id"] == "coldfront:allocation:7"
    assert "state" not in body


def test_sends_basic_auth_and_json_headers(client, api):
    call = api.get(f"{TABLE}/incident", json={"result": []})

    client.find_incident("coldfront:allocation:7")

    headers = call.calls[0].request.headers
    assert headers["Authorization"].startswith("Basic ")
    assert headers["Accept"] == "application/json"


def test_repeated_lookups_hit_the_api_once(client, api):
    lookup = api.get(f"{TABLE}/sys_user", json={"result": [{"sys_id": "u-jdoe"}]})

    client.sys_id_for("sys_user", "user_name", "jdoe01")
    client.sys_id_for("sys_user", "user_name", "jdoe01")

    assert lookup.call_count == 1


NO_RECORD = {
    "error": {
        "message": "No Record found",
        "detail": "Records matching query not found. Check query parameter or offset parameter",
    },
    "status": "failure",
}


def test_lookup_with_no_match_raises(client, api):
    # What the Tufts instance actually returns for a query with no matches.
    api.get(f"{TABLE}/sys_user", status=404, json=NO_RECORD)

    # A LookupError, so to_payload can leave an unknown watcher off instead of failing the ticket.
    with pytest.raises(UnknownReference, match="found no"):
        client.sys_id_for("sys_user", "user_name", "nobody")


def test_find_treats_404_as_no_matches(client, api):
    api.get(f"{TABLE}/sys_user", status=404, json=NO_RECORD)

    assert client.find("sys_user", "user_name", "nobody") == []


def test_404_on_a_write_still_raises(client, api):
    api.patch(f"{TABLE}/incident/gone", status=404, json=NO_RECORD)

    with pytest.raises(ServiceNowError, match="404"):
        client.update_incident("gone", {"state": "6"})


def test_ambiguous_lookup_raises(client, api):
    api.get(f"{TABLE}/sys_user_group", json={"result": [{"sys_id": "a"}, {"sys_id": "b"}]})

    with pytest.raises(UnknownReference, match="more than one"):
        client.sys_id_for("sys_user_group", "name", "Research")


def test_query_values_cannot_add_conditions(client):
    with pytest.raises(ValueError):
        client.find("sys_user", "user_name", "jdoe01^ORactive=true")


def test_http_error_raises_with_status_and_body(client, api):
    api.post(f"{TABLE}/incident", status=403, json={"error": {"message": "Insufficient rights"}})

    with pytest.raises(ServiceNowError, match="403.*Insufficient rights"):
        client.create("incident", {"short_description": "x"})


def test_find_incident_by_correlation_id(client, api):
    api.get(
        f"{TABLE}/incident",
        match=[
            matchers.query_param_matcher({"sysparm_query": "correlation_id=coldfront:allocation:7"}, strict_match=False)
        ],
        json={"result": [{"sys_id": "i-1", "number": "INC0000001"}]},
    )

    assert client.find_incident("coldfront:allocation:7") == IncidentRef(sys_id="i-1", number="INC0000001")


@pytest.mark.parametrize(("stored", "expected"), [("u-svc", "u-svc"), ("", None)])
def test_find_incident_reports_the_assignee(client, api, stored, expected):
    api.get(
        f"{TABLE}/incident",
        match=[matchers.query_param_matcher({"sysparm_fields": "sys_id,number,state,assigned_to"}, strict_match=False)],
        json={"result": [{"sys_id": "i-1", "number": "INC0000001", "state": "2", "assigned_to": stored}]},
    )

    assert client.find_incident("coldfront:allocation:7").assigned_to == expected


@pytest.mark.parametrize(("stored", "expected"), [("coldfront:allocation:7", "coldfront:allocation:7"), ("", None)])
def test_find_incident_by_number_reports_its_correlation_id(client, api, stored, expected):
    api.get(
        f"{TABLE}/incident",
        match=[
            matchers.query_param_matcher(
                {
                    "sysparm_query": "number=INC0000001",
                    "sysparm_fields": "sys_id,number,state,assigned_to,correlation_id",
                },
                strict_match=False,
            )
        ],
        json={"result": [{"sys_id": "i-1", "number": "INC0000001", "state": "1", "correlation_id": stored}]},
    )

    incident = client.find_incident_by_number("INC0000001")

    assert incident == IncidentRef(sys_id="i-1", number="INC0000001")
    assert incident.correlation_id == expected


def test_find_incident_by_number_returns_none_when_absent(client, api):
    api.get(f"{TABLE}/incident", status=404, json=NO_RECORD)

    assert client.find_incident_by_number("INC0000001") is None


def test_find_incident_returns_none_when_absent(client, api):
    api.get(f"{TABLE}/incident", status=404, json=NO_RECORD)

    assert client.find_incident("coldfront:allocation:7") is None


def test_update_incident_patches_the_record(client, api):
    patch = api.patch(f"{TABLE}/incident/i-1", json={"result": {"sys_id": "i-1"}})

    client.update_incident("i-1", {"state": "6", "close_notes": "Allocation activated"})

    assert json.loads(patch.calls[0].request.body) == {"state": "6", "close_notes": "Allocation activated"}


def test_update_incident_resolves_the_assignee(client, api):
    user_lookup(api, "svc_test", "u-svc")
    patch = api.patch(f"{TABLE}/incident/i-1", json={"result": {"sys_id": "i-1"}})

    client.update_incident("i-1", {"assigned_to": "svc_test", "state": "6"})

    assert json.loads(patch.calls[0].request.body) == {"assigned_to": "u-svc", "state": "6"}


def test_update_incident_truncates_long_text(client, api):
    patch = api.patch(f"{TABLE}/incident/i-1", json={"result": {"sys_id": "i-1"}})

    client.update_incident("i-1", {"comments": "x" * 10_000})

    assert len(json.loads(patch.calls[0].request.body)["comments"]) == 4000


# -- ColdFront never closes an incident -------------------------------------------------------


@pytest.mark.parametrize("closed", ["7", 7])
def test_update_incident_refuses_the_closed_state(client, api, closed):
    with pytest.raises(ValueError, match="Closed"):
        client.update_incident("i-1", {"state": closed, "close_notes": "Duplicate ticket"})

    assert len(api.calls) == 0  # nothing sent


def test_create_incident_refuses_the_closed_state(client, api):
    closed_ticket = ServiceNowIncident(**{**ticket().__dict__, "state": "7"})

    with pytest.raises(ValueError, match="Closed"):
        client.create_incident(closed_ticket)

    assert not [call for call in api.calls if call.request.method == "POST"]


@pytest.mark.parametrize("write", ["create", "update"])
def test_the_table_primitives_refuse_the_closed_state_on_incidents(client, api, write):
    args = ("incident", {"state": "7"}) if write == "create" else ("incident", "i-1", {"state": "7"})

    with pytest.raises(ValueError, match="Closed"):
        getattr(client, write)(*args)

    assert len(api.calls) == 0


def test_create_incident_sets_the_callers_location(client, api):
    user_lookup(api, "jdoe01", "u-jdoe")
    location_lookup(api, "jdoe01", "loc-200-boston")
    other_lookups(api)
    create = incident_create(api)

    client.create_incident(ticket())

    # sys_user.location and incident.location both point at cmn_location, so the sys_id carries over
    assert json.loads(create.calls[0].request.body)["location"] == "loc-200-boston"


def test_a_caller_without_a_location_leaves_it_off(client, api):
    user_lookup(api, "jdoe01", "u-jdoe")
    location_lookup(api, "jdoe01", "")
    other_lookups(api)
    create = incident_create(api)

    client.create_incident(ticket())

    assert "location" not in json.loads(create.calls[0].request.body)


def test_a_failed_location_lookup_still_files_the_ticket(client, api, caplog):
    user_lookup(api, "jdoe01", "u-jdoe")
    location_lookup(api, "jdoe01", "", status=500)
    other_lookups(api)
    create = incident_create(api)

    with caplog.at_level(logging.WARNING):
        incident = client.create_incident(ticket())

    assert incident.number == "INC0000001"
    assert "location" not in json.loads(create.calls[0].request.body)
    assert "jdoe01" in caplog.text


def test_the_service_account_as_caller_gets_no_location(api):
    client = ServiceNowClient(BASE, "svc_user", "secret", no_location_for=("svc_test",))
    other_lookups(api)
    create = incident_create(api)
    service_ticket = ServiceNowIncident(
        **{**ticket().__dict__, "caller_id": "svc_test", "u_contact_person": "svc_test"}
    )

    client.create_incident(service_ticket)

    # no location lookup was registered, so making one would have failed the call
    assert "location" not in json.loads(create.calls[0].request.body)


def test_client_from_settings_skips_location_for_the_service_account(settings):
    settings.SERVICENOW_URL = BASE
    settings.SERVICENOW_USERNAME = "svc_user"
    settings.SERVICENOW_PASSWORD = "secret"
    settings.TICKETING_ASSIGNED_TO = "svc_test"

    assert client_from_settings().no_location_for == frozenset({"svc_test"})
