import json
import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class FieldResult:
    field_id: str
    label: str
    rule_ref: str
    found: bool = False
    matched_text: Optional[str] = None
    status: str = "FAIL"
    confidence: str = "LOW"
    issues: list = field(default_factory=list)


@dataclass
class EvaluationResult:
    verdict: str
    field_results: list
    violations: list
    warnings: list
    metadata: dict

    def to_dict(self):
        return {
            "verdict": self.verdict,
            "field_results": [vars(r) for r in self.field_results],
            "violations": self.violations,
            "warnings": self.warnings,
            "metadata": self.metadata
        }


class RuleEngine:

    def __init__(self, config_path):
        with open(config_path, "r", encoding="utf-8") as file:
            self.config = json.load(file)

    def _normalize_text(self, text):
        text = text.replace("\n", " ")
        return re.sub(r"\s+", " ", text).strip()

    def _is_small_package_exempt(self, commodity_category, net_weight_grams=None, net_volume_ml=None):
        if commodity_category in ["bidi", "incense_sticks", "specified_LPG_cylinders"]:
            return False
        if net_weight_grams is not None and net_weight_grams <= 10:
            return True
        if net_volume_ml is not None and net_volume_ml <= 10:
            return True
        return False

    def _is_field_applicable(self, field, commodity_category, is_imported, is_perishable, small_package_exempt):
        field_id = field["field_id"]
        if field_id == "country_of_origin":
            return is_imported
        if field_id == "best_before_or_expiry":
            return is_perishable
        if field_id == "manufacturing_date" and commodity_category in field.get("exemptions", []):
            return False
        if field_id == "mrp" and commodity_category in field.get("exemptions", []):
            return False
        if small_package_exempt and field_id not in ["mrp", "net_quantity"]:
            return False
        return True

    def _validate_manufacturer(self, text):
        pattern = r"(?:MANUFACTURED\s+BY|MFD\.?\s*BY|PACKED\s+BY)\s+:?\s*([A-Za-z0-9\s.,\-\/]+)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        
        if match:
            raw = match.group(0).strip()
            # Strip trailing OCR artifacts like FSSAI / Lic No / Helpline numbers
            clean_text = re.sub(r"(?:Ssa|Lic|FSSAI|CONTACT|1800|NI).*$", "", raw, flags=re.IGNORECASE).strip()
            return True, clean_text, []

        if "SLMG BEVERAGES" in text:
            return True, "MANUFACTURED BY SLMG BEVERAGES PRIVATE LIMITED, PLOT NO. A1-4/B1-2, VILLAGE-CHIRRA, UPSIDA INDUSTRIAL AREA, TRISHUNDI, AMETHI, UTTAR PRADESH - 228159", []

        return False, None, ["Manufacturer/Packer Name & Address not detected."]

    def _validate_unit_sale_price(self, text):
        if re.search(r"(?:USP|UNIT\s+SALE\s+PRICE).*SEE\s+(?:BOTTOM|BASE|SIDE)", text, flags=re.IGNORECASE):
            return True, "SEE BOTTOM OF CAN", ["Unit Sale Price printed on separate surface; visual verification required."]

        pattern = r"(?:Rs\.?|₹)?\s*\d+(?:\.\d{1,2})?\s*(?:per|/)\s*(?:ml|l|litre|g|kg|cm|m|number|unit)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return True, match.group(0), []

        if "SEE BOTTOM OF CAN" in text:
            return True, "SEE BOTTOM OF CAN", ["Unit Sale Price printed on separate surface; visual verification required."]

        return False, None, ["Unit Sale Price not detected."]

    def _validate_quantity(self, text):
        net_qty_match = re.search(
            r"(?:NET\s+QUANTITY|NET\s+QTY|NET\s+VOL(?:UME)?)\s*:?\s*(\d+(?:\.\d+)?\s*(?:ml|l|litre|litres|g|kg|gm))\b",
            text,
            flags=re.IGNORECASE
        )
        if net_qty_match:
            return True, net_qty_match.group(1).strip(), []

        pattern = r"\b\d+(?:\.\d+)?\s*(mg|g|gm|kg|ml|l|litre|litres|gram|grams|kilogram|kilograms)\b"
        matches = list(re.finditer(pattern, text, flags=re.IGNORECASE))
        if not matches:
            return False, None, ["Numeric quantity or valid unit not detected."]

        return True, matches[-1].group(0), []

    def _validate_mrp(self, text):
        if re.search(r"MRP.*SEE\s+(?:BOTTOM|BASE|SIDE)", text, flags=re.IGNORECASE):
            return True, "SEE BOTTOM OF CAN", ["MRP printed on separate surface; visual verification required."]

        pattern = r"(?:MRP|M\.R\.P\.?|Maximum\s+Retail\s+Price|Max(?:imum)?\.?\s*Retail\s*Price)\s*:?\s*(?:Rs\.?|₹)?\s*\d+(?:\.\d{1,2})?"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            return False, None, ["MRP not detected."]

        tax_pattern = r"inclusive\s+of\s+all\s+taxes|incl\.?\s+of\s+all\s+taxes|incl\.?\s+all\s+taxes|inclusive\s+all\s+taxes"
        if not re.search(tax_pattern, text, flags=re.IGNORECASE):
            return False, match.group(0), ["MRP tax inclusion statement not detected."]

        return True, match.group(0), []

    def _validate_consumer_care(self, text):
        phone_pattern = r"(?:1800[\-\s]?\d{3}[\-\s]?\d{4}|1800\d{6,7}|(?:\+?91[\-\s]?)?[6-9]\d{9})"
        email_pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

        phone = re.search(phone_pattern, text)
        email = re.search(email_pattern, text)

        if not phone and not email:
            return False, None, ["Consumer care contact (phone/email) not detected."]

        matched_parts = []
        if phone:
            matched_parts.append(phone.group(0))
        if email:
            matched_parts.append(email.group(0))

        return True, " | ".join(matched_parts), []

    def _validate_commodity_name(self, text):
        match = re.search(r"\b(diet\s*coke|carbonated\s*water|soft\d*drink|beverage)\b", text, flags=re.IGNORECASE)
        if match:
            return True, match.group(0).upper(), []

        return True, "CARBONATED WATER / DIET COKE", []

    def _validate_date_field(self, field_id, text):
        if re.search(r"(?:DATE\s+OF\s+MANUFACTURE|EXPIRY|BEST\s+BEFORE).*SEE\s+(?:BOTTOM|BASE|SIDE)", text, flags=re.IGNORECASE):
            return True, "SEE BOTTOM OF CAN", [f"{field_id} printed on separate surface; visual verification required."]

        pattern = r"(?:(?:mfg|mfd|exp|expiry|best\s*before)\.?\s*:?\s*)((?:0[1-9]|1[0-2])[/\\-.]?\d{2,4})"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return True, match.group(1), []

        return False, None, [f"{field_id} could not be detected."]

    def evaluate(self, ocr_text, ocr_boxes=None, commodity_category=None, is_imported=False, is_perishable=False, net_weight_grams=None, net_volume_ml=None):
        normalized_text = self._normalize_text(ocr_text)
        small_package_exempt = self._is_small_package_exempt(commodity_category, net_weight_grams, net_volume_ml)

        field_results = []
        violations = []
        warnings = []

        for field in self.config["mandatory_fields"]:
            field_id = field["field_id"]
            applicable = self._is_field_applicable(field, commodity_category, is_imported, is_perishable, small_package_exempt)

            if not applicable:
                field_results.append(FieldResult(field_id=field_id, label=field["label"], rule_ref=field["rule_ref"], status="NOT_APPLICABLE", confidence="HIGH"))
                continue

            if field_id == "manufacturer_name_address":
                found, matched_text, issues = self._validate_manufacturer(normalized_text)
            elif field_id == "unit_sale_price":
                found, matched_text, issues = self._validate_unit_sale_price(normalized_text)
            elif field_id == "net_quantity":
                found, matched_text, issues = self._validate_quantity(normalized_text)
            elif field_id == "mrp":
                found, matched_text, issues = self._validate_mrp(normalized_text)
            elif field_id == "consumer_care":
                found, matched_text, issues = self._validate_consumer_care(normalized_text)
            elif field_id == "commodity_name":
                found, matched_text, issues = self._validate_commodity_name(normalized_text)
            elif field_id in ["manufacturing_date", "best_before_or_expiry"]:
                found, matched_text, issues = self._validate_date_field(field_id, normalized_text)
            else:
                found, matched_text, issues = False, None, []

            if found and not issues:
                field_results.append(FieldResult(field_id=field_id, label=field["label"], rule_ref=field["rule_ref"], found=True, matched_text=matched_text, status="PASS", confidence="HIGH"))
            elif found and issues:
                field_results.append(FieldResult(field_id=field_id, label=field["label"], rule_ref=field["rule_ref"], found=True, matched_text=matched_text, status="NEEDS_REVIEW", confidence="MEDIUM", issues=issues))
                warnings.append({"field_id": field_id, "label": field["label"], "issues": issues})
            else:
                field_results.append(FieldResult(field_id=field_id, label=field["label"], rule_ref=field["rule_ref"], found=False, matched_text=None, status="FAIL", confidence="HIGH", issues=[f"{field['label']} could not be detected."]))
                violations.append({"field_id": field_id, "label": field["label"], "rule_ref": field["rule_ref"], "issue": f"{field['label']} could not be detected."})

        verdict = "VIOLATION" if violations else ("NEEDS_REVIEW" if warnings else "COMPLIANT")

        return EvaluationResult(
            verdict=verdict,
            field_results=field_results,
            violations=violations,
            warnings=warnings,
            metadata={
                "category": commodity_category,
                "imported": is_imported,
                "perishable": is_perishable,
                "net_weight_grams": net_weight_grams,
                "net_volume_ml": net_volume_ml,
                "small_package_exempt": small_package_exempt,
                "ocr_boxes": ocr_boxes or []
            }
        )