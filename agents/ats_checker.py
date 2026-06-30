import config
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List

class ATSResult(BaseModel):
    ats_score: int = Field(default=0)
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    formatting_issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)

class ATSCheckerAgent:
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-haiku-20240307",
            anthropic_api_key=config.CLAUDE_API_KEY,
            max_tokens=4000
        )
        self.parser = JsonOutputParser(pydantic_object=ATSResult)
    
    def check(self, resume_data: dict, job_description: str = None) -> dict:
        resume_text = resume_data.get("raw_text", "") or self._reconstruct_text(resume_data)
        
        prompt = f"""Act as an ATS (Applicant Tracking System) and evaluate this resume.

Resume Text:
{resume_text}

Job Description: {job_description or "N/A"}

Check for:
1. Keyword density - match resume keywords with job description
2. Section headers - verify presence of Experience, Education, Skills sections
3. Action verbs - check for strong verbs in experience
4. Quantified achievements - look for numbers/metrics in achievements
5. Contact info completeness - name, email, phone must be present

Return ONLY valid JSON:
{{
  "ats_score": 85,
  "matched_keywords": ["keyword1", "keyword2"],
  "missing_keywords": ["keyword3", "keyword4"],
  "formatting_issues": ["issue1"],
  "suggestions": ["suggestion1"]
}}"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return self.parser.parse(response.content)
        except Exception as e:
            return {
                "ats_score": 0,
                "matched_keywords": [],
                "missing_keywords": [],
                "formatting_issues": [],
                "suggestions": [],
                "error": str(e)
            }
    
    def _reconstruct_text(self, resume_data: dict) -> str:
        parts = []
        parts.append(f"Name: {resume_data.get('name', '')}")
        parts.append(f"Email: {resume_data.get('email', '')}")
        parts.append(f"Phone: {resume_data.get('phone', '')}")
        parts.append(f"Skills: {', '.join(resume_data.get('skills', []))}")
        for exp in resume_data.get('experience', []):
            parts.append(f"Experience: {exp.get('role', '')} at {exp.get('company', '')}")
        return "\n".join(parts)

def check(resume_data: dict, job_description: str = None) -> dict:
    agent = ATSCheckerAgent()
    return agent.check(resume_data, job_description)