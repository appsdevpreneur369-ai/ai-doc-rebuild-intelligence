class BlockClusterEngine:

    def __init__(self, layout_data, y_tolerance=5):
        self.layout = layout_data
        self.y_tolerance = y_tolerance

    # 1️⃣ Extract spans and normalize Y globally
    def extract_spans(self):
        spans = []
        cumulative_height = 0

        for page in self.layout:
            page_height = page["height"]

            for block in page["blocks"]:
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue

                        spans.append({
                            "text": text,
                            "x": span["bbox"][0],
                            # 🔥 GLOBAL Y (IMPORTANT)
                            "y": cumulative_height + span["bbox"][1],
                            "font_size": span["size"],
                            "is_bold": span.get("is_bold", False)
                        })

            cumulative_height += page_height

        return spans


    # 2️⃣ Cluster spans into rows
    def cluster_rows(self):
        spans = self.extract_spans()

        # 🔥 SORT MUST BE HERE
        spans.sort(key=lambda s: (round(s["y"]), s["x"]))

        rows = []
        current_row = []
        last_y = None

        for span in spans:
            if last_y is None:
                current_row.append(span)
                last_y = span["y"]
                continue

            if abs(span["y"] - last_y) <= self.y_tolerance:
                current_row.append(span)
            else:
                rows.append(current_row)
                current_row = [span]

            last_y = span["y"]

        if current_row:
            rows.append(current_row)

        return rows


    # 3️⃣ Convert rows into logical blocks
    def build_blocks(self):
        rows = self.cluster_rows()
        blocks = []

        for row in rows:
            row.sort(key=lambda s: s["x"])  # left-to-right within row
            text_line = " ".join([s["text"] for s in row])

            max_font = max(s["font_size"] for s in row)
            bold_present = any(s["is_bold"] for s in row)

            block_type = "paragraph"

            if bold_present and len(text_line.split()) <= 6:
                block_type = "heading"

            if text_line.startswith("•") or text_line.startswith(""):
                block_type = "list_item"

            blocks.append({
                "type": block_type,
                "text": text_line,
                "font_size": max_font
            })

        return blocks