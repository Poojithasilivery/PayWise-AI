import sqlite3

DB_NAME = "paywise.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT NOT NULL,
            invoice_number TEXT NOT NULL,
            invoice_date TEXT,
            gstin TEXT,
            total_amount REAL,
            gst_amount REAL,
            status TEXT DEFAULT 'Pending',
            UNIQUE(vendor, invoice_number)
        )
    """)

    existing = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(invoices)").fetchall()
    }

    new_columns = {
        "po_number": "TEXT",
        "po_vendor": "TEXT",
        "po_amount": "REAL",
        "risk_score": "INTEGER DEFAULT 0",
        "risk_level": "TEXT DEFAULT 'Low'",
        "findings": "TEXT"
    }

    for column, definition in new_columns.items():
        if column not in existing:
            conn.execute(
                f"ALTER TABLE invoices ADD COLUMN {column} {definition}"
            )

    conn.commit()
    conn.close()


def check_duplicate(vendor, invoice_number):
    if not vendor or not invoice_number:
        return False

    conn = get_connection()

    result = conn.execute("""
        SELECT id
        FROM invoices
        WHERE LOWER(TRIM(vendor)) = LOWER(TRIM(?))
        AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
    """, (vendor, invoice_number)).fetchone()

    conn.close()
    return result is not None


def convert_amount(value):
    if value is None or str(value).strip() in ("", "Not found"):
        return None

    try:
        return float(
            str(value).replace(",", "").replace("₹", "").strip()
        )
    except (ValueError, TypeError):
        return None


def save_invoice(details, po_details=None, risk=None, findings=None):
    vendor = details.get("Vendor", "Not found")
    invoice_number = details.get("Invoice Number", "Not found")

    if vendor == "Not found" or invoice_number == "Not found":
        return False

    po_details = po_details or {}
    risk = risk or {}

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO invoices (
                vendor, invoice_number, invoice_date, gstin,
                total_amount, gst_amount, po_number, po_vendor,
                po_amount, risk_score, risk_level, findings
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            vendor.strip(),
            invoice_number.strip(),
            details.get("Invoice Date"),
            details.get("GSTIN"),
            convert_amount(details.get("Total Amount")),
            convert_amount(details.get("GST Amount")),
            po_details.get("po_number"),
            po_details.get("po_vendor"),
            convert_amount(po_details.get("po_amount")),
            risk.get("score", 0),
            risk.get("level", "Low"),
            "\n".join(findings or [])
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_invoice_records():
    conn = get_connection()

    rows = conn.execute("""
        SELECT id, vendor, invoice_number, invoice_date,
               total_amount, status, risk_score, risk_level,
               po_number, findings
        FROM invoices
        ORDER BY id DESC
    """).fetchall()

    conn.close()
    return [tuple(row) for row in rows]


def get_all_invoices():
    return get_invoice_records()


def update_invoice_status(invoice_id, status):
    conn = get_connection()

    conn.execute("""
        UPDATE invoices
        SET status = ?
        WHERE id = ?
    """, (status, invoice_id))

    conn.commit()
    conn.close()