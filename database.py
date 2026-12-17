
import sqlite3

DB_NAME = "paywise.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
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

    conn.commit()
    conn.close()


def check_duplicate(vendor, invoice_number):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM invoices
        WHERE LOWER(TRIM(vendor)) = LOWER(TRIM(?))
        AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
    """, (vendor, invoice_number))

    result = cursor.fetchone()
    conn.close()

    return result is not None


def save_invoice(details):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO invoices
            (vendor, invoice_number, invoice_date, gstin,
             total_amount, gst_amount)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            details["Vendor"],
            details["Invoice Number"],
            details["Invoice Date"],
            details["GSTIN"],
            float(details["Total Amount"].replace(",", "")),
            float(details["GST Amount"].replace(",", ""))
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_all_invoices():
    conn = get_connection()

    cursor = conn.cursor()
    cursor.execute("""
        SELECT vendor, invoice_number, invoice_date,
               total_amount, status
        FROM invoices
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows
