import cv2
import numpy as np
import re
from paddleocr import PaddleOCR


class OCREngine:

    def __init__(self):
        # Initializing PaddleOCR v6 pipeline with textline orientation enabled
        self.ocr = PaddleOCR(
            lang="en",
            use_textline_orientation=True,
            text_det_thresh=0.3,
            text_det_box_thresh=0.5,
        )

        # RegEx to filter PDF viewer UI text
        self.ui_patterns = [
            r"automatic zoom", r"actual size", r"page fit", r"page width",
            r"^\d{2,3}%$"
        ]

    def preprocess_image(self, image):
        """Enhances image contrast and resizes for better OCR detection."""
        h, w = image.shape[:2]
        if max(h, w) < 2000:
            scale = 2000 / float(max(h, w))
            image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)

    def _is_ui_noise(self, text):
        clean = text.strip().lower()
        return any(re.search(p, clean) for p in self.ui_patterns)

    def extract_text(self, image_path):
        raw_image = cv2.imread(image_path)
        if raw_image is None:
            raise ValueError("Could not read the image.")

        processed_image = self.preprocess_image(raw_image)

        # PaddleOCR v6 API call: predict() without 'cls' parameter
        results = self.ocr.predict(processed_image)

        ocr_text = []
        ocr_boxes = []

        for res in results:
            # Handle both dictionary output and object attributes in PaddleOCR v6
            data = res.json if hasattr(res, "json") else res
            if callable(data):
                data = data()

            if isinstance(data, dict):
                res_data = data.get("res", data)
                texts = res_data.get("rec_texts", [])
                scores = res_data.get("rec_scores", [])
                boxes = res_data.get("rec_polys", [])
            else:
                continue

            for i, text in enumerate(texts):
                confidence = scores[i] if i < len(scores) else 0.0
                box = boxes[i] if i < len(boxes) else None

                if box is None or float(confidence) < 0.45:
                    continue

                if self._is_ui_noise(text):
                    continue

                ocr_text.append({
                    "text": text,
                    "confidence": float(confidence)
                })

                ocr_boxes.append({
                    "text": text,
                    "confidence": float(confidence),
                    "bounding_box": box
                })

        return {
            "text": ocr_text,
            "boxes": ocr_boxes
        }

    def draw_boxes(self, image_path, ocr_boxes, output_path):
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Could not read the image.")

        for item in ocr_boxes:
            box = item["bounding_box"]
            if box is None:
                continue

            box = np.array(box, dtype=np.int32)
            cv2.polylines(image, [box], True, (0, 255, 0), 2)

        cv2.imwrite(output_path, image)
        return len(ocr_boxes)


if __name__ == "__main__":
    engine = OCREngine()
    image_path = "processed_product.jpeg"

    result = engine.extract_text(image_path)

    print("\nCleaned Detected Text:\n")
    for item in result["text"]:
        print(f"{item['text']} -> {round(item['confidence'], 2)}")

    regions = engine.draw_boxes(image_path, result["boxes"], "ocr_result.jpg")
    print(f"\nFinal useful text regions: {regions}")