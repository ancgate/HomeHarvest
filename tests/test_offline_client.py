"""Offline tests for the fork's steady rate limit on top of upstream's HTTP layer."""

import pytest

from homeharvest import scrape_property
from homeharvest.core.client import RateLimiter, limiter_for
from homeharvest.core.scrapers import ScraperInput
from homeharvest.core.scrapers.http import HttpResponse
from homeharvest.core.scrapers.realtor import RealtorScraper


class FakeClock:
    def __init__(self):
        self.now = 0.0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def test_rate_limiter_spaces_requests():
    clock = FakeClock()
    limiter = RateLimiter(jitter=0.0, clock=clock.clock, sleep=clock.sleep)
    for _ in range(5):
        limiter.wait(2.0)
    assert clock.now == pytest.approx(2.0)  # 5 requests at 2/s: first at t=0, last at t=2
    assert limiter.wait(None) == 0 and limiter.wait(0) == 0


def test_rate_limit_jitter_bounds():
    clock = FakeClock()
    limiter = RateLimiter(jitter=0.2, clock=clock.clock, sleep=clock.sleep)
    for _ in range(50):
        limiter.wait(1.0)
    assert all(0.8 - 1e-9 <= g <= 1.2 + 1e-9 for g in clock.sleeps)


def test_one_limiter_per_host_shared_by_scrapers():
    a = RealtorScraper(ScraperInput(location="x", listing_type=None))
    b = RealtorScraper(ScraperInput(location="y", listing_type=None))
    assert a.rate_limiter is b.rate_limiter is limiter_for(RealtorScraper.SEARCH_GQL_URL)


def test_graphql_post_waits_on_the_rate_limit(monkeypatch):
    scraper = RealtorScraper(ScraperInput(location="x", listing_type=None, requests_per_second=1.5))
    rates = []
    monkeypatch.setattr(scraper.rate_limiter, "wait", lambda rate: rates.append(rate) or 0.0)
    monkeypatch.setattr(scraper.http, "post",
                        lambda url, **kw: HttpResponse(200, {}, b'{"data": {"ok": 1}}', url=url))
    assert scraper._graphql_post("query X { version }", {}, "X") == {"data": {"ok": 1}}
    assert rates == [1.5]


def test_rate_limit_is_off_by_default():
    assert RealtorScraper(ScraperInput(location="x", listing_type=None)).requests_per_second is None


def test_scrape_property_validates_rate():
    with pytest.raises(ValueError, match="requests_per_second"):
        scrape_property("Lehigh Acres, FL", requests_per_second=-1)
