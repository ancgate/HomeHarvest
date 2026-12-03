"""Offline tests for opt-in environmental risk (property history is upstream's extra_property_data now)."""

import pytest

from homeharvest import scrape_property, to_osm_map
from homeharvest.core.scrapers.realtor import RealtorScraper

from .fakes import FakeRealtorAPI, make_home

RISK_DETAIL = {
    "property_id": "1",
    "local": {
        "flood": {"flood_factor_score": 6, "flood_factor_severity": "Major", "flood_trend": "increasing",
                  "fema_zone": ["AE"], "insurance_requirement": "Flood insurance required",
                  "environmental_risk": 6, "firststreet_url": "https://firststreet.org/property/1"},
        "wildfire": {"fire_factor_score": 1, "fire_factor_severity": "Minimal", "fire_trend": None,
                     "firststreet_url": "https://firststreet.org/property/1"},
        "heat": {"heat_factor_score": 8, "heat_factor_severity": "Severe", "heat_trend": None, "firststreet_url": None},
        "wind": {"wind_factor_score": 9, "wind_factor_severity": "Extreme", "wind_trend": None, "firststreet_url": None},
        "air": {"air_factor_score": 2, "air_factor_severity": "Minor", "air_trend": None, "firststreet_url": None},
        "noise": {"score": 71.0, "noise_categories": [{"type": "traffic", "text": "Moderate"}]},
    },
}


@pytest.fixture
def fake_api(monkeypatch):
    def install(**kwargs):
        api = FakeRealtorAPI(**kwargs)
        monkeypatch.setattr(RealtorScraper, "_graphql_post", lambda self, q, v, op: api(self, q, v, op))
        return api
    return install


# ---------------------------------------------------------------------------
# Environmental risk
# ---------------------------------------------------------------------------

def test_include_environmental_risk(fake_api):
    api = fake_api(homes=[make_home("1")], details={"1": RISK_DETAIL})
    df = scrape_property("Lehigh Acres, FL", listing_type="for_sale", include_environmental_risk=True)

    row = df.iloc[0]
    assert (row["flood_factor_score"], row["flood_factor_severity"]) == (6, "Major")
    assert row["flood_fema_zone"] == "AE"
    assert row["flood_insurance_requirement"] == "Flood insurance required"
    assert (row["fire_factor_score"], row["fire_factor_severity"]) == (1, "Minimal")
    assert row["heat_factor_severity"] == "Severe" and row["wind_factor_score"] == 9
    assert row["air_factor_severity"] == "Minor" and row["noise_score"] == 71.0
    assert row["environmental_risk_url"] == "https://firststreet.org/property/1"

    (query,) = api.queries("GetPropertyDetails")
    assert "flood_factor_score" in query and "property_history" not in query
    assert api.schema_errors == []


def test_environmental_risk_pydantic_and_raw(fake_api):
    fake_api(homes=[make_home("1")], details={"1": RISK_DETAIL})
    (prop,) = scrape_property("Lehigh Acres, FL", listing_type="for_sale", include_environmental_risk=True,
                              return_type="pydantic")
    assert prop.environmental_risk.flood.fema_zone == ["AE"]
    assert prop.environmental_risk.wind.severity == "Extreme"
    assert prop.environmental_risk.noise_categories == [{"type": "traffic", "text": "Moderate"}]

    (raw,) = scrape_property("Lehigh Acres, FL", listing_type="for_sale", include_environmental_risk=True,
                             return_type="raw")
    assert raw["local"]["flood"]["flood_factor_score"] == 6


def test_flags_off_by_default(fake_api):
    api = fake_api(homes=[make_home("1")], details={"1": RISK_DETAIL})
    df = scrape_property("Lehigh Acres, FL", listing_type="for_sale")
    assert "flood_factor_score" not in df.columns
    assert api.queries("GetPropertyDetails") == []


def test_all_flags_share_one_batched_query(fake_api):
    api = fake_api(homes=[make_home("1")], details={"1": RISK_DETAIL})
    df = scrape_property("Lehigh Acres, FL", listing_type="for_sale",
                         include_environmental_risk=True, include_insurance=True, include_market_stats=True)
    assert len(api.queries("GetPropertyDetails")) == 1
    assert df.iloc[0]["flood_factor_severity"] == "Major"
    assert api.schema_errors == []


def test_missing_risk_data_leaves_columns_empty(fake_api):
    fake_api(homes=[make_home("1")], details={"1": {"property_id": "1", "local": None}})
    df = scrape_property("Lehigh Acres, FL", listing_type="for_sale", include_environmental_risk=True)
    assert df.iloc[0][["flood_factor_score", "fire_factor_score"]].isna().all()


def test_risk_appears_in_map_popups(fake_api):
    fake_api(homes=[make_home("1")], details={"1": RISK_DETAIL})
    df = scrape_property("Lehigh Acres, FL", listing_type="for_sale", include_environmental_risk=True)
    page = to_osm_map(df)
    assert "Flood risk" in page and "Major (6/10)" in page and "FEMA zone" in page
