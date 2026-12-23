import json

from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.schemas.deal import Deal


router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEALS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "identified_bargains.json"
)


@router.get("/")
def get_all_deals():

    if not DEALS_FILE.exists():
        return {
            "total": 0,
            "deals": []
        }

    try:

        with open(DEALS_FILE, "r", encoding="utf-8") as file:
            deals = json.load(file)

        if not isinstance(deals, list):
            raise ValueError("Deals file must contain a JSON list.")

        validated_deals = [
            Deal.model_validate(deal)
            for deal in deals
        ]

        return {
            "total": len(validated_deals),
            "deals": validated_deals
        }

    except (json.JSONDecodeError, ValueError) as error:

        raise HTTPException(
            status_code=500,
            detail=f"Could not read deals: {error}"
        )