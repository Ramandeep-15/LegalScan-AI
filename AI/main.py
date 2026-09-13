from AI.ocr import OCREngine
from RuleEngine import RuleEngine
from ComplianceReport import ComplianceReport
import json

IMAGE_PATH = "processed_product.jpeg"

ocr_engine = OCREngine()

ocr_result = ocr_engine.extract_text(
    IMAGE_PATH
)

ocr_text = "\n".join(
    item["text"]
    for item in ocr_result["text"]
)

print("\nOCR TEXT:\n")
print(ocr_text)

rule_engine = RuleEngine(
    "RuleEngine.json"
)

result = rule_engine.evaluate(
    ocr_text=ocr_text,
    ocr_boxes=ocr_result["boxes"],
    commodity_category="food",
    is_imported=False,
    is_perishable=True
)

final_result = result.to_dict()

print("\nFINAL COMPLIANCE RESULT:\n")

print(
    json.dumps(
        final_result,
        indent=2,
        ensure_ascii=False
    )
)

with open("result.json", "w") as file:
    json.dump(
        final_result,
        file,
        indent=2,
        ensure_ascii=False
    )

report = ComplianceReport(
    "compliance_report.pdf"
)

report.generate(final_result)

print("\nCompliance report generated successfully.")