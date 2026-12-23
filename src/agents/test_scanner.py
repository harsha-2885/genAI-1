from scanner_agent import (
    scan_multiple_feeds,
    remove_duplicates,
    filter_product_deals,
    remove_irrelevant_deals,
    extract_product_info,
    save_deals
)
feed_urls = [
    "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "https://www.theverge.com/rss/index.xml",
    "https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1"
]
deals = scan_multiple_feeds(feed_urls)

unique_deals = remove_duplicates(deals)

product_deals = filter_product_deals(unique_deals)

final_deals = remove_irrelevant_deals(product_deals)

structured_deals = [
    extract_product_info(deal)
    for deal in final_deals
]

print("\n========== FINAL SCAN RESULTS ==========")
print("Total RSS entries:", len(deals))
print("Unique entries:", len(unique_deals))
print("Potential product deals:", len(product_deals))
print("After removing irrelevant entries:", len(final_deals))

for deal in final_deals:
    print("\nTitle:", deal["title"])
    print("Link:", deal["link"])

save_deals(structured_deals)