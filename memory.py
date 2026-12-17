
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

BANK_ID = "paywise-vendor-memory"


def get_memory_client():
    api_key = os.getenv("HINDSIGHT_API_KEY")
    base_url = (
        os.getenv("HINDSIGHT_BASE_URL")
        or os.getenv("HINDSIGHT_API_URL")
    )

    if not api_key or not base_url:
        raise ValueError(
            "Hindsight credentials are missing. "
            "Add them to the .env file."
        )

    return Hindsight(
        base_url=base_url,
        api_key=api_key
    )


def create_memory_bank():
    client = get_memory_client()

    try:
        bank = client.create_bank(
            bank_id=BANK_ID,
            name="PayWise AI Vendor Memory",
            background=(
                "Remember confirmed invoice discrepancies, "
                "vendor patterns, and their resolutions."
            )
        )
        return bank.bank_id
    finally:
        client.close()


def save_vendor_memory(vendor, issue, resolution, invoice_number):
    client = get_memory_client()

    try:
        content = (
            f"Vendor: {vendor}. "
            f"Invoice: {invoice_number}. "
            f"Confirmed issue: {issue}. "
            f"Resolution: {resolution}."
        )

        client.retain(
            bank_id=BANK_ID,
            content=content,
            context="Confirmed invoice review by a human approver"
        )

        return True
    finally:
        client.close()


def recall_vendor_memory(vendor):
    client = get_memory_client()

    try:
        result = client.recall(
            bank_id=BANK_ID,
            query=(
                f"Previous confirmed invoice discrepancies "
                f"and resolutions for vendor {vendor}"
            )
        )

        return [memory.text for memory in result.results]
    finally:
        client.close()
