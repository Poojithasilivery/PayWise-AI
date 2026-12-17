
from ai_agent import explain_invoice

details = {
    "Vendor": "ABC Technologies Private Limited",
    "Invoice Number": "INV-2026-002",
    "Invoice Date": "17/12/2026",
    "GSTIN": "Not found",
    "Total Amount": "70,800.00",
    "GST Amount": "10,800.00"
}

issues = ["Missing GSTIN"]

result = explain_invoice(
    details=details,
    issues=issues,
    memories=[]
)

print("\nPAYWISE AI EXPLANATION\n")
print(result)
