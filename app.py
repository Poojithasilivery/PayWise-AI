
import streamlit as st
import pandas as pd
import sqlite3
import os

from dotenv import load_dotenv
from invoice_processor import extract_invoice_text, extract_invoice_fields
from database import create_table, check_duplicate, save_invoice
from hindsight_memory import recall_vendor_history, save_vendor_issue
from ai_agent import explain_invoice

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="PayWise AI",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()
create_table()

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #F8F7FC;
    color: #292743;
}

html, body, p, label, li, span,
h1, h2, h3, h4, h5, h6 {
    color: #292743;
}

h1, h2, h3 {
    font-weight: 700;
}

[data-testid="stSidebar"] {
    background-color: #EFEDF8;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #292743 !important;
}

[data-testid="stMetric"] {
    background-color: #EAE7F7;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #DCD6F0;
}

[data-testid="stMetricLabel"] {
    color: #625B7D !important;
}

[data-testid="stMetricValue"] {
    color: #292743 !important;
}

.stButton > button {
    background-color: #8172C5 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 10px 22px !important;
}

.stButton > button p {
    color: white !important;
}

.stButton > button:hover {
    background-color: #6858A9 !important;
    color: white !important;
}

.stTextInput input,
.stTextArea textarea {
    background-color: white !important;
    color: #292743 !important;
    border: 1px solid #D5D0E5 !important;
    border-radius: 9px !important;
}

[data-baseweb="select"] {
    background-color: white !important;
    color: #292743 !important;
}

