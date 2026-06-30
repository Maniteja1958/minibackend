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
        self.llm = ChatAnthropic(
            model="claude-3-haiku-20240307",
            anthropic_api_key=config.CLAUDE_API_KEY,
            max_tokens=4000
        )
        self.parser = JsonOutputParser(pydantic_object=GapAnalysis)
    
    def analyze(self, resume_data: dict, predicted_role: str = None) -> dict:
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
            return {
                "missing_skills": [],
                "weak_skills": [],
                "strong_skills": [],
                "improvement_plan": "",
                "error": str(e)
            }

def analyze(resume_data: dict, job_description: str = None) -> dict:
    agent = GapAnalyzerAgent()
    return agent.analyze(resume_data, job_description)