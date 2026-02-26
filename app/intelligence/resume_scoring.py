class ResumeScoring:

    @staticmethod
    def score_experience(total_years):
        if total_years >= 12:
            return 30
        elif total_years >= 8:
            return 24
        elif total_years >= 5:
            return 18
        else:
            return 10

    @staticmethod
    def score_skill_depth(total_unique_skills):
        if total_unique_skills >= 15:
            return 25
        elif total_unique_skills >= 10:
            return 18
        else:
            return 10

    @staticmethod
    def score_stability(avg_tenure_months):
        if avg_tenure_months >= 24:
            return 15
        elif avg_tenure_months >= 12:
            return 10
        else:
            return 5

    @staticmethod
    def score_certifications(cert_count):
        if cert_count >= 3:
            return 15
        elif cert_count >= 1:
            return 10
        else:
            return 0

    @staticmethod
    def determine_level(total_years):
        if total_years >= 12:
            return "Senior"
        elif total_years >= 7:
            return "Mid-Level"
        else:
            return "Junior"

    @staticmethod
    def generate_score(document):

        analytics = document.get("career_analytics", {})
        skill_data = document.get("skill_analytics", {})

        total_years = analytics.get("total_years", 0)
        stability = analytics.get("stability_metrics", {})
        avg_tenure = stability.get("average_tenure_months", 0)

        total_skills = skill_data.get("total_unique_skills", 0)

        # Count certifications
        cert_section = next(
            (s for s in document["sections"] if s["name"] == "CERTIFICATIONS"),
            None
        )
        cert_count = len(cert_section["entries"]) if cert_section else 0

        exp_score = ResumeScoring.score_experience(total_years)
        skill_score = ResumeScoring.score_skill_depth(total_skills)
        stability_score = ResumeScoring.score_stability(avg_tenure)
        cert_score = ResumeScoring.score_certifications(cert_count)

        overall = exp_score + skill_score + stability_score + cert_score

        return {
            "overall_score": overall,
            "experience_score": exp_score,
            "skill_depth_score": skill_score,
            "stability_score": stability_score,
            "certification_score": cert_score,
            "level": ResumeScoring.determine_level(total_years)
        }