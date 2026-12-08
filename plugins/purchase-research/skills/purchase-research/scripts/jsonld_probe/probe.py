#!/usr/bin/env python3
"""jsonld_probe: a small, polite extractor of schema.org JSON-LD.

Reads <script type="application/ld+json"> blocks from a page and normalizes
AggregateRating, Product/Offer and Organization data. Python standard library
only (3.10+).

Politeness rules are built in and are not switches:
  * honest User-Agent (never a browser string by default),
  * robots.txt is read before the first request to a host and obeyed,
  * at least 1 second (default 2) between requests to the same host,
  * no retries on 401/403/429/5xx, no proxies, no cookies, no JavaScript,
  * a bot-check page ends the request with status "bot_check".

Use --html FILE to parse a page that the user saved from their own browser.
"""

from __future__ import annotations

import argparse
import datetime as dt
import http.client
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser

VERSION = "0.1"
DEFAULT_USER_AGENT = "purchase-research-jsonld-probe/0.1 (personal research tool)"
BOT_CHECK_HINT = "open the page in a normal browser, then save it and use --html"
MAX_BODY_BYTES = 3 * 1024 * 1024
PAGE_TIMEOUT = 20.0
ROBOTS_TIMEOUT = 10.0
MIN_DELAY = 1.0
DEFAULT_DELAY = 2.0
DEFAULT_MAX_URLS = 20

BOT_WORDS = ("verifying", "just a moment", "attention required", "access denied", "captcha")
BOT_STATUS_CODES = (403, 429, 503)
SMALL_BODY_BYTES = 2000

# Statuses that make the exit code 1. Everything else (ok, no_jsonld,
# blocked_by_robots, skipped_*) is a success or a documented skip.
FAIL_STATUSES = frozenset({"http_error", "network_error", "bot_check", "parse_error"})

ORG_TYPES = frozenset({
    "Organization", "Corporation", "LocalBusiness", "Store", "OnlineStore",
    "OnlineBusiness", "NGO", "ElectronicsStore", "HomeAndConstructionBusiness",
})
OFFER_TYPES = frozenset({"Offer", "AggregateOffer"})
GTIN_KEYS = ("gtin", "gtin13", "gtin14", "gtin12", "gtin8")
MAX_DEPTH = 40


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def utc_now_iso(now: dt.datetime | None = None) -> str:
    now = now or dt.datetime.now(dt.timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%SZ")


def registrable_host(host: str) -> str:
    """Crude registrable-domain guess: last two labels (three for co.uk style)."""
    host = (host or "").lower().rstrip(".")
    labels = host.split(".")
    if len(labels) <= 2:
        return host
    if len(labels[-1]) == 2 and labels[-2] in ("co", "com", "org", "net", "gov", "ac"):
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def _clean_number_text(text: str) -> str:
    return "".join(ch for ch in text if ch in "0123456789.,-")


def parse_number(value) -> float | None:
    """Parse a JSON-LD number that may be a string such as '1 299,00' or '4.5'."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None
    s = _clean_number_text(value)
    if not s or not any(ch.isdigit() for ch in s):
        return None
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        after = len(s) - s.rfind(",") - 1
        if s.count(",") == 1 and after in (1, 2):
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def parse_count(value) -> int | None:
    """Parse an integer count; '1,234' and '1.234' are read as thousands."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(round(value))
    if not isinstance(value, str):
        return None
    s = _clean_number_text(value)
    if not s or not any(ch.isdigit() for ch in s):
        return None
    for sep in (",", "."):
        if sep in s:
            tail = s.rsplit(sep, 1)[1]
            if len(tail) == 3 or s.count(sep) > 1:
                s = s.replace(sep, "")
    number = parse_number(s)
    return None if number is None else int(round(number))


def type_names(node) -> list[str]:
    raw = node.get("@type") if isinstance(node, dict) else None
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else [raw]
    out = []
    for item in items:
        if isinstance(item, str) and item:
            out.append(item.rsplit("/", 1)[-1].rsplit(":", 1)[-1])
    return out


def name_of(value) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, dict):
        return name_of(value.get("name"))
    if isinstance(value, list):
        for item in value:
            found = name_of(item)
            if found:
                return found
    return None


