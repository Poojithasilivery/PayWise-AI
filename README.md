# PayWise AI – Intelligent Accounts Payable Agent

## 1. Project Overview

PayWise AI is an AI-powered Accounts Payable Agent designed to simplify invoice verification and identify potential invoice discrepancies.

It uses Python, Groq AI, and Hindsight long-term memory to analyze invoices, remember previous vendor issues, and assist human reviewers in making better decisions.

## 2. Problem Statement

Businesses process multiple invoices from different vendors. Manual invoice verification can result in:

- Incorrect invoice amounts.
- GST calculation mismatches.
- Missing or invalid purchase order information.
- Duplicate invoices.
- Repeated vendor-related errors.
- Time-consuming invoice review.

Traditional invoice-processing systems may identify individual errors but often lack the ability to remember previous vendor issues and their resolutions.

## 3. Proposed Solution

PayWise AI provides an intelligent invoice-review system that:

1. Accepts invoice PDFs.
2. Extracts important invoice details.
3. Validates invoice information.
4. Compares invoice amounts with purchase order details.
5. Uses Groq AI to explain findings and recommend actions.
6. Uses Hindsight to remember previous vendor issues and reviewer resolutions.
7. Helps reviewers make informed approval or correction decisions.

## 4. Key Features

### Invoice Processing
- Upload invoice PDF files.
- Extract vendor name, invoice number, invoice date, PO number, GSTIN, total amount, and GST amount.

### Invoice Validation
- Identify missing invoice fields.
- Detect potential invoice discrepancies.
- Check duplicate invoice records.
- Compare invoice amounts against entered purchase order information.

### AI-Powered Analysis
- Generate invoice summaries.
- Explain identified issues.
- Provide reviewer recommendations.
- Explain potential financial and tax-related risks.

### Hindsight Long-Term Memory
- Store confirmed vendor invoice issues.
- Remember reviewer decisions and resolutions.
- Retrieve previous vendor-related experiences.
- Highlight recurring vendor patterns during future invoice reviews.

### Approval Management
- Review processed invoices.
- Approve invoices or request corrections.
- Store reviewer decisions for future reference.

### Dashboard and Invoice History
- View invoice records.
- Monitor invoice statuses.
- Review vendor-related information.
- Access previous invoice processing results.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | User interface |
| SQLite | Structured invoice storage |
| PyMuPDF | PDF text extraction |
| Groq API | AI-powered invoice analysis |
| Hindsight | Long-term memory |
| Pandas | Data processing |
| Plotly | Data visualization |

## 6. How Hindsight Memory Works

Hindsight is the core memory component of PayWise AI.

It enables the system to use previous invoice-review experiences when analyzing future invoices.

**Working Process:**

1. An invoice is uploaded and processed.
2. The system identifies potential discrepancies.
3. A human reviewer confirms the issue and provides a resolution.
4. The confirmed issue and resolution are stored in Hindsight.
5. When another invoice arrives from the same vendor, the system recalls relevant previous memories.
6. Groq AI uses the retrieved information to provide contextual explanations and recommendations.

This helps PayWise AI recognize recurring vendor issues instead of analyzing every invoice without historical context.

## 7. Demonstration Scenario

### First Invoice – INV-101

- Vendor: ABC Technologies
- Invoice details are extracted.
- A discrepancy is identified during review.
- The reviewer requests a correction.
- The confirmed issue and resolution are stored in Hindsight.

### Second Invoice – INV-102

- The same vendor submits another invoice.
- PayWise AI processes the new invoice.
- Hindsight recalls previous vendor-related issues.
- The system highlights the vendor's history.
- The reviewer receives additional verification recommendations.

This demonstrates how previous experiences can improve future invoice reviews.

## 8. System Workflow

```text
Upload Invoice PDF
        |
        v
Extract Invoice Details
        |
        v
Validate Invoice Information
        |
        v
Compare Purchase Order Details
        |
        v
Retrieve Previous Vendor Memories
        |
        v
Groq AI Analysis
        |
        v
Display Findings and Risk
        |
        v
Human Reviewer Decision
        |
        v
Store Confirmed Issue and Resolution
        |
        v
Hindsight Long-Term Memory
```

## 9. Installation and Execution

### Prerequisites

- Python 3.10 or later
- Git
- Required API credentials for Groq and Hindsight

### Step 1: Clone the Repository

```bash
git clone https://github.com/Poojithasilivery/PayWise-AI.git
```

### Step 2: Navigate to the Project Folder

```bash
cd PayWise-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure API Credentials

Obtain your own API credentials from the respective service providers and configure them locally before running the application.

Never share or upload API keys, passwords, or private credentials to GitHub.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

## 10. Human-in-the-Loop Approach

PayWise AI supports human decision-making rather than automatically processing payments.

The system provides invoice findings, historical vendor information, and AI-generated recommendations. The final approval or correction decision remains with the human reviewer.

## 11. Future Enhancements

- Support for additional invoice formats.
- Improved extraction from scanned documents.
- Advanced vendor-risk analysis.
- Stronger purchase order verification.
- Integration with accounting and ERP systems.
- Enhanced invoice analytics and reporting.

## 12. Team

Developed by a two-member team as part of a hackathon project.

## 13. Disclaimer

PayWise AI is a prototype developed for demonstration purposes. Its validation results depend on extracted invoice information and configured rules. AI-generated recommendations are intended to assist human reviewers and should not replace final financial or tax verification.