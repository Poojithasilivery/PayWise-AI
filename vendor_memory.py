
import sqlite3

# Connect to database
conn = sqlite3.connect("vendor_memory.db")
cursor = conn.cursor()

# Create vendor memory table
cursor.execute("""
CREATE TABLE IF NOT EXISTS vendor_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor TEXT,
    invoice TEXT,
    issue TEXT,
    resolution TEXT
)
""")

# Remove existing duplicate records
cursor.execute("""
DELETE FROM vendor_issues
WHERE id NOT IN (
    SELECT MIN(id)
    FROM vendor_issues
    GROUP BY vendor, invoice
)
""")

# Prevent duplicate invoices for the same vendor
cursor.execute("""
CREATE UNIQUE INDEX IF NOT EXISTS unique_vendor_invoice
ON vendor_issues(vendor, invoice)
""")

conn.commit()


# Save vendor issue
def save_issue(vendor, invoice, issue, resolution):
    cursor.execute("""
        INSERT OR IGNORE INTO vendor_issues
        (vendor, invoice, issue, resolution)
        VALUES (?, ?, ?, ?)
    """, (vendor, invoice, issue, resolution))

    conn.commit()
    print(f"Issue saved or already exists for {vendor}!")


# Retrieve vendor history
def recall_history(vendor):
    cursor.execute("""
        SELECT invoice, issue, resolution
        FROM vendor_issues
        WHERE vendor = ?
    """, (vendor,))

    records = cursor.fetchall()

    print(f"\nPrevious history for {vendor}:")

    if records:
        for invoice, issue, resolution in records:
            print("Invoice:", invoice)
            print("Issue:", issue)
            print("Resolution:", resolution)
            print("-------------------------")
    else:
        print("No previous history found.")


# Main program
if __name__ == "__main__":

    # Vendor 1
    save_issue(
        "ABC Technologies",
        "INV001",
        "Incorrect GST amount",
        "Correction requested"
    )

    # Vendor 2
    save_issue(
        "XYZ Solutions",
        "INV002",
        "Incorrect invoice total",
        "Payment put on hold"
    )

    # Retrieve both vendor histories
    recall_history("ABC Technologies")
    recall_history("XYZ Solutions")

    # Demonstrate duplicate prevention
    print("\nTesting duplicate invoice:")
    save_issue(
        "ABC Technologies",
        "INV001",
        "Incorrect GST amount",
        "Correction requested"
    )

conn.close()
