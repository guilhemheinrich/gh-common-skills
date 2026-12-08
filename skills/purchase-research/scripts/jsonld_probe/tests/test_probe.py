"""Unit tests for probe.py. No network: fetchers and robots are stubs."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import probe  # noqa: E402


def fixture(name):
    with open(os.path.join(HERE, "fixtures", name), encoding="utf-8") as handle:
        return handle.read()


def ok_response(html, url="https://shop.example.test/p", status=200):
    return probe.Response(status, url, html.encode("utf-8"), "text/html; charset=utf-8")


class FakeClock:
    def __init__(self):
        self.now = 1000.0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def make_prober(pages=None, robots=None, **kwargs):
    """pages: dict url -> Response or Exception. robots: dict host -> (status, text)."""
    calls = {"pages": [], "robots": []}
    fake = FakeClock()
    pages = pages or {}
    robots = robots if robots is not None else {}

    def fetcher(url):
        calls["pages"].append(url)
        value = pages[url]
        if isinstance(value, Exception):
            raise value
        return value

    def robots_fetcher(url):
        calls["robots"].append(url)
        host = url.split("/")[2]
        value = robots.get(host, (404, ""))
        if isinstance(value, Exception):
            raise value
        return value

    prober = probe.Prober(fetcher=fetcher, robots_fetcher=robots_fetcher,
                          sleep=fake.sleep, clock=fake.clock, **kwargs)
    return prober, calls, fake


class ParsingTests(unittest.TestCase):
    def test_product_with_rating_and_offer(self):
        res = probe.analyze_html(fixture("product_with_rating.html"))
        self.assertEqual(res["status"], "ok")
        rating = res["ratings"][0]
        self.assertEqual(rating["item_type"], "Product")
        self.assertEqual(rating["item_name"], "Acme RoboVac X1")
        self.assertEqual(rating["rating_value"], 4.6)
        self.assertEqual(rating["review_count"], 1234)
        self.assertEqual(rating["best"], 5.0)
        self.assertEqual(rating["worst"], 1.0)
        offer = res["offers"][0]
        self.assertEqual(offer["product_name"], "Acme RoboVac X1")
        self.assertEqual(offer["brand"], "Acme")
        self.assertEqual(offer["sku"], "ROBO-X1")
        self.assertEqual(offer["gtin"], "0123456789012")
        self.assertEqual(offer["price"], "1299.00")
        self.assertEqual(offer["price_number"], 1299.0)
        self.assertEqual(offer["currency"], "EUR")
        self.assertEqual(offer["availability"], "InStock")
        self.assertEqual(offer["seller"], "Example Shop")
        self.assertEqual(offer["price_valid_until"], "2027-01-31")
        self.assertEqual(offer["url"], "https://shop.example.test/robovac-x1")
        self.assertIn("Product", res["raw_types"])
        self.assertIn("Offer", res["raw_types"])

    def test_organization_rating_uses_rating_count(self):
        res = probe.analyze_html(fixture("organization_with_rating.html"))
        self.assertEqual(res["status"], "ok")
        rating = res["ratings"][0]
        self.assertEqual(rating["item_type"], "Organization")
        self.assertEqual(rating["rating_value"], 3.9)
        self.assertEqual(rating["review_count"], 5821)
        org = res["organizations"][0]
        self.assertEqual(org["name"], "Example Shop")
        self.assertEqual(org["same_as"], ["https://social.example.test/exampleshop"])
        self.assertEqual(res["offers"], [])

    def test_aggregate_offer(self):
        res = probe.analyze_html(fixture("aggregate_offer.html"))
        offer = res["offers"][0]
        self.assertEqual(offer["offer_type"], "AggregateOffer")
        self.assertEqual(offer["price"], "899,90")
        self.assertEqual(offer["price_number"], 899.9)
        self.assertEqual(offer["high_price"], "1 099,00")
        self.assertEqual(offer["offer_count"], 7)
        self.assertEqual(offer["brand"], "Acme")

    def test_graph_and_top_level_list(self):
        res = probe.analyze_html(fixture("graph.html"))
        self.assertEqual(res["status"], "ok")
        self.assertEqual(len(res["offers"]), 2)
        self.assertEqual({o["availability"] for o in res["offers"]}, {"OutOfStock", "PreOrder"})
        self.assertTrue(all(o["product_name"] == "Graph Widget" for o in res["offers"]))
        self.assertEqual(res["ratings"][0]["review_count"], 12)
        self.assertEqual(res["ratings"][0]["item_name"], "Graph Widget")
        self.assertEqual(res["organizations"][0]["name"], "Example Shop")
        for expected in ("WebSite", "Vehicle", "BreadcrumbList"):
            self.assertIn(expected, res["raw_types"])

    def test_invalid_jsonld(self):
        res = probe.analyze_html(fixture("invalid_jsonld.html"))
        self.assertEqual(res["status"], "parse_error")
        self.assertTrue(any("invalid JSON" in n for n in res["notes"]))

    def test_invalid_block_does_not_stop_valid_block(self):
        res = probe.analyze_html(fixture("mixed_valid_invalid.html"))
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["offers"][0]["product_name"], "Survivor")
        self.assertTrue(any("invalid JSON" in n for n in res["notes"]))

    def test_trailing_commas_are_repaired(self):
        res = probe.analyze_html(fixture("trailing_comma.html"))
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["offers"][0]["product_name"], 'Comma, "Quoted" ,}')
        self.assertEqual(res["offers"][0]["price_number"], 5.0)
        self.assertTrue(any("repaired trailing commas" in n for n in res["notes"]))

    def test_no_jsonld(self):
        res = probe.analyze_html(fixture("no_jsonld.html"))
        self.assertEqual(res["status"], "no_jsonld")

    def test_number_parsing(self):
        self.assertEqual(probe.parse_number("1 299,00"), 1299.0)
        self.assertEqual(probe.parse_number("1.299,00"), 1299.0)
        self.assertEqual(probe.parse_number("1,299.00"), 1299.0)
        self.assertEqual(probe.parse_number("EUR 12,5"), 12.5)
        self.assertIsNone(probe.parse_number("n/a"))
        self.assertIsNone(probe.parse_number(None))
        self.assertEqual(probe.parse_count("1,234"), 1234)
        self.assertEqual(probe.parse_count(77.0), 77)
        self.assertIsNone(probe.parse_count("many"))


class BotCheckTests(unittest.TestCase):
    def test_fixture_is_bot_check(self):
        self.assertTrue(probe.looks_like_bot_check(fixture("bot_check.html")))
        self.assertEqual(probe.analyze_html(fixture("bot_check.html"))["status"], "bot_check")

    def test_status_codes(self):
        for code in (403, 429, 503):
            self.assertTrue(probe.looks_like_bot_check("<html></html>", code))
        self.assertFalse(probe.looks_like_bot_check("<html><title>Shop</title></html>", 200))

    def test_titles(self):
        for title in ("Just a moment...", "Attention Required! | Cloudflare", "Access Denied", "Captcha check"):
            self.assertTrue(probe.looks_like_bot_check(f"<title>{title}</title><p>x</p>"), title)

    def test_small_body_words_but_large_page_is_fine(self):
        self.assertTrue(probe.looks_like_bot_check("<p>Please solve the captcha</p>"))
        big = "<title>Shop</title><p>captcha is mentioned in a long article</p>" + "x" * 3000
        self.assertFalse(probe.looks_like_bot_check(big))

    def test_normal_fixtures_are_not_bot_checks(self):
        for name in ("product_with_rating.html", "graph.html", "no_jsonld.html"):
            self.assertFalse(probe.looks_like_bot_check(fixture(name)), name)


class RobotsTests(unittest.TestCase):
    TRUSTPILOT_ROBOTS = (200, "User-agent: *\nDisallow: /\n\nUser-agent: Googlebot\nAllow: /\n")

    def test_disallow_all_blocks_without_fetching_page(self):
        url = "https://www.trustpilot.example/review/shop.example"
        prober, calls, _ = make_prober(robots={"www.trustpilot.example": self.TRUSTPILOT_ROBOTS})
        result = prober.probe_url(url)
        self.assertEqual(result["status"], "blocked_by_robots")
        self.assertEqual(calls["pages"], [])
        self.assertEqual(len(calls["robots"]), 1)
        self.assertIn("Disallow: /", result["notes"][0])
        self.assertEqual(result["input"], url)
        self.assertIn("fetched_at", result)

    def test_allowed_path_and_specific_rule(self):
        robots = {"shop.example.test": (200, "User-agent: *\nDisallow: /cart\n")}
        url_ok = "https://shop.example.test/p"
        url_bad = "https://shop.example.test/cart/1"
        prober, calls, _ = make_prober(pages={url_ok: ok_response(fixture("product_with_rating.html"))},
                                       robots=robots)
        self.assertEqual(prober.probe_url(url_ok)["status"], "ok")
        blocked = prober.probe_url(url_bad)
        self.assertEqual(blocked["status"], "blocked_by_robots")
        self.assertIn("Disallow: /cart", blocked["notes"][0])
        self.assertEqual(calls["pages"], [url_ok])
        self.assertEqual(len(calls["robots"]), 1, "robots.txt is cached per host")

    def test_own_user_agent_group_wins(self):
        robots = {"a.test": (200, "User-agent: *\nDisallow: /\n\nUser-agent: purchase-research-jsonld-probe\nAllow: /\n")}
        url = "https://a.test/x"
        prober, _, _ = make_prober(pages={url: ok_response("<p>x</p>", url)}, robots=robots)
        self.assertNotEqual(prober.probe_url(url)["status"], "blocked_by_robots")

    def test_find_matching_rule_wildcard_and_anchor(self):
        text = "User-agent: *\nDisallow: /*/checkout # comment\nAllow: /a$\nDisallow:\n"
        ua = "purchase-research-jsonld-probe/1.0"
        self.assertEqual(probe.find_matching_rule(text, ua, "https://x.test/en/checkout?x=1"),
                         "Disallow: /*/checkout")
        self.assertEqual(probe.find_matching_rule(text, ua, "https://x.test/a"), "Allow: /a$")
        self.assertIsNone(probe.find_matching_rule(text, ua, "https://x.test/a/b"))
        self.assertIsNone(probe.find_matching_rule("", ua, "https://x.test/a"))

    def test_find_matching_rule_specific_group_over_star(self):
        text = ("User-agent: *\nDisallow: /\n\n"
                "User-agent: other\nUser-agent: purchase-research-jsonld-probe\nDisallow: /private\n")
        ua = "purchase-research-jsonld-probe/1.0"
        self.assertEqual(probe.find_matching_rule(text, ua, "https://x.test/private/1"), "Disallow: /private")
        self.assertIsNone(probe.find_matching_rule(text, ua, "https://x.test/public"))

    def test_missing_robots_allows(self):
        url = "https://a.test/x"
        prober, _, _ = make_prober(pages={url: ok_response(fixture("no_jsonld.html"), url)},
                                   robots={"a.test": (404, "")})
        self.assertEqual(prober.probe_url(url)["status"], "no_jsonld")

    def test_robots_403_and_5xx_block(self):
        for code in (403, 500):
            url = "https://a.test/x"
            prober, calls, _ = make_prober(robots={"a.test": (code, "")})
            result = prober.probe_url(url)
            self.assertEqual(result["status"], "blocked_by_robots")
            self.assertEqual(calls["pages"], [])

    def test_unreadable_robots_does_not_fetch(self):
        prober, calls, _ = make_prober(robots={"a.test": probe.FetchError("timeout")})
        result = prober.probe_url("https://a.test/x")
        self.assertEqual(result["status"], "network_error")
        self.assertEqual(calls["pages"], [])


class PoliteFetchTests(unittest.TestCase):
    def test_default_user_agent_is_honest(self):
        self.assertEqual(probe.DEFAULT_USER_AGENT,
                         "purchase-research-jsonld-probe/0.1 (personal research tool)")
        for token in ("Mozilla", "Chrome", "Safari", "Gecko"):
            self.assertNotIn(token, probe.DEFAULT_USER_AGENT)

    def test_403_is_bot_check_without_retry(self):
        url = "https://a.test/x"
        prober, calls, _ = make_prober(pages={url: ok_response("<html></html>", url, 403)})
        result = prober.probe_url(url)
        self.assertEqual(result["status"], "bot_check")
        self.assertEqual(result["http_status"], 403)
        self.assertEqual(result["hint"], probe.BOT_CHECK_HINT)
        self.assertEqual(calls["pages"], [url])

    def test_401_and_500_are_http_error_without_retry(self):
        for code in (401, 404, 500):
            url = "https://a.test/x"
            prober, calls, _ = make_prober(pages={url: ok_response("<html></html>", url, code)})
            result = prober.probe_url(url)
            self.assertEqual(result["status"], "http_error", code)
            self.assertEqual(len(calls["pages"]), 1)

    def test_200_bot_check_page(self):
        url = "https://a.test/x"
        prober, _, _ = make_prober(pages={url: ok_response(fixture("bot_check.html"), url)})
        self.assertEqual(prober.probe_url(url)["status"], "bot_check")

    def test_429_stops_host_for_rest_of_run(self):
        u1, u2, u3 = "https://a.test/1", "https://a.test/2", "https://b.test/3"
        pages = {u1: ok_response("", u1, 429), u2: ok_response("", u2), u3: ok_response(fixture("no_jsonld.html"), u3)}
        prober, calls, _ = make_prober(pages=pages)
        results = list(prober.run([u1, u2, u3]))
        self.assertEqual([r["status"] for r in results], ["bot_check", "skipped_host_stopped", "no_jsonld"])
        self.assertEqual(calls["pages"], [u1, u3])

    def test_max_urls(self):
        urls = [f"https://a.test/{i}" for i in range(4)]
        pages = {u: ok_response(fixture("no_jsonld.html"), u) for u in urls}
        prober, calls, _ = make_prober(pages=pages, max_urls=2)
        results = list(prober.run(urls))
        self.assertEqual([r["status"] for r in results],
                         ["no_jsonld", "no_jsonld", "skipped_max_urls", "skipped_max_urls"])
        self.assertEqual(len(calls["pages"]), 2)

    def test_delay_enforced_per_host_and_minimum(self):
        u1, u2, u3 = "https://a.test/1", "https://a.test/2", "https://b.test/3"
        pages = {u: ok_response(fixture("no_jsonld.html"), u) for u in (u1, u2, u3)}
        prober, _, fake = make_prober(pages=pages, delay=0.2)
        self.assertEqual(prober.delay, 1.0, "delay below 1 is raised to 1")
        list(prober.run([u1, u2, u3]))
        self.assertTrue(fake.sleeps, "a pause happened between requests to the same host")
        self.assertTrue(all(s >= 0.99 for s in fake.sleeps))
        self.assertEqual(len(fake.sleeps), 3, "page waits after robots on each host, and between same-host pages")

    def test_cross_host_redirect_flagged(self):
        url = "https://a.test/x"
        resp = ok_response(fixture("no_jsonld.html"), "https://other.example/y")
        prober, _, _ = make_prober(pages={url: resp})
        result = prober.probe_url(url)
        self.assertTrue(result["cross_host_redirect"])
        self.assertEqual(result["final_url"], "https://other.example/y")

    def test_cross_host_redirect_refused_by_fetcher(self):
        url = "https://a.test/x"
        prober, _, _ = make_prober(pages={url: probe.CrossHostRedirect("https://other.example/y", 301)})
        result = prober.probe_url(url)
        self.assertTrue(result["cross_host_redirect"])
        self.assertEqual(result["status"], "http_error")

    def test_network_error(self):
        url = "https://a.test/x"
        prober, _, _ = make_prober(pages={url: probe.FetchError("timed out")})
        self.assertEqual(prober.probe_url(url)["status"], "network_error")

    def test_registrable_host(self):
        self.assertEqual(probe.registrable_host("www.example.com"), "example.com")
        self.assertEqual(probe.registrable_host("shop.example.co.uk"), "example.co.uk")


class OfflineAndCliTests(unittest.TestCase):
    def run_main(self, argv, stdin_bytes=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = probe.main(argv)
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_offline_file(self):
        path = os.path.join(HERE, "fixtures", "organization_with_rating.html")
        code, out, _ = self.run_main(["--html", path, "--source-url", "https://reviews.example.test/review/shop"])
        self.assertEqual(code, 0)
        result = json.loads(out.strip())
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["final_url"], "https://reviews.example.test/review/shop")
        self.assertIn("offline", result["notes"])
        self.assertEqual(result["ratings"][0]["rating_value"], 3.9)
        self.assertTrue(result["fetched_at"].endswith("Z"))

    def test_offline_bot_check_file_exits_1(self):
        path = os.path.join(HERE, "fixtures", "bot_check.html")
        code, out, _ = self.run_main(["--html", path])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["status"], "bot_check")
        self.assertIsNone(json.loads(out)["final_url"])

    def test_offline_no_jsonld_exits_0(self):
        path = os.path.join(HERE, "fixtures", "no_jsonld.html")
        self.assertEqual(self.run_main(["--html", path])[0], 0)

    def test_usage_errors_exit_2(self):
        self.assertEqual(self.run_main([])[0], 2)
        self.assertEqual(self.run_main(["--html", "x.html", "https://a.test/"])[0], 2)
        self.assertEqual(self.run_main(["ftp://a.test/"])[0], 2)
        self.assertEqual(self.run_main(["--source-url", "https://a.test/", "https://a.test/"])[0], 2)

    def test_missing_file_is_usage_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_main(["--html", os.path.join(tmp, "nope.html")])[0], 2)

    def test_exit_code_rules(self):
        mk = lambda s: {"status": s}
        self.assertEqual(probe.exit_code_for([mk("ok"), mk("no_jsonld"), mk("blocked_by_robots"),
                                              mk("skipped_max_urls")]), 0)
        self.assertEqual(probe.exit_code_for([mk("ok"), mk("network_error")]), 1)
        self.assertEqual(probe.exit_code_for([mk("http_error")]), 1)

    def test_stdin_offline(self):
        result = probe.probe_offline("-", None, stdin=io.BytesIO(fixture("graph.html").encode("utf-8")))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["input"], "-")


if __name__ == "__main__":
    unittest.main()
