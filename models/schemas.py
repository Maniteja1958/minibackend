from pydantic import BaseModel, Field
from typing import List, Optional

class ResumeData(BaseModel):
    raw_text: str = ""
    name: str = ""
    email: str = ""
    phone: str = ""
    education: List[dict] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    experience: List[dict] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)

class JobPrediction(BaseModel):
    role_name: str = ""
    match_percentage: int = 0
    matched_skills: List[str] = Field(default_factory=list)
    required_skills: List[str] = Field(default_factory=list)

class JobPredictionsResponse(BaseModel):
    predictions: List[JobPrediction] = Field(default_factory=list)

class Gap(BaseModel):
    missing_skills: List[str] = Field(default_factory=list)
    weak_skills: List[str] = Field(default_factory=list)
    strong_skills: List[str] = Field(default_factory=list)
    improvement_plan: str = Field(default="")

class CertificateRecommendation(BaseModel):
    skill: str = ""
    title: str = ""
    url: str = ""
    platform: str = ""
    duration_estimate: str = ""

class CertificatesResponse(BaseModel):
    recommendations: List[CertificateRecommendation] = Field(default_factory=list)

class ATSResult(BaseModel):
    ats_score: int = Field(default=0)
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    formatting_issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)

class AnalyzeResponse(BaseModel):
    resume_data: ResumeData
    job_predictions: JobPredictionsResponse
    gaps: Gap
    certificates: CertificatesResponse
    ats_result: ATSResult