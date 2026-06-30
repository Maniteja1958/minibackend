import json
import config
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional

class Experience(BaseModel):
    role: str = Field(default="")
    company: str = Field(default="")
    duration: str = Field(default="")
    description: str = Field(default="")

class Education(BaseModel):
    degree: str = Field(default="")
    institution: str = Field(default="")
    year: str = Field(default="")

class ResumeSchema(BaseModel):
    raw_text: str = Field(default="")
    name: str = Field(default="")
    email: str = Field(default="")
    phone: str = Field(default="")
    education: List[Education] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)

class ResumeParserAgent:
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-haiku-20240307",
            anthropic_api_key=config.CLAUDE_API_KEY,
            max_tokens=4000
        )
        self.parser = JsonOutputParser(pydantic_object=ResumeSchema)
    
    def parse(self, raw_text: str) -> dict:
        prompt = f"""Parse the following resume text and extract structured data in JSON format.
Extract these fields exactly:
- name: string
- email: string
- phone: string
- education: array of {{degree, institution, year}}
- skills: array of strings
- experience: array of {{role, company, duration, description}}
- certifications: array of strings

Resume text:
{raw_text}

Return only valid JSON:"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            result = self.parser.parse(response.content)
            result["raw_text"] = raw_text
            return result
        except Exception as e:
            return {
                "raw_text": raw_text,
                "name": "",
                "email": "",
                "phone": "",
                "education": [],
                "skills": [],
                "experience": [],
                "certifications": [],
                "error": str(e)
            }

def parse(content: str) -> dict:
    agent = ResumeParserAgent()
    return agent.parse(content)