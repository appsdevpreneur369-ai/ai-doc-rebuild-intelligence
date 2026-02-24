import ollama
import re


class LLMClassifier:

    ALLOWED_LABELS = {
        "contact_info",
        "experience",
        "skill",
        "certification",
        "award",
        "transaction",
        "generic",
        "unknown",
        "document_title",
        "section_heading",
        "list_item"
    }

    def __init__(self, model_name="phi3"):
        self.model = model_name

    def classify_blocks(self, blocks):

        results = []

        for block in blocks:

            text = block["text"].strip()
            block_type = block["type"]
            font_size = block["font_size"]

            # ==========================
            # 🔥 RULE SHORTCUTS FIRST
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
            if text.isupper() and len(text.split()) <= 4:
                results.append({
                    "text": text,
                    "semantic_type": "section_heading"
                })
                continue

            # 4️⃣ Email detection
            if re.search(r"\S+@\S+\.\S+", text):
                results.append({
                    "text": text,
                    "semantic_type": "contact_info"
                })
                continue

            # 5️⃣ Phone detection
            if re.search(r"\+?\d[\d\s\-]{7,}", text):
                results.append({
                    "text": text,
                    "semantic_type": "contact_info"
                })
                continue

            # ==========================
            # 🔥 MINIMAL LLM CALL
            # ==========================

            prompt = (
                "Choose ONE label exactly from this list:\n"
                "[contact_info, experience, skill, certification, award, transaction, generic, unknown]\n\n"
                f"Text: {text}\n\n"
                "Answer with ONLY the exact label."
            )

            response = ollama.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={
                    "temperature": 0,
                    "num_predict": 3  # keep very small for speed
                }
            )

            semantic_type = response["message"]["content"].strip().lower()
            semantic_type = semantic_type.split()[0]

            # 🔥 HARD VALIDATION
            if semantic_type not in self.ALLOWED_LABELS:
                semantic_type = "unknown"

            results.append({
                "text": text,
                "semantic_type": semantic_type
            })

        return results