class ResumeFeedbackEngine:

    @staticmethod
    def generate_feedback(structured_document, jd_match=None):

        feedback = {
            "strengths": [],
            "improvement_areas": [],
            "jd_alignment_suggestions": [],
            "ats_optimization_tips": [],
            "career_growth_advice": []
        }

        score = structured_document.get("resume_score", {})
        skills = structured_document.get("skill_analytics", {})
        career = structured_document.get("career_analytics", {})

        total_years = career.get("total_years", 0)
        total_skills = skills.get("total_unique_skills", 0)
        gaps = career.get("gaps_detected", [])

        # -----------------------------------------
        # ✅ Strengths
        # -----------------------------------------
        if total_years >= 8:
            feedback["strengths"].append(
                f"Strong senior-level experience ({round(total_years)}+ years)."
            )

        if total_skills >= 15:
            feedback["strengths"].append(
                "Broad technical skillset across multiple domains."
            )

        if not gaps:
            feedback["strengths"].append(
                "Consistent career progression without major gaps."
            )

        # -----------------------------------------
        # ⚠ Improvement Areas
        # -----------------------------------------
        if len(gaps) > 0:
            feedback["improvement_areas"].append(
                f"{len(gaps)} career gap(s) detected. Consider clarifying timeline."
            )

        if total_skills < 10:
            feedback["improvement_areas"].append(
                "Consider expanding your technical skillset."
            )

        # -----------------------------------------
        # 🎯 JD Alignment Suggestions
        # -----------------------------------------
        if jd_match:
            missing = jd_match.get("missing_skills", [])

            if missing:
                feedback["jd_alignment_suggestions"].append(
                    f"Consider adding experience or keywords for: {', '.join(missing)}."
                )

            if jd_match.get("match_score", 0) < 70:
                feedback["jd_alignment_suggestions"].append(
                    "Resume can be better tailored to match this job description."
                )

        # -----------------------------------------
        # 🧠 ATS Optimization Tips
        # -----------------------------------------
        feedback["ats_optimization_tips"].append(
            "Ensure important keywords appear in both summary and experience sections."
        )

        feedback["ats_optimization_tips"].append(
            "Quantify achievements with measurable impact (%, revenue, performance gains)."
        )

        feedback["ats_optimization_tips"].append(
            "Avoid overly generic skill listings without project context."
        )

        # -----------------------------------------
        # 🚀 Career Growth Advice
        # -----------------------------------------
        if total_years >= 10:
            feedback["career_growth_advice"].append(
                "Consider highlighting leadership, architecture, and mentoring experience."
            )
        else:
            feedback["career_growth_advice"].append(
                "Focus on deep specialization in 1-2 core technical areas."
            )

        return feedback