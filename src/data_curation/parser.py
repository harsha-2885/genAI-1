
import re

from item import Item


# Maximum characters allowed in one text section
MAX_SECTION_LENGTH = 3000

# Maximum total description length
MAX_TOTAL_LENGTH = 4000

# Accepted product price range
MIN_PRICE = 0.50
MAX_PRICE = 999.49

# Minimum description length
MIN_DESCRIPTION_LENGTH = 600


def scrub(text):
    """
    Clean text by removing unnecessary whitespace
    and limiting its length.
    """

    if not text:
        return ""

    # Convert text into a string
    text = str(text)

    # Replace multiple spaces and newlines with one space
    text = re.sub(r"\s+", " ", text)

    # Remove spaces from beginning and end
    text = text.strip()

    # Limit the text length
    return text[:MAX_SECTION_LENGTH]


def get_weight(details):
    """
    Extract product weight and convert it into pounds.
    """

    if not details:
        return 0.0

    # Search for a weight-related field
    weight_text = ""

    for key, value in details.items():
        if "weight" in key.lower():
            weight_text = str(value)
            break

    if not weight_text:
        return 0.0

    # Extract numeric value
    match = re.search(r"(\d+(?:\.\d+)?)\s*(kg|g|lb|lbs|pounds?|oz|ounces?)",
                      weight_text.lower())

    if not match:
        return 0.0

    value = float(match.group(1))
    unit = match.group(2)

    # Convert everything into pounds
    if unit == "kg":
        return value * 2.20462

    elif unit == "g":
        return value * 0.00220462

    elif unit in ["oz", "ounce", "ounces"]:
        return value / 16

    else:
        return value


def parse(raw_item):
    """
    Convert one raw Amazon record into an Item.
    Return None if the record does not meet our rules.
    """

    # Extract and validate price
    try:
        price = float(raw_item.get("price"))
    except (ValueError, TypeError):
        return None

    if not MIN_PRICE <= price <= MAX_PRICE:
        return None

    # Clean product title
    title = scrub(raw_item.get("title", ""))

    # Extract category
    categories = raw_item.get("categories", [])
    category = categories[0] if categories else "Unknown"

    # Clean product features and description
    features = raw_item.get("features", [])
    description = raw_item.get("description", [])

    features_text = " ".join(str(x) for x in features)
    description_text = " ".join(str(x) for x in description)

    full = scrub(features_text) + " " + scrub(description_text)

    # Enforce maximum total description length
    full = full[:MAX_TOTAL_LENGTH].strip()

    # Require sufficient description information
    if len(full) < MIN_DESCRIPTION_LENGTH:
        return None

    # Extract product weight
    weight = get_weight(raw_item.get("details", {}))

    # Extract product ID
    item_id = str(raw_item.get("parent_asin", ""))

    # Create structured Item object
    return Item(
        title=title,
        category=category,
        price=price,
        full=full,
        summary="",
        weight=weight,
        prompt="",
        id=item_id
    )
