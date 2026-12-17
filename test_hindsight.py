
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

client = Hindsight(
    base_url=os.getenv("HINDSIGHT_API_URL"),
    api_key=os.getenv("HINDSIGHT_API_KEY")
)

BANK_ID = "PayWise AI Vendor Memory"

try:
    print("Testing Hindsight connection...")

    result = client.recall(
        bank_id=BANK_ID,
        query="Previous invoice issues for ABC Technologies"
    )

    print("Hindsight recall successful!")
    print("Retrieved memories:")

    for memory in result.results:
        print(memory.text)

except Exception as e:
    print("Hindsight test failed:", e)

finally:
    client.close()