def text_of(value) -> str | None:
    if value is None or isinstance(value, (dict, list, bool)):
        return None
    text = str(value).strip()
    return text or None


def short_availability(value) -> str | None:
    if isinstance(value, list):
        value = value[0] if value else None
    text = text_of(value)
    if text is None:
        return None
    return text.rsplit("/", 1)[-1]


# ---------------------------------------------------------------------------
# HTML collection
# ---------------------------------------------------------------------------

class _Collector(HTMLParser):
    """Collects application/ld+json script bodies and the page title."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self.title = ""
        self._buf: list[str] | None = None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            kind = ""
            for key, val in attrs:
                if key == "type" and val:
                    kind = val.strip().lower()
            if kind.split(";")[0].strip() == "application/ld+json":
                self._buf = []
        elif tag == "title" and not self.title:
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "script" and self._buf is not None:
            self.blocks.append("".join(self._buf))
            self._buf = None
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._buf is not None:
            self._buf.append(data)
        elif self._in_title:
            self.title += data

    def finish(self) -> None:
        if self._buf is not None:
            self.blocks.append("".join(self._buf))
            self._buf = None


def collect_html(html: str) -> tuple[list[str], str]:
    parser = _Collector()
    parser.feed(html)
    parser.close()
    parser.finish()
    return parser.blocks, parser.title.strip()


def looks_like_bot_check(html: str, http_status: int | None = None, title: str | None = None) -> bool:
    """True when the response is, or looks like, a bot-check interstitial."""
    if http_status in BOT_STATUS_CODES:
        return True
    if title is None:
        title = collect_html(html)[1]
    low_title = title.lower()
    if any(word in low_title for word in BOT_WORDS):
        return True
    if len(html.encode("utf-8", "replace")) < SMALL_BODY_BYTES:
        low = html.lower()
        if any(word in low for word in BOT_WORDS):
            return True
    return False


# ---------------------------------------------------------------------------
# JSON-LD normalization
# ---------------------------------------------------------------------------

def _walk(node, parent, visit, key=None, depth=0):
    """Visit every typed dict. `parent` is the nearest typed non-offer ancestor."""
    if depth > MAX_DEPTH:
        return
    if isinstance(node, list):
        for item in node:
            _walk(item, parent, visit, key, depth + 1)
        return
    if not isinstance(node, dict):
        return
    if "@type" not in node:
        if key == "aggregateRating":
            node = dict(node, **{"@type": "AggregateRating"})
        elif key == "offers":
            node = dict(node, **{"@type": "Offer"})
    types = type_names(node)
    new_parent = parent
    if types:
        visit(node, parent)
        if not (set(types) & OFFER_TYPES):
            new_parent = node
    for child_key, child in node.items():
        if child_key in ("@context", "@type", "@id"):
            continue
        if isinstance(child, (dict, list)):
            _walk(child, new_parent, visit, child_key, depth + 1)


def _first_dict(value):
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                return item
        return None
    return value if isinstance(value, dict) else None


def _rating_entry(node, parent):
    item = parent
    if item is None:
        reviewed = _first_dict(node.get("itemReviewed"))
        item = reviewed
    item_types = type_names(item) if item else []
    count = node.get("reviewCount")
    if count is None:
        count = node.get("ratingCount")
    return {
        "item_type": item_types[0] if item_types else None,
        "item_name": name_of(item.get("name")) if item else None,
        "rating_value": parse_number(node.get("ratingValue")),
        "review_count": parse_count(count),
        "best": parse_number(node.get("bestRating")),
        "worst": parse_number(node.get("worstRating")),
        "source_node_type": "AggregateRating",
    }


def _offer_entry(node, parent):
    types = type_names(node)
    is_aggregate = "AggregateOffer" in types
    spec = _first_dict(node.get("priceSpecification")) or {}
    price_raw = node.get("lowPrice") if is_aggregate else None
    if price_raw is None:
        price_raw = node.get("price")
    if price_raw is None:
        price_raw = spec.get("price")
    currency = node.get("priceCurrency") or spec.get("priceCurrency")
    product = parent or {}
    gtin = None
    for source in (node, product):
        for gkey in GTIN_KEYS:
            if text_of(source.get(gkey)):
                gtin = text_of(source.get(gkey))
                break
        if gtin:
            break
    item_offered = _first_dict(node.get("itemOffered")) or {}
    return {
        "product_name": name_of(product.get("name")) or name_of(item_offered.get("name")),
        "brand": name_of(product.get("brand")),
        "sku": text_of(node.get("sku")) or text_of(product.get("sku")),
        "gtin": gtin,
        "price": text_of(price_raw),
        "price_number": parse_number(price_raw),
        "currency": text_of(currency),
        "availability": short_availability(node.get("availability")),
        "url": text_of(node.get("url")),
        "seller": name_of(node.get("seller")),
        "price_valid_until": text_of(node.get("priceValidUntil")),
        "offer_type": "AggregateOffer" if is_aggregate else "Offer",
        "high_price": text_of(node.get("highPrice")) if is_aggregate else None,
        "offer_count": parse_count(node.get("offerCount")) if is_aggregate else None,
    }


def _org_entry(node):
    same_as = node.get("sameAs")
    if isinstance(same_as, str):
        same_as = [same_as]
    elif not isinstance(same_as, list):
        same_as = []
    return {
        "name": name_of(node.get("name")),
        "url": text_of(node.get("url")),
        "same_as": [s for s in same_as if isinstance(s, str)],
    }


def strip_trailing_commas(text: str) -> str:
    """Drop commas that directly precede a closing bracket or brace (outside strings)."""
    out: list[str] = []
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch in "}]":
            idx = len(out) - 1
            while idx >= 0 and out[idx].isspace():
                idx -= 1
            if idx >= 0 and out[idx] == ",":
                del out[idx]
        out.append(ch)
    return "".join(out)


def parse_jsonld_blocks(blocks: list[str]) -> dict:
    """Parse raw JSON-LD strings into the normalized structure."""
    ratings: list[dict] = []
    offers: list[dict] = []
    orgs: list[dict] = []
    raw_types: set[str] = set()
    errors: list[str] = []
    parsed_ok = 0

    def add_unique(target: list, entry: dict) -> None:
        if entry not in target:
            target.append(entry)

    def visit(node, parent):
        types = type_names(node)
        raw_types.update(types)
        tset = set(types)
        if "AggregateRating" in tset:
            add_unique(ratings, _rating_entry(node, parent))
        if tset & OFFER_TYPES:
            add_unique(offers, _offer_entry(node, parent))
        if tset & ORG_TYPES:
            entry = _org_entry(node)
            if entry["name"] or entry["url"]:
                add_unique(orgs, entry)

    for index, block in enumerate(blocks, start=1):
        text = block.strip().lstrip("﻿")
        if not text:
            errors.append(f"JSON-LD block {index}: empty")
            continue
        try:
            data = json.loads(text, strict=False)
        except ValueError as exc:
            try:
                data = json.loads(strip_trailing_commas(text), strict=False)
                errors.append(f"JSON-LD block {index}: repaired trailing commas")
            except ValueError:
                errors.append(f"JSON-LD block {index}: invalid JSON ({exc})")
                continue
        parsed_ok += 1
        _walk(data, None, visit)

    return {
        "blocks_found": len(blocks),
        "blocks_parsed": parsed_ok,
        "ratings": ratings,
        "offers": offers,
        "organizations": orgs,
        "raw_types": sorted(raw_types),
        "errors": errors,
    }


def analyze_html(html: str, http_status: int | None = None) -> dict:
    """Content-based analysis. Returns status, hint, data lists and notes."""
    blocks, title = collect_html(html)
    if looks_like_bot_check(html, http_status, title):
        return {"status": "bot_check", "hint": BOT_CHECK_HINT, "ratings": [], "offers": [],
                "organizations": [], "raw_types": [], "notes": [f"page title: {title}"] if title else []}
    parsed = parse_jsonld_blocks(blocks)
    notes = list(parsed["errors"])
    if not blocks:
        status, hint = "no_jsonld", None
        notes.append("no application/ld+json block found")
    elif parsed["blocks_parsed"] == 0:
        status, hint = "parse_error", "every JSON-LD block was invalid JSON"
    else:
        status, hint = "ok", None
        if not (parsed["ratings"] or parsed["offers"] or parsed["organizations"]):
            notes.append("JSON-LD present but no rating, offer or organization node found")
    return {"status": status, "hint": hint, "ratings": parsed["ratings"], "offers": parsed["offers"],
            "organizations": parsed["organizations"], "raw_types": parsed["raw_types"], "notes": notes}


def build_result(input_value, *, final_url=None, fetched_at=None, http_status=None, status,
                 hint=None, ratings=None, offers=None, organizations=None, raw_types=None,
                 notes=None, cross_host_redirect=False) -> dict:
    return {
        "input": input_value,
        "final_url": final_url,
        "fetched_at": fetched_at or utc_now_iso(),
        "http_status": http_status,
        "status": status,
        "hint": hint,
        "cross_host_redirect": cross_host_redirect,
        "ratings": ratings or [],
        "offers": offers or [],
        "organizations": organizations or [],
        "raw_types": raw_types or [],
        "notes": notes or [],
    }


# ---------------------------------------------------------------------------
# Polite network layer
# ---------------------------------------------------------------------------

class FetchError(Exception):
    """Network-level failure (DNS, timeout, TLS, connection reset)."""


class CrossHostRedirect(Exception):
    def __init__(self, target: str, code: int):
        super().__init__(target)
        self.target = target
        self.code = code


class RobotsBlockedRedirect(Exception):
    def __init__(self, target: str, rule: str):
        super().__init__(target)
        self.target = target
        self.rule = rule


class Response:
    def __init__(self, status, final_url, body, content_type="", truncated=False):
        self.status = status
        self.final_url = final_url
        self.body = body
        self.content_type = content_type
        self.truncated = truncated


class RobotsDecision:
    def __init__(self, allowed: bool, rule: str | None = None, error: str | None = None):
        self.allowed = allowed
        self.rule = rule
        self.error = error


class _Guard(urllib.request.HTTPRedirectHandler):
    """Refuses redirects to another registrable host or to a robots-disallowed path."""

    def __init__(self, prober: "Prober", origin_url: str):
        super().__init__()
        self.prober = prober
        self.origin_host = registrable_host(urllib.parse.urlsplit(origin_url).hostname or "")

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = registrable_host(urllib.parse.urlsplit(newurl).hostname or "")
        if host != self.origin_host:
            raise CrossHostRedirect(newurl, code)
        decision = self.prober.robots_decision(newurl)
        if decision.error or not decision.allowed:
            raise RobotsBlockedRedirect(newurl, decision.rule or decision.error or "unknown")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Prober:
    """Runs probes. `fetcher` and `robots_fetcher` can be injected for tests.

    fetcher(url) -> Response; raises FetchError, CrossHostRedirect, RobotsBlockedRedirect.
    robots_fetcher(url) -> (http_status, text); raises FetchError.
    """

    def __init__(self, user_agent=DEFAULT_USER_AGENT, lang="fr", delay=DEFAULT_DELAY,
                 max_urls=DEFAULT_MAX_URLS, timeout=PAGE_TIMEOUT, fetcher=None,
                 robots_fetcher=None, sleep=time.sleep, clock=time.monotonic, log=None):
        self.user_agent = user_agent
        self.lang = lang
        self.delay = max(MIN_DELAY, float(delay))
        self.max_urls = max_urls
        self.timeout = timeout
        self._fetcher = fetcher
        self._robots_fetcher = robots_fetcher
        self._sleep = sleep
        self._clock = clock
        self._log = log or (lambda message: None)
        self._last_request: dict[str, float] = {}
        self._robots: dict[str, tuple[urllib.robotparser.RobotFileParser | None, RobotsDecision | None]] = {}
        self._stopped_hosts: set[str] = set()

    # -- throttling ---------------------------------------------------------

    def _throttle(self, host: str) -> None:
        last = self._last_request.get(host)
        if last is not None:
            wait = self.delay - (self._clock() - last)
            if wait > 0:
                self._sleep(wait)
        self._last_request[host] = self._clock()

    # -- low-level HTTP -----------------------------------------------------

    def _headers(self) -> dict:
        return {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
            "Accept-Language": self.lang,
        }

    def _http_get(self, url: str, timeout: float, guard: bool) -> Response:
        handlers = [urllib.request.ProxyHandler({})]  # no proxies; no cookie handler either
        if guard:
            handlers.append(_Guard(self, url))
        opener = urllib.request.build_opener(*handlers)
        request = urllib.request.Request(url, headers=self._headers(), method="GET")
        try:
            resp = opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            try:
                body = exc.read(MAX_BODY_BYTES + 1)
            except Exception:
                body = b""
            return self._wrap(exc.code, exc.geturl() or url, body, exc.headers)
        except (CrossHostRedirect, RobotsBlockedRedirect):
            raise
        except (urllib.error.URLError, socket.timeout, TimeoutError, OSError,
                http.client.HTTPException, ValueError) as exc:
            reason = getattr(exc, "reason", None) or exc
            raise FetchError(f"{type(exc).__name__}: {reason}") from None
        with resp:
            try:
                body = resp.read(MAX_BODY_BYTES + 1)
            except (socket.timeout, TimeoutError, OSError, http.client.HTTPException) as exc:
                raise FetchError(f"{type(exc).__name__}: {exc}") from None
            return self._wrap(resp.status, resp.geturl() or url, body, resp.headers)

    @staticmethod
    def _wrap(status, final_url, body, headers) -> Response:
        truncated = len(body) > MAX_BODY_BYTES
        if truncated:
            body = body[:MAX_BODY_BYTES]
        ctype = headers.get("Content-Type", "") if headers is not None else ""
        charset = None
        if headers is not None:
            try:
                charset = headers.get_content_charset()
            except Exception:
                charset = None
        Response_ = Response(status, final_url, body, ctype, truncated)
        Response_.charset = charset
        return Response_

    def _fetch_page(self, url: str) -> Response:
        if self._fetcher is not None:
            return self._fetcher(url)
        return self._http_get(url, self.timeout, guard=True)

    def _fetch_robots(self, url: str):
        if self._robots_fetcher is not None:
            return self._robots_fetcher(url)
        resp = self._http_get(url, ROBOTS_TIMEOUT, guard=False)
        return resp.status, decode_body(resp)

    # -- robots -------------------------------------------------------------

    def robots_decision(self, url: str) -> RobotsDecision:
        parts = urllib.parse.urlsplit(url)
        host = (parts.hostname or "").lower()
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self._robots:
            self._robots[origin] = self._load_robots(origin, host)
        parser, failure = self._robots[origin]
        if failure is not None:
            return failure
        allowed = parser.can_fetch(self.user_agent, url)
        if allowed:
            return RobotsDecision(True)
        return RobotsDecision(False, rule=find_matching_rule(getattr(parser, "probe_text", ""), self.user_agent, url))

    def _load_robots(self, origin: str, host: str):
        robots_url = origin + "/robots.txt"
        self._throttle(host)
        try:
            status, text = self._fetch_robots(robots_url)
        except FetchError as exc:
            return None, RobotsDecision(False, error=f"robots.txt could not be read ({exc})")
        parser = urllib.robotparser.RobotFileParser()
        parser.probe_text = ""  # raw robots.txt text, used only to name the matching rule
        if status in (401, 403):
            return None, RobotsDecision(False, rule=f"robots.txt returned HTTP {status} (treated as disallow all)")
        if status >= 500:
            return None, RobotsDecision(False, rule=f"robots.txt returned HTTP {status} (treated as disallow all)")
        if 400 <= status < 500:
            parser.parse([])  # no robots.txt: nothing is disallowed
        else:
            parser.probe_text = text
            parser.parse(text.splitlines())
        return parser, None

    # -- one URL ------------------------------------------------------------

    def probe_url(self, url: str) -> dict:
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        if host in self._stopped_hosts:
            return build_result(url, status="skipped_host_stopped",
                                hint="host answered HTTP 429 earlier in this run; not requested again",
                                notes=["run stopped for this host after HTTP 429"])
        decision = self.robots_decision(url)
        if decision.error:
            return build_result(url, status="network_error", hint=decision.error + "; page not requested",
                                notes=[decision.error])
        if not decision.allowed:
            rule = decision.rule or "(matching rule not identified)"
            return build_result(url, status="blocked_by_robots",
                                hint=f"robots.txt disallows this URL for {self.user_agent}; not fetched. "
                                     f"{BOT_CHECK_HINT}",
                                notes=[f"robots rule: {rule}"])
        self._throttle(host)
        try:
            resp = self._fetch_page(url)
        except CrossHostRedirect as exc:
            return build_result(url, final_url=exc.target, http_status=exc.code, status="http_error",
                                cross_host_redirect=True,
                                hint="redirect to another host was not followed; run the probe on final_url "
                                     "so that its robots.txt is checked",
                                notes=[f"redirect target: {exc.target}"])
        except RobotsBlockedRedirect as exc:
            return build_result(url, final_url=exc.target, status="blocked_by_robots",
                                hint="a redirect target is disallowed by robots.txt; not fetched",
                                notes=[f"robots rule: {exc.rule}", f"redirect target: {exc.target}"])
        except FetchError as exc:
            return build_result(url, status="network_error", hint="no retry made", notes=[str(exc)])
        return self._interpret(url, host, resp)

    def _interpret(self, url: str, host: str, resp: Response) -> dict:
        notes = []
        cross = registrable_host(urllib.parse.urlsplit(resp.final_url).hostname or "") != \
            registrable_host(host)
        if cross:
            notes.append(f"cross-host redirect: {url} -> {resp.final_url}")
        if resp.truncated:
            notes.append("body truncated at 3 MB")
        common = dict(final_url=resp.final_url, http_status=resp.status, cross_host_redirect=cross)
        html = decode_body(resp)
        if resp.status == 429:
            self._stopped_hosts.add(host)
            notes.append("HTTP 429: no retry, further URLs for this host are skipped")
        if resp.status in BOT_STATUS_CODES or (resp.status < 400 and looks_like_bot_check(html, resp.status)):
            return build_result(url, status="bot_check", hint=BOT_CHECK_HINT, notes=notes, **common)
        if resp.status >= 400 or resp.status < 200:
            return build_result(url, status="http_error", hint=f"HTTP {resp.status}; not retried",
                                notes=notes, **common)
        analysis = analyze_html(html, resp.status)
        return build_result(url, status=analysis["status"], hint=analysis["hint"],
                            ratings=analysis["ratings"], offers=analysis["offers"],
                            organizations=analysis["organizations"], raw_types=analysis["raw_types"],
                            notes=notes + analysis["notes"], **common)

    # -- many URLs ----------------------------------------------------------

    def run(self, urls: list[str]):
        """Yield one result per URL, in order."""
        for index, url in enumerate(urls):
            if index >= self.max_urls:
                yield build_result(url, status="skipped_max_urls",
                                   hint=f"more than {self.max_urls} URLs; raise --max-urls to process it",
                                   notes=["not requested"])
                continue
            yield self.probe_url(url)


def decode_body(resp: Response) -> str:
    charset = getattr(resp, "charset", None) or "utf-8"
    try:
        return resp.body.decode(charset, errors="replace")
    except LookupError:
        return resp.body.decode("utf-8", errors="replace")


def _robots_groups(text: str) -> list[tuple[list[str], list[tuple[bool, str]]]]:
    """Split robots.txt text into (agents, [(is_allow, path), ...]) groups."""
    groups: list[tuple[list[str], list[tuple[bool, str]]]] = []
    agents: list[str] = []
    rules: list[tuple[bool, str]] = []
    in_rules = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, _, value = line.partition(":")
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if in_rules:
                groups.append((agents, rules))
                agents, rules, in_rules = [], [], False
            agents.append(value.lower())
        elif field in ("allow", "disallow") and agents:
            in_rules = True
            rules.append((field == "allow", value))
    if agents:
        groups.append((agents, rules))
    return groups


def _robots_path_matches(pattern: str, target: str) -> bool:
    """Prefix match with '*' wildcard and trailing '$' end anchor."""
    if not pattern:
        return False
    anchored = pattern.endswith("$")
    if anchored:
        pattern = pattern[:-1]
    regex = ".*".join(re.escape(piece) for piece in pattern.split("*"))
    return re.match(regex + ("$" if anchored else ""), target) is not None


def find_matching_rule(text: str, user_agent: str, url: str) -> str | None:
    """Best-effort lookup of the robots.txt line that decided the outcome.

    Scans the raw robots.txt text instead of relying on private urllib.robotparser internals.
    """
    parts = urllib.parse.urlsplit(url)
    target = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    token = user_agent.split("/", 1)[0].strip().lower()
    groups = _robots_groups(text or "")
    chosen = next((g for g in groups if any(a != "*" and a and a in token for a in g[0])), None)
    if chosen is None:
        chosen = next((g for g in groups if "*" in g[0]), None)
    if chosen is None:
        return None
    for is_allow, path in chosen[1]:
        if _robots_path_matches(path, target):
            return f"{'Allow' if is_allow else 'Disallow'}: {path}"
    return None


# ---------------------------------------------------------------------------
# Offline mode and CLI
# ---------------------------------------------------------------------------

def probe_offline(path: str, source_url: str | None, stdin=None) -> dict:
    notes = ["offline"]
    if path == "-":
        stream = stdin if stdin is not None else sys.stdin.buffer
        raw = stream.read()
        fetched_at = utc_now_iso()
    else:
        with open(path, "rb") as handle:
            raw = handle.read()
        mtime = dt.datetime.fromtimestamp(os.path.getmtime(path), dt.timezone.utc)
        fetched_at = utc_now_iso(mtime)
    if isinstance(raw, str):
        html = raw
    else:
        html = raw.decode("utf-8", errors="replace")
    analysis = analyze_html(html, None)
    return build_result(path, final_url=source_url, fetched_at=fetched_at, status=analysis["status"],
                        hint=analysis["hint"], ratings=analysis["ratings"], offers=analysis["offers"],
                        organizations=analysis["organizations"], raw_types=analysis["raw_types"],
                        notes=notes + analysis["notes"])


def exit_code_for(results: list[dict]) -> int:
    return 1 if any(r["status"] in FAIL_STATUSES for r in results) else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="probe.py",
        description="Polite extractor of schema.org JSON-LD (ratings, offers, organizations). "
                    "Prints one JSON object per input on stdout.",
        epilog="Exit codes: 0 ok or documented skip, 1 any http_error, network_error, bot_check or "
               "parse_error, 2 usage error.",
    )
    parser.add_argument("urls", nargs="*", metavar="URL", help="http(s) URLs to probe")
    parser.add_argument("--html", metavar="FILE", help="parse a saved HTML file offline ('-' for stdin)")
    parser.add_argument("--source-url", metavar="URL", help="with --html: the page's original URL")
    parser.add_argument("--user-agent", default=DEFAULT_USER_AGENT,
                        help="override the honest default; never use a browser string")
    parser.add_argument("--lang", default="fr", help="Accept-Language value (default fr)")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY,
                        help="seconds between requests to one host (default 2, minimum enforced 1)")
    parser.add_argument("--max-urls", type=int, default=DEFAULT_MAX_URLS,
                        help="maximum URLs per run (default 20)")
    parser.add_argument("--timeout", type=float, default=PAGE_TIMEOUT, help="page timeout in seconds (default 20)")
    return parser


def main(argv=None, **prober_kwargs) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.html is not None and args.urls:
        parser.error("give either URLs or --html FILE, not both")
    if args.html is None and not args.urls:
        parser.error("give at least one URL, or --html FILE")
    if args.source_url and args.html is None:
        parser.error("--source-url only makes sense with --html")
    if args.max_urls < 1:
        parser.error("--max-urls must be at least 1")
    for url in args.urls:
        parts = urllib.parse.urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            parser.error(f"not an http(s) URL: {url}")
    if args.delay < MIN_DELAY:
        print(f"note: --delay raised to the enforced minimum of {MIN_DELAY:g} s", file=sys.stderr)

    results: list[dict] = []

    def emit(result: dict) -> None:
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
        extra = result["notes"][0] if result["notes"] else ""
        print(f"[{result['status']}] {result['input']} {extra}".rstrip(), file=sys.stderr, flush=True)
        if result["hint"]:
            print(f"  hint: {result['hint']}", file=sys.stderr, flush=True)

    if args.html is not None:
        try:
            emit(probe_offline(args.html, args.source_url))
        except OSError as exc:
            print(f"error: cannot read {args.html}: {exc}", file=sys.stderr)
            return 2
    else:
        prober = Prober(user_agent=args.user_agent, lang=args.lang, delay=args.delay,
                        max_urls=args.max_urls, timeout=args.timeout, **prober_kwargs)
        for result in prober.run(args.urls):
            emit(result)
    return exit_code_for(results)


if __name__ == "__main__":
    sys.exit(main())