[data-testid="stFileUploader"] {
    background-color: #F0EFF9;
    border: 1px dashed #A99BD8;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E0DCEC;
    border-radius: 12px;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: #DED9EB;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE FUNCTIONS ----------------

def get_invoice_records():

    conn = sqlite3.connect("paywise.db")

    rows = conn.execute("""
        SELECT id, vendor, invoice_number, invoice_date,
               total_amount, status
        FROM invoices
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return rows


def update_invoice_status(invoice_id, status):

    conn = sqlite3.connect("paywise.db")

    conn.execute(
        "UPDATE invoices SET status = ? WHERE id = ?",
        (status, invoice_id)
    )

    conn.commit()
    conn.close()


def validate_invoice(details):

    issues = []

    required_fields = [
        "Vendor",
        "Invoice Number",
        "Invoice Date",
        "GSTIN",
        "Total Amount"
    ]

    for field in required_fields:

        if (
            not details.get(field)
            or details[field] == "Not found"
        ):
            issues.append(f"Missing {field}")

    gstin = details.get("GSTIN", "")

    if gstin != "Not found" and len(gstin) != 15:
        issues.append("GSTIN format needs manual verification")

    return issues


def hindsight_available():

    return bool(os.getenv("HINDSIGHT_API_KEY"))


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("# 💜 PayWise AI")
st.sidebar.caption("Intelligent Accounts Payable Agent")
st.sidebar.markdown("---")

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

st.sidebar.markdown("---")
st.sidebar.caption("AI-powered invoice management")
st.sidebar.caption("Python | Groq | Hindsight")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("Welcome to PayWise AI 💜")

    st.write(
        "Your intelligent accounts payable assistant. "
        "Manage invoices, detect issues and learn from vendor history."
    )

    st.markdown("---")

    records = get_invoice_records()

    total = len(records)

    pending = sum(
        1 for row in records if row[5] == "Pending"
    )

    approved = sum(
        1 for row in records if row[5] == "Approved"
    )

    rejected = sum(
        1 for row in records if row[5] == "Rejected"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Invoices", total)
    col2.metric("Pending", pending)
    col3.metric("Approved", approved)
    col4.metric("Rejected", rejected)

    st.markdown("---")
    st.subheader("Recent Invoice Activity")

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Vendor", "Invoice Number",
                "Invoice Date", "Total Amount", "Status"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No invoices yet. Upload your first invoice.")

    st.markdown("---")
    st.subheader("PayWise AI Features")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 📄 Invoice Processing")
        st.write("Extract invoice details from PDF files.")

        st.markdown("### 🔍 Issue Detection")
        st.write("Detect missing fields and duplicate invoices.")

    with col2:

        st.markdown("### 🧠 Vendor Memory")
        st.write("Recall previous vendor issues and resolutions.")

        st.markdown("### 🤖 AI Analysis")
        st.write("Generate explanations and reviewer recommendations.")


# ---------------- UPLOAD INVOICE ----------------

elif page == "Upload Invoice":

    st.title("📄 Upload Invoice")

    st.write(
        "Upload a PDF invoice to extract, validate and analyze its details."
    )

    uploaded_file = st.file_uploader(
        "Choose your invoice PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if st.button("Process Invoice", type="primary"):

            try:

                with st.spinner("Extracting invoice details..."):

                    text = extract_invoice_text(uploaded_file)
                    details = extract_invoice_fields(text)

                st.markdown("---")
                st.subheader("Extracted Invoice Details")

                col1, col2 = st.columns(2)

                fields = list(details.items())

                with col1:
                    for field, value in fields[:3]:
                        st.write(f"**{field}:** {value}")

                with col2:
                    for field, value in fields[3:]:
                        st.write(f"**{field}:** {value}")

                vendor = details.get("Vendor", "Not found")
                invoice_number = details.get(
                    "Invoice Number", "Not found"
                )

                if (
                    vendor == "Not found"
                    or invoice_number == "Not found"
                ):

                    st.error(
                        "Vendor or invoice number is missing. "
                        "Please check the invoice."
                    )

                elif check_duplicate(vendor, invoice_number):

                    st.error("Duplicate Invoice Detected!")

                    st.warning(
                        "This vendor and invoice number already exist."
                    )

                else:

                    issues = validate_invoice(details)

                    st.markdown("---")
                    st.subheader("🔍 Invoice Validation")

                    if issues:

                        st.warning("Potential issues found:")

                        for issue in issues:
                            st.write(f"• {issue}")

                    else:

                        st.success(
                            "Basic field checks passed. "
                            "Manual review is still required."
                        )

                    # Hindsight vendor history
                    st.markdown("---")
                    st.subheader("🧠 Previous Vendor History")

                    memories = []

                    if hindsight_available():

                        try:

                            with st.spinner(
                                "Retrieving previous vendor memories..."
                            ):

                                memories = recall_vendor_history(vendor)

                            if memories:

                                for memory in memories:
                                    st.info(memory)

                            else:

                                st.info(
                                    "No relevant previous vendor memories found."
                                )

                        except Exception as error:

                            st.warning(
                                f"Hindsight retrieval failed: {error}"
                            )

                    else:

                        st.info(
                            "Hindsight credentials are not configured yet."
                        )

                    # Groq AI analysis
                    st.markdown("---")
                    st.subheader("🤖 PayWise AI Analysis")

                    try:

                        with st.spinner(
                            "AI is analyzing the invoice..."
                        ):

                            ai_explanation = explain_invoice(
                                details=details,
                                issues=issues,
                                memories=memories
                            )

                        st.markdown(ai_explanation)

                    except Exception as error:

                        st.error(
                            f"AI analysis failed: {error}"
                        )

                    # Save invoice
                    if save_invoice(details):

                        records = get_invoice_records()
                        invoice_id = records[0][0]

                        issue_text = (
                            "; ".join(issues)
                            if issues
                            else "No basic field validation issues detected"
                        )

                        st.session_state[
                            f"review_{invoice_id}"
                        ] = {
                            "vendor": vendor,
                            "invoice_number": invoice_number,
                            "issue": issue_text
                        }

                        st.success(
                            "Invoice processed and saved successfully!"
                        )

                        st.info(
                            "Go to Approvals to review this invoice."
                        )

                    else:

                        st.error("Unable to save invoice.")

            except Exception as error:

                st.error(f"Invoice processing failed: {error}")


# ---------------- INVOICE HISTORY ----------------

elif page == "Invoice History":

    st.title("📚 Invoice History")

    st.write("View all previously uploaded invoices.")

    records = get_invoice_records()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Vendor", "Invoice Number",
                "Invoice Date", "Total Amount", "Status"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No invoice records available.")


# ---------------- VENDOR MEMORY ----------------

elif page == "Vendor Memory":

    st.title("🧠 Vendor Memory")

    st.write(
        "Search previous invoice issues and resolutions "
        "stored using Hindsight."
    )

    if not hindsight_available():

        st.warning(
            "Hindsight API key is missing. "
            "Complete Hindsight Cloud setup to activate this page."
        )

    else:

        vendor = st.text_input(
            "Enter Vendor Name",
            placeholder="ABC Technologies Private Limited"
        )

        if st.button("Search Vendor Memory", type="primary"):

            if vendor.strip():

                try:

                    with st.spinner("Searching vendor memories..."):

                        memories = recall_vendor_history(vendor.strip())

                    if memories:

                        st.success("Vendor memories found!")

                        for memory in memories:
                            st.info(memory)

                    else:

                        st.info("No relevant memories found.")

                except Exception as error:

                    st.error(f"Memory search failed: {error}")

            else:

                st.warning("Please enter a vendor name.")


# ---------------- APPROVALS ----------------

elif page == "Approvals":

    st.title("✅ Invoice Approvals")

    st.write(
        "Review invoices and record decisions. "
        "Confirmed decisions can be saved to Hindsight."
    )

    records = get_invoice_records()

    pending_records = [
        row for row in records if row[5] == "Pending"
    ]

    if not pending_records:

        st.info("No pending invoices to review.")

    else:

        options = {
            f"{row[1]} | {row[2]} | ₹{row[4]}": row
            for row in pending_records
        }

        selected_label = st.selectbox(
            "Select an invoice",
            list(options.keys())
        )

        selected = options[selected_label]

        invoice_id = selected[0]
        vendor = selected[1]
        invoice_number = selected[2]

        st.markdown("---")
        st.subheader("Invoice Information")

        st.write(f"**Vendor:** {vendor}")
        st.write(f"**Invoice Number:** {invoice_number}")
        st.write(f"**Invoice Date:** {selected[3]}")
        st.write(f"**Total Amount:** ₹{selected[4]}")

        review = st.session_state.get(
            f"review_{invoice_id}",
            {
                "vendor": vendor,
                "invoice_number": invoice_number,
                "issue": "Requires manual invoice review"
            }
        )

        st.markdown("---")
        st.subheader("Validation Findings")
        st.write(review["issue"])

        st.markdown("---")
        st.subheader("Reviewer Decision")

        decision = st.radio(
            "Choose your decision",
            [
                "Approved",
                "Rejected",
                "Correction Required"
            ]
        )

        resolution = st.text_area(
            "Enter review reason and resolution",
            placeholder=(
                "Example: GSTIN was incorrect. "
                "Invoice returned to vendor for correction."
            )
        )

        if st.button("Submit Review", type="primary"):

            if not resolution.strip():

                st.warning(
                    "Please enter the review reason or resolution."
                )

            else:

                if decision == "Approved":
                    new_status = "Approved"

                elif decision == "Rejected":
                    new_status = "Rejected"

                else:
                    new_status = "Correction Required"

                update_invoice_status(invoice_id, new_status)

                if hindsight_available():

                    try:

                        save_vendor_issue(
                            vendor=vendor,
                            invoice_number=invoice_number,
                            issue=review["issue"],
                            resolution=decision + ". " + resolution
                        )

                        st.success(
                            "Reviewer decision saved to Hindsight!"
                        )

                    except Exception as error:

                        st.error(
                            "Invoice decision saved locally, "
                            f"but Hindsight storage failed: {error}"
                        )

                else:

                    st.warning(
                        "Decision saved in SQLite. "
                        "Hindsight memory is not connected yet."
                    )

                st.success(
                    f"Invoice status updated: {new_status}"
                )

                st.rerun()
