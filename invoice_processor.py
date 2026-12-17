import fitz
import re


def extract_invoice_text(pdf_file):
    pdf_file.seek(0)

    document = fitz.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    text = "\n".join(page.get_text() for page in document)
    document.close()

    return text


def extract_invoice_fields(text):
    results = {}

    vendor_match = re.search(
        r"([A-Z][A-Za-z0-9&.,() ]+?"
        r"(?:Private Limited|Pvt\.? Ltd\.?|Limited|Ltd\.?))",
        text,
        re.IGNORECASE
    )

    results["Vendor"] = (
        vendor_match.group(1).strip()
        if vendor_match else "Not found"
    )

    patterns = {
        "Invoice Number": (
            r"(?:invoice\s*(?:no|number|#))\s*[:\-]?\s*([A-Z0-9/-]+)"
        ),
        "Invoice Date": (
            r"(?:invoice\s*date|date)\s*[:\-]?\s*"
            r"(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})"
        ),
        "PO Number": (
            r"(?:PO\s*(?:no|number|#)|purchase\s*order\s*(?:no|number))"
            r"\s*[:\-]?\s*([A-Z0-9/-]+)"
        ),
        "Total Amount": (
            r"(?:grand\s*total|total\s*amount|net\s*payable|amount\s*due)"
            r"\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)"
        )
    }

    for field, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        results[field] = match.group(1) if match else "Not found"

    gstin = re.search(
        r"\b\d{2}[A-Z]{5}\d{4}[A-Z]\dZ[A-Z0-9]\b",
        text,
        re.IGNORECASE
    )

    results["GSTIN"] = (
        gstin.group(0).upper() if gstin else "Not found"
    )

    gst_match = re.search(
        r"(?:total\s*GST|GST\s*amount)\s*[:\-]?\s*"
        r"(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)",
        text,
        re.IGNORECASE
    )

    if gst_match:
        gst_amount = float(gst_match.group(1).replace(",", ""))
    else:
        gst_parts = re.findall(
            r"(?:CGST|SGST|IGST)\s*"
            r"(?:\(\s*\d+(?:\.\d+)?\s*%\s*\))?\s*[:\-]?\s*"
            r"(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)",
            text,
            re.IGNORECASE
        )

        gst_amount = (
            sum(float(x.replace(",", "")) for x in gst_parts)
            if gst_parts else None
        )

    results["GST Amount"] = (
        f"{gst_amount:,.2f}" if gst_amount is not None else "Not found"
    )

    return results


def validate_invoice(details):
    issues = []

    required = [
        "Vendor",
        "Invoice Number",
        "Invoice Date",
        "GSTIN",
        "Total Amount",
        "GST Amount"
    ]

    for field in required:
        if not details.get(field) or details[field] == "Not found":
            issues.append(f"{field} is missing from the invoice.")

    gstin = details.get("GSTIN", "")

    if gstin != "Not found" and not re.fullmatch(
        r"\d{2}[A-Z]{5}\d{4}[A-Z]\dZ[A-Z0-9]",
        gstin
    ):
        issues.append("GSTIN format appears invalid.")

    try:
        total = float(
            str(details.get("Total Amount", "")).replace(",", "")
        )

        if total <= 0:
            issues.append("Invoice total amount must be greater than zero.")

    except (ValueError, TypeError):
        issues.append("Invoice total amount is invalid.")

    try:
        gst = float(
            str(details.get("GST Amount", "")).replace(",", "")
        )

        if gst < 0:
            issues.append("GST amount cannot be negative.")

    except (ValueError, TypeError):
        pass

    return issues
