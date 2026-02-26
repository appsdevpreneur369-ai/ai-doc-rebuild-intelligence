import re
import ollama


class JDMatcher:

    MODEL = "phi3"

    # ---------------------------------------
    # 🔹 Extract Skills From JD
    # ---------------------------------------
    @staticmethod
    def extract_skills_from_jd(jd_text):

        jd_text_lower = jd_text.lower()

        # Basic skill patterns
        skill_patterns = [
            "java", "spring", "spring boot", "mongodb",
            "mysql", "docker", "jenkins", "aws",
            "oauth", "jwt", "kafka", "react",
            "microservices"
        ]

        required_skills = []

        for skill in skill_patterns:
            if skill in jd_text_lower:
                required_skills.append(skill.title())

        return list(set(required_skills))

    # ---------------------------------------
    # 🔹 Keyword Matching
    # ---------------------------------------
    @staticmethod
    def keyword_match(resume_skills, jd_skills):

        resume_skill_names = [s[0] for s in resume_skills]

        matched = []
        missing = []

        for jd_skill in jd_skills:
            found = False
            for r_skill in resume_skill_names:
                if jd_skill.lower() in r_skill.lower():
                    matched.append(jd_skill)
                    found = True
                    break

            if not found:
                missing.append(jd_skill)

        if not jd_skills:
            return 0, [], []

        score = (len(matched) / len(jd_skills)) * 100

        return score, matched, missing

    # ---------------------------------------
    # 🔹 LLM Semantic Enhancement
    # ---------------------------------------
    @staticmethod
    def llm_semantic_boost(resume_skills, jd_text):

        skill_list = ", ".join([s[0] for s in resume_skills])

        prompt = f"""
        Resume skills: {skill_list}

        Job Description:
        {jd_text}

        From the resume skills, which ones are strongly relevant to the JD?
        Return only a comma separated list.
        """

        response = ollama.chat(
            model=JDMatcher.MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0}
        )

        content = response["message"]["content"]

        detected = [s.strip().title() for s in content.split(",")]

        boost_score = min(len(detected) * 5, 20)

        return boost_score

    # ---------------------------------------
    # 🔹 Seniority Matching
    # ---------------------------------------
    @staticmethod
    def seniority_match(structured_document, jd_text):

        total_years = structured_document.get("career_analytics", {}).get("total_years", 0)

        if "8+" in jd_text or "senior" in jd_text.lower():
            if total_years >= 8:
                return True, 10
            else:
                return False, 0

        return True, 5

    # ---------------------------------------
    # 🔹 MAIN MATCH FUNCTION
    # ---------------------------------------
    @staticmethod
    def match(structured_document, jd_text):

        resume_skills = structured_document.get("skill_analytics", {}).get("top_skills", [])

        jd_skills = JDMatcher.extract_skills_from_jd(jd_text)

        keyword_score, matched, missing = JDMatcher.keyword_match(
            resume_skills,
            jd_skills
        )

        keyword_weighted = keyword_score * 0.7

        semantic_boost = JDMatcher.llm_semantic_boost(
            resume_skills,
            jd_text
        )

        seniority_ok, seniority_score = JDMatcher.seniority_match(
            structured_document,
            jd_text
        )

        final_score = min(
            keyword_weighted + semantic_boost + seniority_score,
            100
        )

        if final_score >= 80:
            recommendation = "Strong Match"
        elif final_score >= 60:
            recommendation = "Good Match"
        else:
            recommendation = "Needs Improvement"

        return {
            "match_score": round(final_score, 2),
            "keyword_score_raw": round(keyword_score, 2),
            "semantic_boost": semantic_boost,
            "matched_skills": matched,
            "missing_skills": missing,
            "seniority_match": seniority_ok,
            "recommendation": recommendation
        }