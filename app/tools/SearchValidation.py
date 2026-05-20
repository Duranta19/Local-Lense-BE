from duckduckgo_search import DDGS
from rapidfuzz import fuzz
import re


SUSPICIOUS_KEYWORDS = [
    "escort",
    "dating",
    "massage girl",
    "call girl",
    "adult",
]


def search_place_evidence(place, city_name):
    title = place["title"]
    category = place["category"]
    location = place.get("location") or ""

    queries = [
        f'"{title}" {city_name}',
        f'"{title}" {category} {city_name}',
        f'"{title}" address',
    ]

    collected_results = []

    with DDGS() as ddgs:
        for q in queries:
            results = ddgs.text(q, max_results=5)

            for r in results:
                collected_results.append({
                    "title": r.get("title", ""),
                    "href": r.get("href", ""),
                    "body": r.get("body", ""),
                })

    combined_text = " ".join(
        [
            r["title"] + " " + r["body"]
            for r in collected_results
        ]
    ).lower()

    # NAME MATCH
    name_found = any(
        fuzz.token_sort_ratio(
            title.lower(),
            r["title"].lower()
        ) > 40
        for r in collected_results
    )

    # WEBSITE FOUND
    website_found = any(
        "facebook.com" not in r["href"]
        for r in collected_results
    )

    # ADDRESS SIMILARITY
    address_score = max(
        [
            fuzz.partial_ratio(
                location.lower(),
                (r["title"] + " " + r["body"]).lower()
            )
            for r in collected_results
        ] + [0]
    ) / 100

    # CATEGORY MATCH
    category_match = category.lower() in combined_text

    # MULTIPLE MENTIONS
    domains = set()

    for r in collected_results:
        m = re.search(r"https?://([^/]+)", r["href"])
        if m:
            domains.add(m.group(1))

    multiple_mentions = len(domains) >= 3

    # SUSPICIOUS
    suspicious = any(
        k in combined_text
        for k in SUSPICIOUS_KEYWORDS
    )

    no_web_presence = len(collected_results) == 0

    return {
        "place_id": place["id"],
        "search_evidence": {
            "name_found": name_found,
            "website_found": website_found,
            "address_match_score": address_score,
            "category_match": category_match,
            "multiple_mentions": multiple_mentions,
            "no_web_presence": no_web_presence,
            "suspicious": suspicious,
            # "sources": collected_results[:10],
        }
    }