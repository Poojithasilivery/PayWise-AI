
import fitz
import re


def extract_invoice_text(uploaded_file):
    text = ""

    pdf = fitz.open(
        stream=uploaded_file.getvalue(),
        filetype="pdf"
    )

    for page in pdf:
        text += page.get_text()

    pdf.close()

    return text


def extract_invoice_fields(text):

    details = {}

    # Vendor
    vendor_match = re.search(
        r"ABC TECHNOLOGIES",
        text,
        re.IGNORECASE
    )

    details["Vendor"] = (
        "ABC Technologies" if vendor_match else "Not found"
    )

    # Invoice Number
    invoice_match = re.search(
        r"Invoice\s*Number\s*:\s*([A-Z0-9-]+)",
        text,
        re.IGNORECASE
    )

    details["Invoice Number"] = (
        invoice_match.group(1) if invoice_match else "Not found"
    )

    # Invoice Date
    date_match = re.search(
        r"Invoice\s*Date\s*:\s*(\d{2}/\d{2}/\d{4})",
        text,
        re.IGNORECASE
    )

    details["Invoice Date"] = (
        date_match.group(1) if date_match else "Not found"
    )

    # PO Number
    po_match = re.search(
        r"Purchase\s*Order\s*:\s*([A-Z0-9-]+)",
        text,
        re.IGNORECASE
    )

    details["PO Number"] = (
        po_match.group(1) if po_match else "Not found"
    )

    # GSTIN
    gstin_match = re.search(
        r"GSTIN\s*:\s*([A-Z0-9]{15})",
        text,
        re.IGNORECASE
    )

    details["GSTIN"] = (
        gstin_match.group(1) if gstin_match else "Not found"
    )

    # Total Amount
    total_match = re.search(
        r"Total Amount\s*([\d,]+\.\d{2})",
        text,
        re.IGNORECASE
    )

    details["Total Amount"] = (
        float(total_match.group(1).replace(",", ""))
        if total_match else None
    )

    # GST Amount
    gst_match = re.search(
        r"GST\s*\(18%\)\s*([\d,]+\.\d{2})",
        text,
        re.IGNORECASE
    )

    details["GST Amount"] = (
        float(gst_match.group(1).replace(",", ""))
        if gst_match else None
    )

    return details


def validate_invoice(details):

    issues = []

    required_fields = [
        "Vendor",
        "Invoice Number",
        "Invoice Date",
        "GSTIN",
        "Total Amount",
        "GST Amount"
    ]

    for field in required_fields:

        value = details.get(field)

        if value is None or value == "Not found":
            issues.append(f"{field} is missing.")

    return issues

