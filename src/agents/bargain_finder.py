import json
from pathlib import Path

from scanner_agent import extract_product_info
import sys

RAG_FOLDER = Path(__file__).resolve().parents[1] / "rag"
sys.path.insert(0, str(RAG_FOLDER))

from rag_price_predictor import predict_price

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Scanned deals file
DEALS_FILE = (
    PROJECT_ROOT / "data" / "processed" / "scanned_deals.json"
)


# Load scanned deals
def load_scanned_deals():
    with open(DEALS_FILE, "r", encoding="utf-8") as file:
        deals = json.load(file)

    print(f"Loaded {len(deals)} scanned deals.")

    return deals



# Filter deals relevant to our appliance dataset
def filter_appliance_deals(deals):

    appliance_keywords = [
        "refrigerator",
        "fridge",
        "washing machine",
        "microwave",
        "dishwasher",
        "vacuum cleaner",
        "air conditioner",
        "air fryer",
        "coffee maker",
        "blender",
        "mixer",
        "toaster",
        "water heater",
        "water purifier",
        "food processor"
    ]

    appliance_deals = []

    for deal in deals:
        title = deal.get("title", "").lower()

        if any(keyword in title for keyword in appliance_keywords):
            appliance_deals.append(deal)

    print(f"Appliance deals identified: {len(appliance_deals)}")

    return appliance_deals


# Estimate market value using the RAG model
def evaluate_deals(deals):

    evaluated_deals = []

    for deal in deals:

        title = deal.get("title", "")
        description = deal.get("description", "")
        advertised_price = deal.get("price")

        # Skip deals without an extracted advertised price
        if advertised_price is None:
            continue

        product_description = f"""
        Product: {title}

        Description: {description}
        """

        try:
            print(f"\nEvaluating: {title}")

            # Predict the product's market value
            prediction = predict_price(product_description)

            market_price = prediction["predicted_price"]

            # Calculate potential savings
            savings = market_price - advertised_price

            discount_percentage = (
                (savings / market_price) * 100
                if market_price > 0 else 0
            )

            evaluated_deals.append({
                **deal,
                "predicted_market_price": market_price,
                "potential_savings": round(savings, 2),
                "discount_percentage": round(discount_percentage, 2),
                "reasoning": prediction["reasoning"]
            })

        except Exception as e:
            print(f"Could not evaluate {title}: {e}")

    return evaluated_deals



# Select attractive bargains
def select_bargains(evaluated_deals):

    bargains = []

    for deal in evaluated_deals:

        savings = deal["potential_savings"]
        discount = deal["discount_percentage"]

        # Select deals with at least 15% estimated savings
        if savings > 0 and discount >= 15:
            bargains.append(deal)

    # Show highest estimated discounts first
    bargains.sort(
        key=lambda deal: deal["discount_percentage"],
        reverse=True
    )

    print(f"\nPotential bargains identified: {len(bargains)}")

    return bargains



# Save identified bargains
def save_bargains(bargains):

    output_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / "identified_bargains.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            bargains,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nSaved {len(bargains)} bargains to: {output_path}")


    # Main execution
def main():

    print("\n========== BARGAIN FINDER STARTED ==========")

    # Step 1: Load scanned deals
    deals = load_scanned_deals()

    # Step 2: Filter appliance products
    appliance_deals = filter_appliance_deals(deals)

    # Step 3: Estimate market prices using RAG
    evaluated_deals = evaluate_deals(appliance_deals)

    # Step 4: Identify attractive bargains
    bargains = select_bargains(evaluated_deals)

    # Step 5: Save identified bargains
    save_bargains(bargains)

    print("\n========== BARGAIN FINDER COMPLETED ==========")


if __name__ == "__main__":
    main()