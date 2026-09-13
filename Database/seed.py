from db import SessionLocal, save_scan

db = SessionLocal()

# Fully compliant scan
save_scan(db, "https://example.com/img1.jpg", "compliant",
           {
               "mrp": "199",
               "net_weight": "500g",
               "manufacturing_date": "01/2026",
               "expiry_date": "01/2028",
               "batch_no": "B2601",
               "customer_care": "1800-123-4567"
           }, [])

# Missing expiry date and batch number
save_scan(db, "https://example.com/img2.jpg", "violation",
           {
               "mrp": "150",
               "net_weight": "250g",
               "manufacturing_date": "03/2026",
               "customer_care": "1800-987-6543"
           },
           ["expiry_date", "batch_no"])

# Missing MRP entirely (common real-world OCR failure — glare over price)
save_scan(db, "https://example.com/img3.jpg", "violation",
           {
               "net_weight": "1kg",
               "manufacturing_date": "02/2026",
               "expiry_date": "02/2027",
               "batch_no": "B0226",
               "customer_care": "1800-555-0199"
           },
           ["mrp"])

# Fully compliant, different product size
save_scan(db, "https://example.com/img4.jpg", "compliant",
           {
               "mrp": "45",
               "net_weight": "100g",
               "manufacturing_date": "05/2026",
               "expiry_date": "05/2027",
               "batch_no": "B0526",
               "customer_care": "1800-111-2222"
           }, [])

# Missing customer care number only
save_scan(db, "https://example.com/img5.jpg", "violation",
           {
               "mrp": "299",
               "net_weight": "750ml",
               "manufacturing_date": "04/2026",
               "expiry_date": "04/2028",
               "batch_no": "B0426"
           },
           ["customer_care"])

db.close()
print("Seeded 5 scans successfully")