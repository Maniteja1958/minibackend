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
            self.parser = JsonOutputParser(pydantic_object=ATSResult)
            
    def _fallback_check(self, resume_data: dict, job_description: str = None) -> dict:
        import re
        
        skills = [s.lower() for s in resume_data.get("skills", [])]
        
        # Extract keywords from job description
        jd_keywords = []
        if job_description:
            vocab = [
                "python", "javascript", "typescript", "java", "c++", "c#", "react", "angular", "vue", "node.js", 
                "express", "django", "flask", "fastapi", "spring boot", "sql", "postgresql", "mysql", "mongodb", 
                "redis", "aws", "azure", "gcp", "docker", "kubernetes", "git", "ci/cd", "pytorch", "tensorflow", 
                "scikit-learn", "pandas", "numpy", "machine learning", "deep learning", "nlp", "llm", "devops", 
                "graphql", "rest api", "microservices", "rust", "go"
            ]
            for word in vocab:
                escaped = re.escape(word)
                if word in ["c++", "c#", "go", "rust"]:
                    pattern = r'(?:^|[^a-zA-Z0-9])' + escaped + r'(?:$|[^a-zA-Z0-9])'
                else:
                    pattern = r'\b' + escaped + r'\b'
                if re.search(pattern, job_description.lower()):
                    jd_keywords.append(word)
        
        matched_keywords = []
        missing_keywords = []
        
        if jd_keywords:
            for jk in jd_keywords:
                orig = next((orig_s for orig_s in resume_data.get("skills", []) if orig_s.lower() == jk), jk.capitalize())
                if jk in skills:
                    matched_keywords.append(orig)
                else:
                    missing_keywords.append(orig)
        else:
            matched_keywords = [s.capitalize() for s in resume_data.get("skills", [])[:4]]
            missing_keywords = ["System Design", "Unit Testing", "CI/CD Pipeline"]
            
        score = 50
        if resume_data.get("name"): score += 5
        if resume_data.get("email"): score += 5
        if resume_data.get("phone"): score += 5
        if resume_data.get("experience"): score += 15
        if resume_data.get("education"): score += 10
        
        if jd_keywords:
            overlap_pct = (len(matched_keywords) / len(jd_keywords)) * 20 if jd_keywords else 0
            score += int(overlap_pct)
        else:
            score += min(len(skills) * 2, 10)
            
        formatting_issues = []
        if not resume_data.get("phone") or not resume_data.get("email"):
            formatting_issues.append("Missing contact info completeness (phone or email).")
        
        raw_text = resume_data.get("raw_text", "")
        has_metrics = bool(re.search(r'\b(\d+%|\$\d+|\d+\s*years|million|billion)\b', raw_text.lower()))
        if not has_metrics:
            formatting_issues.append("Lack of quantified metrics and achievements.")
            
        if not resume_data.get("certifications"):
            formatting_issues.append("Missing professional certifications section.")
            
        score -= len(formatting_issues) * 5
        score = max(min(score, 98), 45)
        
        suggestions = [
            "Quantify your accomplishments (e.g. 'Improved API response latency by 35% using Redis caching').",
            "Tailor your skill list to match the target job description keywords."
        ]
        if missing_keywords:
            suggestions.append(f"Incorporate missing keywords: {', '.join(missing_keywords[:3])}.")
        if "Missing professional certifications section" in formatting_issues:
            suggestions.append("Add relevant industry credentials to the certifications section.")
            
        return {
            "ats_score": score,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "formatting_issues": formatting_issues,
            "suggestions": suggestions
        }

    def check(self, resume_data: dict, job_description: str = None) -> dict:
        if not self.api_key_configured:
            return self._fallback_check(resume_data, job_description)
            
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
            fallback = self._fallback_check(resume_data, job_description)
            fallback["error"] = str(e)
            return fallback
    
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