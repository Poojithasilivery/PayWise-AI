
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def explain_invoice(details, issues, memories=None):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return (
            "Groq API key is missing. "
            "Add GROQ_API_KEY to your .env file."
        )

    client = Groq(api_key=api_key)

    invoice_information = "\n".join(
        f"{key}: {value}"
        for key, value in details.items()
    )

    issue_information = (
        "\n".join(issues)
        if issues
        else "No basic field validation issues detected."
    )

    memory_information = (
        "\n".join(memories)
        if memories
        else "No previous vendor memories available."
    )

    prompt = f"""
You are PayWise AI, an intelligent accounts payable assistant.

Analyze the invoice information below.

INVOICE DETAILS:
{invoice_information}

VALIDATION FINDINGS:
{issue_information}

PREVIOUS VENDOR HISTORY:
{memory_information}

Provide your response using these headings:

1. Invoice Summary
2. Issues Identified
3. Previous Vendor Pattern
4. Recommended Reviewer Action
5. Risk Explanation

Rules:
- Use simple professional language.
- Do not invent invoice details.
- Do not claim GST compliance has been verified.
- Treat missing information as requiring manual review.
- Use previous vendor history only when relevant.
- Never approve or reject an invoice automatically.
- Keep the explanation concise.
"""

    response = client.chat.completions.create(
       model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful financial invoice "
                    "review assistant. You explain findings "
                    "but leave decisions to human reviewers."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=700
    )

    return response.choices[0].message.content
