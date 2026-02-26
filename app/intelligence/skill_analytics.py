import re
from collections import Counter


class SkillAnalytics:

    # Define controlled vocabulary
    SKILL_KEYWORDS = {
        "Java", "Spring", "Spring Boot", "Hibernate",
        "React", "Redux", "JavaScript", "HTML", "CSS",
        "MongoDB", "MySQL", "Kafka",
        "Docker", "Jenkins", "AWS",
        "OAuth", "JWT", "JUnit", "Mockito",
        "Git", "Bootstrap", "Express"
    }

    BACKEND = {"Java", "Spring", "Spring Boot", "Hibernate", "Express"}
    FRONTEND = {"React", "Redux", "JavaScript", "HTML", "CSS", "Bootstrap"}
    DATABASE = {"MongoDB", "MySQL"}
    DEVOPS = {"Docker", "Jenkins", "AWS", "Git"}
    SECURITY = {"OAuth", "JWT"}

    @staticmethod
    def extract_skills(entries):

        skill_counter = Counter()

        for entry in entries:
            for bullet in entry.get("bullets", []):
                for skill in SkillAnalytics.SKILL_KEYWORDS:
                    if re.search(rf"\b{re.escape(skill)}\b", bullet, re.IGNORECASE):
                        skill_counter[skill] += 1

        return skill_counter

    @staticmethod
    def categorize_skills(skill_counter):

        skills = list(skill_counter.keys())

        return {
            "top_skills": skill_counter.most_common(10),
            "backend_stack": [s for s in skills if s in SkillAnalytics.BACKEND],
            "frontend_stack": [s for s in skills if s in SkillAnalytics.FRONTEND],
            "database_stack": [s for s in skills if s in SkillAnalytics.DATABASE],
            "devops_stack": [s for s in skills if s in SkillAnalytics.DEVOPS],
            "security_stack": [s for s in skills if s in SkillAnalytics.SECURITY],
            "total_unique_skills": len(skills)
        }