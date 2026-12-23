
import feedparser
import json
import re
from pathlib import Path


# 1. Scan a single RSS feed
def scan_rss_feed(feed_url):
    deals = []

    try:
        feed = feedparser.parse(feed_url)

        if feed.bozo and not feed.entries:
            print(f"Error reading feed: {feed_url}")
            return deals

        for entry in feed.entries:
            deal = {
                "title": entry.get("title", ""),
                "description": entry.get("summary", ""),
                "link": entry.get("link", ""),
                "published": entry.get("published", "")
            }

            deals.append(deal)

    except Exception as e:
        print(f"Error scanning {feed_url}: {e}")

    return deals


# 2. Scan multiple RSS feeds
def scan_multiple_feeds(feed_urls):
    all_deals = []

    for feed_url in feed_urls:
        print(f"Scanning feed: {feed_url}")

        deals = scan_rss_feed(feed_url)
        all_deals.extend(deals)

    return all_deals


# 3. Remove duplicate deals
def remove_duplicates(deals):
    unique_deals = []
    seen_links = set()

    for deal in deals:
        link = deal.get("link", "")

        if link and link not in seen_links:
            seen_links.add(link)
            unique_deals.append(deal)

    return unique_deals


# 4. Filter deals using product-related keywords
def filter_product_deals(deals):
    keywords = [
        "discount",
        "price drop",
        "price cut",
        "deal",
        "sale",
        "offer",
        "save",
        "off selected",
        "off select",
        "clearance",
        "coupon",
        "promo code",
        "limited time",
        "cheap",
        "reduced price"
    ]

    product_deals = []

    for deal in deals:
        title = deal.get("title", "").lower()
        description = deal.get("description", "").lower()

        text = title + " " + description

        if any(keyword in text for keyword in keywords):
            product_deals.append(deal)

    return product_deals


# 5. Remove irrelevant deals
def remove_irrelevant_deals(deals):
    irrelevant_keywords = [
        "biological",
        "medical research",
        "politics",
        "lawsuit",
        "movie trailer",
        "company shutdown",
        "ai discoveries"
    ]

    filtered_deals = []

    for deal in deals:
        title = deal.get("title", "").lower()
        description = deal.get("description", "").lower()

        text = title + " " + description

        if not any(keyword in text for keyword in irrelevant_keywords):
            filtered_deals.append(deal)

    return filtered_deals


# 6. Extract structured product information from deal titles
def extract_product_info(deal):
    title = deal.get("title", "")

    # Extract advertised price
    price_match = re.search(
        r"\$\s?([\d,]+(?:\.\d{1,2})?)",
        title
    )

    price = None

    if price_match:
        price = float(price_match.group(1).replace(",", ""))

    # Extract RAM information
    ram_match = re.search(
        r"\b\d+\s?GB\s?RAM\b|\b\d+\s?GB\b",
        title,
        re.IGNORECASE
    )

    # Extract storage information
    storage_match = re.search(
        r"\b\d+\s?(?:GB|TB)\s?(?:SSD|HDD|Storage)\b",
        title,
        re.IGNORECASE
    )

    return {
        "title": title,
        "description": deal.get("description", ""),
        "link": deal.get("link", ""),
        "published": deal.get("published", ""),
        "price": price,
        "ram": ram_match.group(0) if ram_match else None,
        "storage": storage_match.group(0) if storage_match else None
    }


# 7. Save scanned deals as JSON
def save_deals(deals):
    project_root = Path(__file__).resolve().parents[2]

    output_path = (
        project_root / "data" / "processed" / "scanned_deals.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            deals,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Saved {len(deals)} deals to: {output_path}")
