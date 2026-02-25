import re


class ExperienceParser:

    DATE_RANGE_PATTERN = r"(\d{2}/\d{4})\s*[-–]\s*(\d{2}/\d{4}|Till Date|till date)"

    def parse(self, header_text):

        result = {
            "company": None,
            "role": None,
            "start_date": None,
            "end_date": None
        }

        # Extract date range
        date_match = re.search(self.DATE_RANGE_PATTERN, header_text, re.IGNORECASE)

        if date_match:
            result["start_date"] = date_match.group(1)
            result["end_date"] = date_match.group(2)

            header_text = header_text.replace(date_match.group(0), "").strip()

        # Remove accidental section words
        header_text = re.sub(
            r"\b(SKILL SET|CAREER TIMELINE|CERTIFICATIONS)\b",
            "",
            header_text,
            flags=re.IGNORECASE
        ).strip()

        # Split by pipe if exists
        if "|" in header_text:
            parts = [p.strip() for p in header_text.split("|") if p.strip()]
            if len(parts) >= 2:
                result["company"] = parts[0]
                result["role"] = parts[1]
                return result

        # Otherwise treat full line as company
        result["company"] = header_text

        return result