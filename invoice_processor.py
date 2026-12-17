
import fitz
import re


def extract_invoice_text(pdf_file):
    document = fitz.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    text = ""

    for page in document:
        text += page.get_text()

    document.close()
    return text


def extract_invoice_fields(text):
    results = {}

    # Vendor Name (first non-empty line)
    vendor_match = re.search(
    r"([A-Z][A-Za-z0-9&.,() ]+(?:Private Limited|Pvt\.? Ltd\.?|Limited|Ltd\.?))",
    text,
    re.IGNORECASE
)

    results["Vendor"] = (
    vendor_match.group(1).strip()
    if vendor_match else "Not found"
    )
    # Invoice Number
    match = re.search(
        r"(?:invoice\s*(?:no|number|#))\s*[:\-]?\s*([A-Z0-9/-]+)",
        text, re.IGNORECASE
    )
    results["Invoice Number"] = match.group(1) if match else "Not found"

    # Invoice Date
    match = re.search(
        r"(?:invoice\s*date|date)\s*[:\-]?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
        text, re.IGNORECASE
    )
    results["Invoice Date"] = match.group(1) if match else "Not found"

    # GSTIN
    match = re.search(
        r"\b\d{2}[A-Z]{5}\d{4}[A-Z]\dZ[A-Z0-9]\b",
        text, re.IGNORECASE
    )
    results["GSTIN"] = match.group(0).upper() if match else "Not found"

    # Total Amount
    match = re.search(
        r"(?:grand\s*total|total\s*amount|net\s*payable|amount\s*due)\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)",
        text, re.IGNORECASE
    )
    results["Total Amount"] = match.group(1) if match else "Not found"

    # GST Amount
    match = re.search(
        r"(?:total\s*GST|GST\s*amount)\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)",
        text, re.IGNORECASE
    )

    if match:
        gst_amount = float(match.group(1).replace(",", ""))
    else:
        matches = re.findall(
            r"(?:CGST|SGST|IGST)\s*(?:\(\s*\d+(?:\.\d+)?\s*%\s*\))?\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)",
            text, re.IGNORECASE
        )

        gst_amount = sum(
            float(amount.replace(",", ""))
            for amount in matches
        ) if matches else None

    results["GST Amount"] = (
        f"{gst_amount:,.2f}" if gst_amount is not None else "Not found"
    )

    return results
