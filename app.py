
import streamlit as st
import pandas as pd
import os

from dotenv import load_dotenv

from invoice_processor import (
    extract_invoice_text,
    extract_invoice_fields,
    validate_invoice
)

from hindsight_memory import (
    recall_vendor_history,
    save_vendor_issue
)

from database import (
    create_table,
    check_duplicate,
    save_invoice,
    get_invoice_records,
    update_invoice_status
)

from ai_agent import explain_invoice

from purchase_order import (
    compare_invoice_with_po,
    calculate_risk
)


# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="PayWise AI",
    page_icon="💜",
    layout="wide"
)

load_dotenv()
create_table()


# ---------------- UI DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #F8F7FC;
    color: #292743;
}
[data-testid="stSidebar"] {
    background-color: #EFEDF8;
}
[data-testid="stMetric"] {
    background-color: #EAE7F7;
    padding: 18px;
    border-radius: 14px;
}
.stButton > button {
    background-color: #8172C5;
    color: white;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------

def hindsight_available():
    return bool(
        os.getenv("HINDSIGHT_API_KEY")
        and os.getenv("HINDSIGHT_API_URL")
    )


def get_issue_text(issues):
    return "; ".join(issues) if issues else "No issues detected."


def show_details(details):
    st.subheader("Extracted Invoice Details")

    col1, col2 = st.columns(2)

    items = list(details.items())

    with col1:
        for key, value in items[:len(items) // 2 + 1]:
            st.write(f"**{key}:** {value}")

    with col2:
        for key, value in items[len(items) // 2 + 1:]:
            st.write(f"**{key}:** {value}")


# ---------------- SIDEBAR ----------------

st.sidebar.title("💜 PayWise AI")
st.sidebar.caption("Intelligent Accounts Payable Agent")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Upload Invoice",
        "Invoice History",
        "Vendor Memory",
        "Approvals"
    ]
)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("Welcome to PayWise AI 💜")

    st.write(
        "Manage invoices, detect discrepancies, compare purchase orders "
        "and learn from previous vendor issues."
    )

    records = get_invoice_records()

    total = len(records)
    pending = sum(row[5] == "Pending" for row in records)
    approved = sum(row[5] == "Approved" for row in records)
    rejected = sum(row[5] == "Rejected" for row in records)
    high_risk = sum(row[7] == "High" for row in records)
    medium_risk = sum(row[7] == "Medium" for row in records)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Invoices", total)
    c2.metric("Pending", pending)
    c3.metric("Approved", approved)
    c4.metric("Rejected", rejected)

    c1, c2 = st.columns(2)

    c1.metric("High Risk Invoices", high_risk)
    c2.metric("Medium Risk Invoices", medium_risk)

    st.markdown("---")
    st.subheader("Recent Invoice Activity")

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Vendor", "Invoice Number", "Invoice Date",
                "Total Amount", "Status", "Risk Score", "Risk Level",
                "PO Number", "Findings"
            ]
        )

        st.dataframe(
            df.drop(columns=["Findings"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No invoices uploaded yet.")

    st.markdown("---")
    st.subheader("PayWise AI Capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📄 Invoice Processing")
        st.write("Extract details from uploaded PDF invoices.")

        st.markdown("### 📋 Purchase Order Matching")
        st.write("Compare invoice vendor, PO number and amount.")

    with col2:
        st.markdown("### ⚠️ Risk Assessment")
        st.write("Classify invoices as Low, Medium or High risk.")

        st.markdown("### 🧠 Vendor Memory")
        st.write("Recall previous issues and reviewer resolutions.")


# ---------------- UPLOAD INVOICE ----------------

elif page == "Upload Invoice":

    st.title("📄 Upload and Analyze Invoice")

    st.write(
        "Upload an invoice, provide its purchase order details, "
        "and let PayWise AI analyze potential discrepancies."
    )

    uploaded_file = st.file_uploader(
        "Upload invoice PDF",
        type=["pdf"],
        key="invoice_upload"
    )

    st.markdown("---")
    st.subheader("Purchase Order Details")

    po_vendor = st.text_input(
        "Purchase Order Vendor",
        placeholder="ABC Technologies Private Limited"
    )

    po_number = st.text_input(
        "Purchase Order Number",
        placeholder="PO-101"
    )

    po_amount = st.text_input(
        "Approved Purchase Order Amount",
        placeholder="70800"
    )

    if uploaded_file and st.button("Process Invoice", type="primary"):

        try:

            with st.spinner("Extracting invoice information..."):

                text = extract_invoice_text(uploaded_file)
                details = extract_invoice_fields(text)

            show_details(details)

            vendor = str(
                details.get("Vendor", "Not found")
            ).strip()

            invoice_number = str(
                details.get("Invoice Number", "Not found")
            ).strip()

            if (
                not vendor
                or vendor == "Not found"
                or not invoice_number
                or invoice_number == "Not found"
            ):

                st.error(
                    "Vendor or invoice number could not be extracted. "
                    "Please check the invoice PDF."
                )

            elif check_duplicate(vendor, invoice_number):

                st.error("Duplicate invoice detected!")
                st.warning(
                    "This invoice already exists and was not saved."
                )

            else:

                # INVOICE VALIDATION

                validation_issues = validate_invoice(details)

                st.markdown("---")
                st.subheader("🔍 Invoice Validation")

                if validation_issues:

                    for issue in validation_issues:
                        st.warning(issue)

                else:
                    st.success(
                        "Basic invoice field checks passed."
                    )

                # PURCHASE ORDER COMPARISON

                st.markdown("---")
                st.subheader("📋 Purchase Order Comparison")

                po_result = compare_invoice_with_po(
                    details,
                    po_vendor,
                    po_number,
                    po_amount
                )

                details["PO Number"] = details.get(
                    "PO Number",
                    "Not found"
                )

                if po_result["matched"]:

                    st.success(
                        "Invoice matches the supplied purchase order."
                    )

                else:

                    for issue in po_result["issues"]:
                        st.warning(issue)

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Invoice Amount",
                    f"₹{po_result['invoice_amount']:,.2f}"
                    if po_result["invoice_amount"] is not None
                    else "Unavailable"
                )

                c2.metric(
                    "Approved PO Amount",
                    f"₹{po_result['po_amount']:,.2f}"
                    if po_result["po_amount"] is not None
                    else "Unavailable"
                )

                c3.metric(
                    "Difference",
                    f"₹{abs(po_result['difference']):,.2f}"
                    if po_result["difference"] is not None
                    else "Unavailable"
                )

                # HINDSIGHT MEMORY RETRIEVAL

                memories = []

                st.markdown("---")
                st.subheader("🧠 Previous Vendor History")

                if hindsight_available():

                    try:

                        memories = recall_vendor_history(vendor) or []

                        if memories:

                            for memory in memories:
                                st.info(memory)

                        else:
                            st.info(
                                "No previous vendor memories found."
                            )

                    except Exception as error:

                        st.warning(
                            f"Hindsight retrieval failed: {error}"
                        )

                else:

                    st.info(
                        "Hindsight credentials are not configured."
                    )

                # RISK ASSESSMENT

                risk = calculate_risk(
                    validation_issues,
                    po_result["issues"],
                    memories
                )

                all_findings = (
                    validation_issues
                    + po_result["issues"]
                )

                st.markdown("---")
                st.subheader("⚠️ Invoice Risk Assessment")

                c1, c2 = st.columns(2)

                c1.metric(
                    "Risk Score",
                    f"{risk['score']}/100"
                )

                c2.metric(
                    "Risk Classification",
                    risk["level"]
                )

                if risk["level"] == "High":

                    st.error(
                        "High risk: Detailed manual review is recommended."
                    )

                elif risk["level"] == "Medium":

                    st.warning(
                        "Medium risk: Review the identified findings."
                    )

                else:

                    st.success(
                        "Low risk: No major issues detected "
                        "by the configured checks."
                    )

                for reason in risk["reasons"]:
                    st.write(f"• {reason}")

                st.caption(
                    "Risk score is a rule-based screening indicator, "
                    "not a guarantee of fraud or invoice correctness."
                )

                # GROQ AI ANALYSIS

                st.markdown("---")
                st.subheader("🤖 PayWise AI Analysis")

                try:

                    explanation = explain_invoice(
                        details=details,
                        issues=all_findings,
                        memories=memories
                    )

                    st.markdown(explanation)

                except Exception as error:

                    st.error(
                        f"AI analysis failed: {error}"
                    )

                # SAVE INVOICE

                po_details = {
                    "po_vendor": po_vendor,
                    "po_number": po_number,
                    "po_amount": po_amount
                }

                if save_invoice(
                    details,
                    po_details=po_details,
                    risk=risk,
                    findings=all_findings
                ):

                    records = get_invoice_records()
                    invoice_id = records[0][0]

                    st.session_state[f"review_{invoice_id}"] = {
                        "issue": get_issue_text(all_findings),
                        "risk": risk["level"]
                    }

                    st.success(
                        "Invoice successfully processed and saved."
                    )

                    st.info(
                        "Open Approvals to review this invoice."
                    )

                else:

                    st.error(
                        "Invoice could not be saved."
                    )

        except Exception as error:

            st.error(
                f"Invoice processing failed: {error}"
            )


# ---------------- INVOICE HISTORY ----------------

elif page == "Invoice History":

    st.title("📚 Invoice History")

    records = get_invoice_records()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Vendor", "Invoice Number", "Invoice Date",
                "Total Amount", "Status", "Risk Score", "Risk Level",
                "PO Number", "Findings"
            ]
        )

        search = st.text_input(
            "Search by vendor or invoice number"
        )

        if search.strip():

            df = df[
                df["Vendor"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                df["Invoice Number"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            df.drop(columns=["Findings"]),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Invoice Report",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="paywise_invoice_report.csv",
            mime="text/csv"
        )

    else:

        st.info("No invoice records available.")


# ---------------- VENDOR MEMORY ----------------

elif page == "Vendor Memory":

    st.title("🧠 Vendor Memory")

    st.write(
        "Search previous invoice discrepancies and resolutions "
        "stored using Hindsight."
    )

    if not hindsight_available():

        st.warning(
            "Hindsight API credentials are not configured."
        )

    else:

        vendor = st.text_input(
            "Enter Vendor Name",
            placeholder="ABC Technologies Private Limited"
        )

        if st.button(
            "Search Vendor Memory",
            type="primary"
        ):

            if vendor.strip():

                try:

                    memories = recall_vendor_history(
                        vendor.strip()
                    ) or []

                    if memories:

                        st.success("Vendor memories found!")

                        for memory in memories:
                            st.info(memory)

                    else:

                        st.info(
                            "No relevant memories found."
                        )

                except Exception as error:

                    st.error(
                        f"Memory search failed: {error}"
                    )

            else:

                st.warning("Enter a vendor name.")


# ---------------- APPROVALS ----------------

elif page == "Approvals":

    st.title("✅ Invoice Approvals")

    records = get_invoice_records()

    pending_records = [
        row for row in records
        if row[5] == "Pending"
    ]

    if not pending_records:

        st.info("No pending invoices to review.")

    else:

        options = {
            f"{row[1]} | {row[2]} | ₹{row[4]}": row
            for row in pending_records
        }

        selected_label = st.selectbox(
            "Select invoice",
            list(options.keys())
        )

        selected = options[selected_label]

        invoice_id = selected[0]
        vendor = selected[1]
        invoice_number = selected[2]

        st.subheader("Invoice Information")

        st.write(f"**Vendor:** {vendor}")
        st.write(f"**Invoice Number:** {invoice_number}")
        st.write(f"**Invoice Date:** {selected[3]}")
        st.write(f"**Total Amount:** ₹{selected[4]}")
        st.write(f"**Risk Score:** {selected[6]}/100")
        st.write(f"**Risk Level:** {selected[7]}")
        st.write(
            f"**PO Number:** {selected[8] or 'Not provided'}"
        )

        st.subheader("Validation Findings")

        st.write(
            selected[9] or "No findings recorded."
        )

        decision = st.radio(
            "Reviewer Decision",
            [
                "Approved",
                "Rejected",
                "Correction Required"
            ]
        )

        resolution = st.text_area(
            "Review reason and resolution",
            placeholder=(
                "Explain your decision and any correction required."
            )
        )

        if st.button(
            "Submit Review",
            type="primary"
        ):

            if not resolution.strip():

                st.warning(
                    "Enter a review reason or resolution."
                )

            else:

                # SAVE REVIEWER DECISION LOCALLY FIRST

                update_invoice_status(
                    invoice_id,
                    decision
                )

                # SAVE CONFIRMED EXPERIENCE TO HINDSIGHT

                if hindsight_available():

                    try:

                        save_vendor_issue(
                            vendor=vendor,
                            invoice_number=invoice_number,
                            issue=selected[9] or "Manual invoice review",
                            resolution=(
                                decision + ". " + resolution.strip()
                            )
                        )

                        st.success(
                            "Reviewer decision saved to Hindsight."
                        )

                    except Exception as error:

                        st.warning(
                            "Decision saved locally, but Hindsight "
                            f"storage failed: {error}"
                        )

                else:

                    st.info(
                        "Decision saved locally. "
                        "Hindsight is not connected."
                    )

                st.success(
                    f"Invoice status updated: {decision}"
                )

                st.rerun()
