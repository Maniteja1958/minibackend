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
        self.llm = ChatAnthropic(
            model="claude-3-haiku-20240307",
            anthropic_api_key=config.CLAUDE_API_KEY,
            max_tokens=4000
        )
        self.parser = JsonOutputParser(pydantic_object=PredictionsResponse)
    
    def predict(self, resume_data: dict) -> dict:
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
            return {
                "predictions": [
                    {"role_name": "", "match_percentage": 0, "matched_skills": [], "required_skills": []}
                    for _ in range(3)
                ],
                "error": str(e)
            }

def predict(resume_data: dict) -> dict:
    agent = JobPredictorAgent()
    return agent.predict(resume_data)