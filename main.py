from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from agents import (
    resume_parser,
    job_predictor,
    gap_analyzer,
    certificate_hunter,
    ats_checker
)
from utils import file_handler

# Create FastAPI app
app = FastAPI(
    title="AI Resume Screening & Job Prediction API",
    description="Backend API for AI Resume Screening System",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "null"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "AI Resume Screening Backend Running",
        "status": "success"
    }


# Health check endpoint
@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


# Main analysis endpoint
@app.post("/analyze")
async def analyze(
    resume_file: UploadFile = File(...),
    job_description: str = Form(None)
):
    try:
        # Parse uploaded resume
        content = await file_handler.parse_file(resume_file)

        # Resume parsing
        parsed_resume = resume_parser.parse(content)

        # Job prediction
        predicted_roles = job_predictor.predict(parsed_resume)

        # Get top predicted role
        predictions = predicted_roles.get("predictions", [])
        top_role = (
            predictions[0].get("role_name", "")
            if predictions
            else ""
        )

        # Skill gap analysis
        skill_gaps = gap_analyzer.analyze(
            parsed_resume,
            top_role
        )

        # Certification recommendations
        certifications = certificate_hunter.find(
            skill_gaps
        )

        # ATS score checking
        ats_report = ats_checker.check(
            parsed_resume,
            job_description
        )

        return {
            "success": True,
            "parsed_resume": parsed_resume,
            "predicted_roles": predicted_roles,
            "skill_gaps": skill_gaps,
            "certifications": certifications,
            "ats_report": ats_report
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# Run server
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )