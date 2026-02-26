from app.services.experience_parser import ExperienceParser
from app.services.date_utils import DateUtils
from app.intelligence.resume_analytics import ResumeAnalytics
from app.intelligence.skill_analytics import SkillAnalytics
from app.intelligence.resume_scoring import ResumeScoring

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

        # --------------------------------------------------
        # 🔹 MAIN BLOCK LOOP
        # --------------------------------------------------

        for block in classified_blocks:

            text = block["text"].strip()
            label = block["semantic_type"]

            # 1️⃣ Document Title
            if label == "document_title":
                document["document_title"] = text
                continue

            # 2️⃣ Section Heading
            if label == "section_heading":
                get_or_create_section(text)
                current_entry = None
                continue

            # 3️⃣ Contact
            if label == "contact_info":
                contact_section = get_or_create_section("CONTACT")
                contact_section["entries"].append({
                    "header": text,
                    "bullets": []
                })
                continue

            # 4️⃣ Skills
            if label == "skill":
                skill_section = get_or_create_section("SKILL SET")
                skill_section["entries"].append({
                    "header": text,
                    "bullets": []
                })
                continue

            # 5️⃣ Certifications
            if label == "certification":
                cert_section = get_or_create_section("CERTIFICATIONS")
                cert_section["entries"].append({
                    "header": text,
                    "bullets": []
                })
                continue

            # --------------------------------------------------
            # 6️⃣ STRICT EXPERIENCE HANDLING
            # --------------------------------------------------
            if label == "experience":

                parsed = self.parser.parse(text)

                # Must have valid start date
                if not parsed["start_date"]:
                    continue

                # Must have valid company
                if not parsed["company"]:
                    continue

                # Reject garbage company names
                invalid_tokens = ["|", "&", "Swagger", "persistence", ".", "CAREER"]
                if any(token in parsed["company"] for token in invalid_tokens):
                    continue

                timeline_section = get_or_create_section("CAREER TIMELINE")

                # Normalize dates
                normalized_start = DateUtils.normalize_date(parsed["start_date"])
                normalized_end = DateUtils.normalize_date(parsed["end_date"])

                # Duration
                duration = DateUtils.months_between(
                    normalized_start,
                    normalized_end
                )

                current_entry = {
                    "company": parsed["company"].strip(),
                    "role": parsed["role"],
                    "start_date": normalized_start,
                    "end_date": normalized_end,
                    "duration_months": duration,
                    "bullets": []
                }

                timeline_section["entries"].append(current_entry)
                continue

            # 7️⃣ Attach Bullets
            if label == "list_item":
                if current_entry:
                    current_entry["bullets"].append(text)
                continue

        # --------------------------------------------------
        # 🔥 POST PROCESSING (CLEAN + INTELLIGENCE)
        # --------------------------------------------------

        for section in document["sections"]:

            if section["name"] == "CAREER TIMELINE":

                # 🔹 Remove entries without company
                section["entries"] = [
                    e for e in section["entries"]
                    if e.get("company")
                ]

                # 🔹 Sort descending by start date
                section["entries"].sort(
                    key=lambda x: x["start_date"] or "",
                    reverse=True
                )

                # --------------------------------------------------
                # 🔥 MERGE SAME COMPANY + SAME PERIOD
                # --------------------------------------------------
                merged_entries = []

                for entry in section["entries"]:
                    found = False

                    for existing in merged_entries:
                        if (
                            existing["company"] == entry["company"]
                            and existing["start_date"] == entry["start_date"]
                            and existing["end_date"] == entry["end_date"]
                        ):
                            existing["bullets"].extend(entry["bullets"])
                            found = True
                            break

                    if not found:
                        merged_entries.append(entry)

                section["entries"] = merged_entries

                entries = section["entries"]

                # --------------------------------------------------
                # 🔥 ANALYTICS
                # --------------------------------------------------

                total_months = ResumeAnalytics.calculate_total_experience(entries)
                gaps = ResumeAnalytics.calculate_gaps(entries)
                stability = ResumeAnalytics.stability_metrics(entries)

                career_analytics = {
                    "total_months": total_months,
                    "total_years": round(total_months / 12, 2),
                    "gaps_detected": gaps,
                    "stability_metrics": stability
                }


                career_summary = ResumeAnalytics.generate_career_summary(
                    entries,
                    career_analytics
                )

                document["career_analytics"] = career_analytics
                document["career_summary"] = career_summary

                # -----------------------------------------
                # 🔥 SKILL INTELLIGENCE
                # -----------------------------------------

                skill_counter = SkillAnalytics.extract_skills(entries)
                skill_analysis = SkillAnalytics.categorize_skills(skill_counter)

                document["skill_analytics"] = skill_analysis

                # -----------------------------------------
                # 🔥 RESUME SCORING
                # -----------------------------------------

                resume_score = ResumeScoring.generate_score(document)
                document["resume_score"] = resume_score

        return document