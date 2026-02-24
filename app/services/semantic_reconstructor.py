from collections import Counter


class SemanticReconstructor:

    def __init__(self, layout_json):
        self.layout = layout_json

    def get_font_statistics(self):
        font_sizes = []

        for page in self.layout:
            for block in page["blocks"]:
                for line in block["lines"]:
                    for span in line["spans"]:
                        font_sizes.append(span["size"])

        unique_sizes = sorted(set(font_sizes), reverse=True)
        return unique_sizes

    def classify_span(self, span, font_hierarchy, previous_y=None, current_y=None):

        text = span["text"].strip()
        size = span["size"]
        is_bold = span.get("is_bold", False)

        # Rule 1: Largest font
        if size == font_hierarchy[0]:
            return "H1"

        # Rule 2: Bold + Short Text + No punctuation
        if is_bold and len(text.split()) <= 4 and ":" not in text:
            return "H2"

        # Rule 3: ALL CAPS short text
        if text.isupper() and len(text.split()) <= 5:
            return "H2"

        return "P"

    def reconstruct(self):
        font_hierarchy = self.get_font_statistics()
        structured_doc = []

        previous_y = None

        for page in self.layout:
            for block in page["blocks"]:
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue

                        current_y = span["bbox"][1]

                        element_type = self.classify_span(span, font_hierarchy)

                        # Detect paragraph break using vertical spacing
                        if previous_y and abs(current_y - previous_y) > 25:
                            structured_doc.append({"type": "LINE_BREAK"})

                        structured_doc.append({
                            "type": element_type,
                            "text": text
                        })

                        previous_y = current_y

        return structured_doc