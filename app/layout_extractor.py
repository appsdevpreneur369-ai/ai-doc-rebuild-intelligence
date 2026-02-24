import fitz  # PyMuPDF
import json
from pathlib import Path


class PDFLayoutExtractor:

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    def extract(self):
        doc = fitz.open(self.pdf_path)
        structured_output = []

        for page_number, page in enumerate(doc):
            page_dict = {
                "page_number": page_number + 1,
                "width": page.rect.width,
                "height": page.rect.height,
                "blocks": []
            }

            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if block["type"] != 0:
                    continue  # Skip images

                block_data = {
                    "bbox": block["bbox"],
                    "lines": []
                }

                for line in block["lines"]:
                    line_data = {"spans": []}

                    for span in line["spans"]:
                        span_data = {
                            "text": span["text"],
                            "font": span["font"],
                            "size": span["size"],
                            "flags": span["flags"],
                            "bbox": span["bbox"],
                            "is_bold": bool(span["flags"] & 2),
                            "is_italic": bool(span["flags"] & 1),
                        }

                        line_data["spans"].append(span_data)

                    block_data["lines"].append(line_data)

                page_dict["blocks"].append(block_data)

            structured_output.append(page_dict)

        return structured_output

    def save_to_json(self, output_path="layout_output.json"):
        structured_data = self.extract()

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(structured_data, f, indent=4)

        print(f"✅ Layout JSON saved to {output_path}")


# ✅ MUST BE OUTSIDE CLASS (NO INDENTATION)
if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent
    pdf_path = BASE_DIR / "data" / "sunil.pdf"

    extractor = PDFLayoutExtractor(str(pdf_path))
    extractor.save_to_json()