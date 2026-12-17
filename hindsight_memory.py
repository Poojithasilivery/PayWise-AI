
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

BANK_ID = "paywise-vendor-memory"


def get_hindsight_client():
    api_key = os.getenv("HINDSIGHT_API_KEY")
    base_url = os.getenv(
        "HINDSIGHT_API_URL",
        "https://api.hindsight.ai"
    )

    if not api_key:
        raise ValueError("Hindsight API key is missing in .env")

    return Hindsight(
        base_url=base_url,
        api_key=api_key
    )


def initialize_memory():
    client = get_hindsight_client()

    client.create_bank(
        bank_id=BANK_ID,
        name="PayWise AI Vendor Memory",
        background=(
            "Stores confirmed vendor invoice discrepancies, "
            "reviewer decisions, and their resolutions."
        )
    )

    return client


def save_vendor_issue(vendor, invoice_number, issue, resolution):
    client = get_hindsight_client()

    memory_text = (
        f"Vendor: {vendor}. "
        f"Invoice: {invoice_number}. "
        f"Confirmed issue: {issue}. "
        f"Reviewer resolution: {resolution}."
    )

    return client.retain(
        bank_id=BANK_ID,
        content=memory_text,
        context="Confirmed invoice review decision"
    )


def recall_vendor_history(vendor):
    client = get_hindsight_client()

    result = client.recall(
        bank_id=BANK_ID,
        query=(
            f"Previous invoice discrepancies and resolutions "
            f"for vendor {vendor}"
        )
    )

    return [memory.text for memory in result.results]
