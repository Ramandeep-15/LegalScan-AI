from db import SessionLocal, save_scan

db = SessionLocal()
save_scan(db, "https://example.com/img1.jpg", "compliant",
          {"mrp": "199", "net_weight": "500g"}, [])
save_scan(db, "https://example.com/img2.jpg", "violation",
          {"mrp": "150"}, ["expiry_date", "batch_no"])
db.close()
print("Seeded successfully")