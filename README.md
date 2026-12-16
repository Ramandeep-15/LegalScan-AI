# LegalScan AI

A prototype web application for screening packaged commodity labels against mandatory declarations under the **Legal Metrology (Packaged Commodities) Rules, 2011** using image preprocessing, OCR, and rule-based checks[cite: 2, 4, 5, 6].

## Overview

Inspectors, consumers, and businesses often have to manually check packaged goods and product labels for statutory declarations and compliance[cite: 4, 5, 7]. **LegalScan AI** provides a prototype workflow to capture or upload package images, extract text from labels, evaluate compliance rules, and view or download evidence reports[cite: 4, 5].

## Key Features (Prototype)

* Multi-panel photo capture and image upload supporting physical packaging and product listings
* Image preprocessing using OpenCV (including cylindrical unwarping and CLAHE glare reduction) to improve readability on curved or reflective surfaces
* Text extraction via Tesseract OCR and rule-based compliance checking against Legal Metrology (Packaged Commodities) Rules, 2011 (pass/violation status)
* Consumer and Inspector views with searchable scan history and downloadable PDF evidence reports[cite: 2, 4, 5, 6]

## Tech Stack

* **Frontend:** React.js, CSS3, Vite 6[cite: 4]
* **Backend:** Python, FastAPI, Uvicorn, JWT, ReportLab[cite: 4, 5]
* **Image & Text Processing:** OpenCV, Tesseract OCR, NLP, NumPy[cite: 4, 5, 6]
* **Database & ORM:** PostgreSQL (Supabase), SQLAlchemy[cite: 4]
* **Containerization:** Docker[cite: 4]

## Workflow

1. **Upload / Capture:** Capture or upload a packaged commodity image[cite: 4, 5].
2. **Preprocess & Extract:** Clean/unwarp the image and extract label text with OCR[cite: 4, 5, 6].
3. **Validate Rules:** Check extracted declarations against Legal Metrology (Packaged Commodities) Rules, 2011[cite: 4, 5].
4. **Review & Export:** View pass/violation results and generate a PDF evidence report[cite: 4, 5, 6].

## Team

* **Team:** Team 6 Bits (`SW-27`)[cite: 1, 2]
* **Contributors:** Raman Deep Kaur and team[cite: 1, 2]
