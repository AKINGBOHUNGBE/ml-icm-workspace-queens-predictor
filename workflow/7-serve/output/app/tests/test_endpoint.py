"""The acceptance examples from spec.md, exactly."""

import pytest

GOOD = {"address": "19-24 81 STREET, QUEENS, NY 11370", "sale_date": "2025-06-15"}


def test_good_request(client):
    reply = client.post("/predict", json=GOOD)
    assert reply.status_code == 200
    assert reply.json() == {
        "probability_above_median": 0.1603,
        "class": 0,
        "zip_median_price": 998000,
        "comparison_sales": 76,
        "bbl": "4009490022",
        "matched_address": "19-24 81 STREET",
        "zip": "11370",
        "model_version": "1.0.0",
        "pluto_version": "24v2",
    }


@pytest.mark.parametrize("address", ["19-24 81st st", "19-24 81ST STREET, QUEENS, NY 11370", "  19-24 81 street 11370 "])
def test_other_ways_of_writing_the_address(client, address):
    reply = client.post("/predict", json={**GOOD, "address": address})
    assert reply.status_code == 200 and reply.json()["bbl"] == "4009490022"


@pytest.mark.parametrize("address, date, status, error", [
    ("1 NOWHERE STREET", "2025-06-15", 404, "address_not_found"),
    ("101-18 102 STREET", "2025-06-15", 409, "ambiguous_address"),
    ("19-24 81 STREET", "2026-01-10", 422, "date_not_supported"),
    ("ROCKAWAY POINT BLVD, QUEENS, NY 11697", "2025-06-15", 422, "area_not_supported"),
    ("78-01 19 AVENUE, QUEENS, NY 11370", "2025-06-15", 422, "not_a_family_home"),
    ("76-04 265 STREET, QUEENS, NY 11040", "2025-01-15", 422, "too_few_sales"),
])
def test_problem_requests(client, address, date, status, error):
    reply = client.post("/predict", json={"address": address, "sale_date": date})
    assert reply.status_code == status
    assert reply.json()["error"] == error
    assert reply.json()["message"]


def test_ambiguous_address_lists_the_matches_and_the_zip_settles_it(client):
    reply = client.post("/predict", json={**GOOD, "address": "101-18 102 STREET"})
    assert {match["zip"] for match in reply.json()["matches"]} == {"11368", "11416"}
    settled = client.post("/predict", json={**GOOD, "address": "101-18 102 STREET, QUEENS, NY 11416"})
    assert settled.status_code == 200


@pytest.mark.parametrize("body", [
    {"address": "19-24 81 STREET", "sale_date": "2025-02-30"},
    {"address": "19-24 81 STREET", "sale_date": "next tuesday"},
    {"address": "", "sale_date": "2025-06-15"},
    {"sale_date": "2025-06-15"},
])
def test_invalid_requests_name_the_bad_field(client, body):
    reply = client.post("/predict", json=body)
    assert reply.status_code == 422
    assert reply.json()["detail"][0]["loc"][0] == "body"


def test_assignment_2_routes_still_work(client):
    assert client.get("/").json() == {"Hello": "World"}
    assert client.get("/add/2/3").json() == {"sum": 5}
