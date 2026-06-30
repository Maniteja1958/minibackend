import json
import config
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List

class JobPrediction(BaseModel):
    role_name: str = Field(default="")
    match_percentage: int = Field(default=0)
    matched_skills: List[str] = Field(default_factory=list)
    required_skills: List[str] = Field(default_factory=list)

class PredictionsResponse(BaseModel):
    predictions: List[JobPrediction] = Field(default_factory=list)

class JobPredictorAgent:
    AVAILABLE_ROLES = [
        "Data Analyst",
        "Backend Developer",
        "ML Engineer",
        "Frontend Developer",
        "Full Stack Developer",
        "DevOps Engineer",
        "Data Scientist"
    ]
    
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
            self.parser = JsonOutputParser(pydantic_object=PredictionsResponse)
            
    def _fallback_predict(self, resume_data: dict) -> dict:
        skills = [s.lower() for s in resume_data.get("skills", [])]
        
        role_skills = {
            "ML Engineer": ["python", "pytorch", "tensorflow", "scikit-learn", "machine learning", "deep learning", "nlp", "llm", "pandas", "numpy"],
            "Data Scientist": ["python", "scikit-learn", "pandas", "numpy", "machine learning", "deep learning", "sql", "databricks"],
            "Backend Developer": ["python", "java", "c++", "c#", "go", "rust", "node.js", "express", "django", "flask", "fastapi", "spring boot", "sql", "postgresql", "mysql", "mongodb", "redis", "rest api", "microservices"],
            "Frontend Developer": ["javascript", "typescript", "react", "angular", "vue", "html", "css", "graphql"],
            "Full Stack Developer": ["javascript", "typescript", "react", "angular", "node.js", "express", "python", "sql", "html", "css", "mongodb", "rest api"],
            "DevOps Engineer": ["docker", "kubernetes", "aws", "azure", "gcp", "git", "ci/cd", "devops"],
            "Data Analyst": ["sql", "pandas", "numpy", "tableau", "excel", "power bi", "python"]
        }
        
        predictions = []
        
        for role, req_skills in role_skills.items():
            matched = [s for s in skills if s in req_skills]
            # Match score calculation
            overlap_pct = (len(matched) / len(req_skills)) * 100 if req_skills else 0
            
            # Map skills back to original case for output
            original_matched = []
            for m in matched:
                # Find matching original skill
                orig = next((orig_s for orig_s in resume_data.get("skills", []) if orig_s.lower() == m), m.capitalize())
                original_matched.append(orig)
                
            original_required = [r.capitalize() for r in req_skills[:5]]
            
            # Base match score to keep things looking realistic
            base_score = 40
            if matched:
                match_pct = int(base_score + (overlap_pct * 0.55))
            else:
                match_pct = int(25 + (len(skills) * 1.2)) # simple baseline
                
            match_pct = min(match_pct, 98)
            
            predictions.append({
                "role_name": role,
                "match_percentage": match_pct,
                "matched_skills": original_matched,
                "required_skills": original_required
            })
            
        # Sort predictions and take top 3
        predictions.sort(key=lambda x: x["match_percentage"], reverse=True)
        return {"predictions": predictions[:3]}

    def predict(self, resume_data: dict) -> dict:
        if not self.api_key_configured:
            return self._fallback_predict(resume_data)
            
        skills = resume_data.get("skills", [])
        experience = resume_data.get("experience", [])
        
        experience_str = "\n".join([
            f"- {exp.get('role', '')} at {exp.get('company', '')}: {exp.get('description', '')}"
            for exp in experience
        ])
        
        prompt = f"""Based on this resume's skills and experience, predict the top 3 best-fit job roles from this list: {self.AVAILABLE_ROLES}

Skills: {skills}
Experience:
{experience_str}

Analyze and return ONLY valid JSON with this structure:
{{
  "predictions": [
    {{
      "role_name": "Role name",
      "match_percentage": 85,
      "matched_skills": ["skill1", "skill2"],
      "required_skills": ["required_skill1", "required_skill2"]
    }}
  ]
}}
Return exactly 3 predictions."""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return self.parser.parse(response.content)
        except Exception as e:
            fallback = self._fallback_predict(resume_data)
            fallback["error"] = str(e)
            return fallback

def predict(resume_data: dict) -> dict:
    agent = JobPredictorAgent()
    return agent.predict(resume_data)