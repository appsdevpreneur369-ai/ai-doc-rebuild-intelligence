import ollama
import re


class LLMClassifier:

    ALLOWED_LABELS = {
        "contact_info",
        "skill",
        "certification",
        "award",
        "generic",
        "unknown",
        "document_title",
        "section_heading",
        "list_item",
        "experience"
    }

    DATE_RANGE_PATTERN = r"\d{2}/\d{4}\s*[-–]\s*(\d{2}/\d{4}|Till Date|till date)"

    def __init__(self, model_name="phi3"):
        self.model = model_name

    def classify_blocks(self, blocks):

        results = []

        for block in blocks:

            text = block["text"].strip()
            block_type = block["type"]
            font_size = block["font_size"]

            # ==========================
            # 🔥 STRICT RULE ENGINE FIRST
            # ==========================

            # 1️⃣ List items
            if block_type == "list_item":
                results.append({
                    "text": text,
                    "semantic_type": "list_item"
                })
                continue

            # 2️⃣ Large font → document title
            if font_size > 14:
                results.append({
                    "text": text,
                    "semantic_type": "document_title"
                })
                continue

            # 3️⃣ ALL CAPS short → section heading
            if text.isupper() and len(text.split()) <= 4 and len(text) < 40:
                results.append({
                    "text": text,
                    "semantic_type": "section_heading"
                })
                continue

            # 4️⃣ STRICT Experience Detection (DATE RANGE ONLY)
            if re.search(self.DATE_RANGE_PATTERN, text):
                results.append({
                    "text": text,
                    "semantic_type": "experience"
                })
                continue

            # 5️⃣ Email detection
            if re.search(r"\S+@\S+\.\S+", text):
                results.append({
                    "text": text,
                    "semantic_type": "contact_info"
                })
                continue

            # 6️⃣ Strict phone detection
            if re.search(r"^\s*(Mob|Mobile|Phone)?[:\-]?\s*\+?\d[\d\s\-]{7,}\s*$", text, re.IGNORECASE):
                results.append({
                    "text": text,
                    "semantic_type": "contact_info"
                })
                continue
            # Certification rule (strong)
            # Strong certification rule
            if re.search(r"\bCertified\b", text, re.IGNORECASE):
                results.append({
                    "text": text,
                    "semantic_type": "certification"
                })
                continue
            if re.search(r"\b(Award|Best|Excellence|Achievement)\b", text, re.IGNORECASE):
                results.append({
                    "text": text,
                    "semantic_type": "award"
                })
                continue
            # ==========================
            # 🔥 LLM FOR AMBIGUOUS ONLY
            # ==========================

            prompt = (
                "Choose ONE label exactly from this list:\n"
                "[skill, award, generic, unknown]\n\n"
                f"Text: {text}\n\n"
                "Answer with ONLY the exact label."
            )

            response = ollama.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={
                    "temperature": 0,
                    "num_predict": 3
                }
            )

            semantic_type = response["message"]["content"].strip().lower()
            semantic_type = semantic_type.split()[0]

            if semantic_type not in self.ALLOWED_LABELS:
                semantic_type = "unknown"

            results.append({
                "text": text,
                "semantic_type": semantic_type
            })

        return results