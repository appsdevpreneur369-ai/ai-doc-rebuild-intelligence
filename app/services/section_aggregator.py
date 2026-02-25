from app.services.experience_parser import ExperienceParser


class SectionAggregator:

    def __init__(self):
        self.parser = ExperienceParser()

    def aggregate(self, classified_blocks):

        document = {
            "document_title": None,
            "sections": []
        }

        current_entry = None

        def get_or_create_section(name):
            for section in document["sections"]:
                if section["name"].upper() == name.upper():
                    return section

            new_section = {
                "name": name,
                "entries": []
            }
            document["sections"].append(new_section)
            return new_section

        for block in classified_blocks:

            text = block["text"]
            label = block["semantic_type"]

            # Document Title
            if label == "document_title":
                document["document_title"] = text
                continue

            # Section Heading
            if label == "section_heading":
                get_or_create_section(text)
                current_entry = None
                continue

            # Contact
            if label == "contact_info":
                contact_section = get_or_create_section("CONTACT")
                contact_section["entries"].append({
                    "header": text,
                    "bullets": []
                })
                continue

            # Skills
            if label == "skill":
                skill_section = get_or_create_section("SKILL SET")
                skill_section["entries"].append({
                    "header": text,
                    "bullets": []
                })
                continue

            # Certifications
            if label == "certification":
                cert_section = get_or_create_section("CERTIFICATIONS")
                cert_section["entries"].append({
                    "header": text,
                    "bullets": []
                })
                continue

            # Strict Experience Handling
            if label == "experience":

                timeline_section = get_or_create_section("CAREER TIMELINE")

                parsed = self.parser.parse(text)

                # Skip if no start_date found (safety guard)
                if not parsed["start_date"]:
                    continue

                current_entry = {
                    "company": parsed["company"],
                    "role": parsed["role"],
                    "start_date": parsed["start_date"],
                    "end_date": parsed["end_date"],
                    "bullets": []
                }

                timeline_section["entries"].append(current_entry)
                continue

            # Attach bullets
            if label == "list_item":
                if current_entry:
                    current_entry["bullets"].append(text)
                continue

        return document