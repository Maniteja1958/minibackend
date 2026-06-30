import config
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List

class GapAnalysis(BaseModel):
    missing_skills: List[str] = Field(default_factory=list)
    weak_skills: List[str] = Field(default_factory=list)
    strong_skills: List[str] = Field(default_factory=list)
    improvement_plan: str = Field(default="")

class GapAnalyzerAgent:
    def __init__(self):
        self.api_key_configured = bool(
            config.CLAUDE_API_KEY and 
            "YOUR_CLAUDE_API_KEY" not in config.CLAUDE_API_KEY
        )
        if self.api_key_configured:
            self.llm = ChatAnthropic(
                model="claude-3-haiku-20240307",
                anthropic_api_key=config.CLAUDE_API_KEY,
                max_tokens=4000
            )
            self.parser = JsonOutputParser(pydantic_object=GapAnalysis)
            
    def _fallback_analyze(self, resume_data: dict, predicted_role: str = None) -> dict:
        skills = [s.lower() for s in resume_data.get("skills", [])]
        role = predicted_role or "Full Stack Developer"
        
        role_skills = {
            "ML Engineer": ["Python", "PyTorch", "TensorFlow", "scikit-learn", "Machine Learning", "Deep Learning", "NLP", "LLM", "Pandas", "NumPy"],
            "Data Scientist": ["Python", "scikit-learn", "Pandas", "NumPy", "Machine Learning", "Deep Learning", "SQL", "Databricks"],
            "Backend Developer": ["Python", "Java", "Node.js", "Express", "Django", "FastAPI", "SQL", "PostgreSQL", "MongoDB", "Redis", "REST API", "Microservices"],
            "Frontend Developer": ["JavaScript", "TypeScript", "React", "Angular", "Vue", "HTML", "CSS", "GraphQL"],
            "Full Stack Developer": ["JavaScript", "TypeScript", "React", "Node.js", "Express", "Python", "SQL", "HTML", "CSS", "MongoDB", "REST API"],
            "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git", "CI/CD", "DevOps"],
            "Data Analyst": ["SQL", "Pandas", "NumPy", "Tableau", "Excel", "Power BI", "Python"]
        }
        
        # Get baseline skills for target role
        target_skills = role_skills.get(role, role_skills["Full Stack Developer"])
        
        strong_skills = []
        missing_skills = []
        weak_skills = []
        
        for ts in target_skills:
            if ts.lower() in skills:
                strong_skills.append(ts)
            else:
                missing_skills.append(ts)
                
        # If all are missing (empty skills list in resume), assign default skills
        if not strong_skills and len(skills) > 0:
            # Maybe some of resume's skills are strong, just not in this role's profile
            strong_skills = [s.capitalize() for s in resume_data.get("skills", [])[:3]]
            
        # Move some missing to weak to make it realistic
        if len(missing_skills) > 1:
            weak_skills.append(missing_skills.pop(0))
        if len(missing_skills) > 2:
            weak_skills.append(missing_skills.pop(0))
            
        # Ensure we have at least some missing skills to recommend
        if not missing_skills:
            missing_skills = ["Advanced Microservices" if "Backend" in role or "Full Stack" in role else "Advanced System Design"]
            
        # Create week-by-week improvement plan
        w1_skill = missing_skills[0] if missing_skills else "System Design"
        w2_skill = weak_skills[0] if weak_skills else "Testing Foundations"
        w3_skill = missing_skills[1] if len(missing_skills) > 1 else "Cloud Deployment"
        
        improvement_plan = (
            f"Week 1: Complete online tutorials & build core fundamentals of {w1_skill}.\n"
            f"Week 2: Deep dive into {w2_skill} and implement small functional prototypes.\n"
            f"Week 3: Integrate {w3_skill} into your workflows and set up local pipeline testing.\n"
            f"Week 4: Review project architecture, optimize resume keywords, and submit mock applications."
        )
        
        return {
            "missing_skills": missing_skills,
            "weak_skills": weak_skills,
            "strong_skills": strong_skills,
            "improvement_plan": improvement_plan
        }

    def analyze(self, resume_data: dict, predicted_role: str = None) -> dict:
        if not self.api_key_configured:
            return self._fallback_analyze(resume_data, predicted_role)
            
        skills = resume_data.get("skills", [])
        
        prompt = f"""Analyze the resume skills against the target role: {predicted_role}

Current skills: {skills}

Identify specific skill gaps. Be SPECIFIC with recommendations - not generic like "learn Python" but specific like "complete Python data structures module on NPTEL" or "earn AWS Certified Solutions Architect certification from Coursera".

Return ONLY valid JSON:
{{
  "missing_skills": ["specific missing skill 1", "specific missing skill 2"],
  "weak_skills": ["specific weak skill 1"],
  "strong_skills": ["specific strong skill 1"],
  "improvement_plan": "Week 1: [specific activity]\\nWeek 2: [specific activity]\\nWeek 3: [specific activity]\\nWeek 4: [specific activity]"
}}"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return self.parser.parse(response.content)
        except Exception as e:
            fallback = self._fallback_analyze(resume_data, predicted_role)
            fallback["error"] = str(e)
            return fallback


def analyze(resume_data: dict, job_description: str = None) -> dict:
    agent = GapAnalyzerAgent()
    return agent.analyze(resume_data, job_description)