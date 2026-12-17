def clean(value):
    return str(value or "").strip().lower()


def amount(value):
    try:
        return float(
            str(value).replace(",", "").replace("₹", "").strip()
        )
    except (ValueError, TypeError):
        return None


def compare_invoice_with_po(invoice, po_vendor, po_number, po_amount):
    issues = []

    invoice_vendor = clean(invoice.get("Vendor"))
    invoice_po = clean(invoice.get("PO Number"))
    expected_vendor = clean(po_vendor)
    expected_po = clean(po_number)

    invoice_amount = amount(invoice.get("Total Amount"))
    approved_amount = amount(po_amount)

    if not expected_vendor:
        issues.append("Purchase order vendor is missing.")
    elif invoice_vendor != expected_vendor:
        issues.append("Invoice vendor does not match the purchase order.")

    if not expected_po:
        issues.append("Purchase order number is missing.")
    elif invoice_po != expected_po:
        issues.append("Purchase order number does not match.")

    difference = None

    if invoice_amount is None:
        issues.append("Invoice total amount is missing or invalid.")

    if approved_amount is None:
        issues.append("Purchase order approved amount is missing or invalid.")

    if invoice_amount is not None and approved_amount is not None:
        difference = round(invoice_amount - approved_amount, 2)

        if abs(difference) > 0.01:
            direction = "higher" if difference > 0 else "lower"
            issues.append(
                f"Invoice amount is ₹{abs(difference):,.2f} "
                f"{direction} than the approved PO amount."
            )

    return {
        "matched": len(issues) == 0,
        "invoice_amount": invoice_amount,
        "po_amount": approved_amount,
        "difference": difference,
        "issues": issues
    }


def calculate_risk(validation_issues, po_issues, memories=None):
    score = 0
    reasons = []

    for issue in validation_issues:
        score += 20
        reasons.append(issue)

    for issue in po_issues:
        score += 25
        reasons.append(issue)

    if memories:
        score += 15
        reasons.append("Previous vendor history is available for reviewer attention.")

    score = min(score, 100)

    if score >= 60:
        level = "High"
    elif score >= 25:
        level = "Medium"
    else:
        level = "Low"

    return {
        "score": score,
        "level": level,
        "reasons": reasons
    }