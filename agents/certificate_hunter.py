import config
import requests
from typing import List, Dict

class CertificateHunterAgent:
    PLATFORMS = ["coursera.org", "nptel.ac.in", "udemy.com"]
    
    def __init__(self):
        self.serp_api_key = config.SERP_API_KEY
        self.api_key_configured = bool(
            self.serp_api_key and 
            "YOUR_SERP_API_KEY" not in self.serp_api_key
        )
        
    def find(self, gaps: dict) -> list:
        missing_skills = gaps.get("missing_skills", [])
        
        if not missing_skills:
            return {"recommendations": []}
        
        recommendations = []
        for skill in missing_skills[:5]:
            certs = self._search_certifications_for_skill(skill)
            if certs:
                recommendations.extend(certs)
            else:
                # Add heuristic static recommendations as fallback
                recommendations.extend(self._get_static_fallback_cert(skill))
        
        return {"recommendations": recommendations}
        
    def _get_static_fallback_cert(self, skill: str) -> List[dict]:
        skill_lower = skill.lower()
        
        fallback_map = {
            "python": {
                "title": "Programming for Everybody (Getting Started with Python)",
                "url": "https://www.coursera.org/learn/python",
                "platform": "Coursera",
                "duration_estimate": "2-4 weeks"
            },
            "pytorch": {
                "title": "Deep Learning Specialization (featuring PyTorch)",
                "url": "https://www.coursera.org/specializations/deep-learning",
                "platform": "Coursera",
                "duration_estimate": "1-2 months"
            },
            "tensorflow": {
                "title": "DeepLearning.AI TensorFlow Developer Professional Certificate",
                "url": "https://www.coursera.org/professional-certificates/tensorflow-in-practice",
                "platform": "Coursera",
                "duration_estimate": "1-2 months"
            },
            "kubernetes": {
                "title": "Getting Started with Google Kubernetes Engine",
                "url": "https://www.coursera.org/learn/google-kubernetes-engine",
                "platform": "Coursera",
                "duration_estimate": "10-20 hours"
            },
            "aws": {
                "title": "AWS Cloud Practitioner Essentials",
                "url": "https://www.coursera.org/learn/aws-cloud-practitioner-essentials",
                "platform": "Coursera",
                "duration_estimate": "10-20 hours"
            },
            "docker": {
                "title": "Docker for Beginners",
                "url": "https://www.udemy.com/course/docker-for-beginners/",
                "platform": "Udemy",
                "duration_estimate": "10-20 hours"
            },
            "react": {
                "title": "Front-End Web Development with React",
                "url": "https://www.coursera.org/learn/react",
                "platform": "Coursera",
                "duration_estimate": "2-4 weeks"
            },
            "typescript": {
                "title": "Understanding TypeScript - 2024 Edition",
                "url": "https://www.udemy.com/course/understanding-typescript/",
                "platform": "Udemy",
                "duration_estimate": "15 hours"
            },
            "ci/cd": {
                "title": "Continuous Integration and Continuous Deployment (CI/CD)",
                "url": "https://www.coursera.org/learn/introduction-continuous-integration-delivery",
                "platform": "Coursera",
                "duration_estimate": "10-20 hours"
            },
            "machine learning": {
                "title": "Supervised Machine Learning: Regression and Classification",
                "url": "https://www.coursera.org/learn/machine-learning",
                "platform": "Coursera",
                "duration_estimate": "2-4 weeks"
            },
            "deep learning": {
                "title": "Deep Learning Specialization",
                "url": "https://www.coursera.org/specializations/deep-learning",
                "platform": "Coursera",
                "duration_estimate": "1-2 months"
            },
            "nlp": {
                "title": "Natural Language Processing Specialization",
                "url": "https://www.coursera.org/specializations/natural-language-processing",
                "platform": "Coursera",
                "duration_estimate": "1-2 months"
            },
            "llm": {
                "title": "Generative AI with Large Language Models",
                "url": "https://www.coursera.org/learn/generative-ai-with-llms",
                "platform": "Coursera",
                "duration_estimate": "10-20 hours"
            },
            "devops": {
                "title": "Introduction to DevOps",
                "url": "https://www.coursera.org/learn/intro-to-devops",
                "platform": "Coursera",
                "duration_estimate": "10-20 hours"
            },
            "sql": {
                "title": "SQL for Data Science",
                "url": "https://www.coursera.org/learn/sql-for-data-science",
                "platform": "Coursera",
                "duration_estimate": "10-20 hours"
            },
            "fastapi": {
                "title": "FastAPI - The Complete Guide (Python)",
                "url": "https://www.udemy.com/course/fastapi-the-complete-guide/",
                "platform": "Udemy",
                "duration_estimate": "10-20 hours"
            }
        }
        
        # Check key matches
        for key, details in fallback_map.items():
            if key in skill_lower:
                return [{
                    "skill": skill,
                    "title": details["title"],
                    "url": details["url"],
                    "platform": details["platform"],
                    "duration_estimate": details["duration_estimate"]
                }]
                
        # Generic fallback
        return [{
            "skill": skill,
            "title": f"Advanced {skill} Masterclass & Certification",
            "url": f"https://www.coursera.org/search?query={skill.replace(' ', '%20')}",
            "platform": "Coursera",
            "duration_estimate": "2-4 weeks"
        }]
    
    def _search_certifications_for_skill(self, skill: str) -> List[dict]:
        if not self.api_key_configured:
            return []
        
        query = f'{skill} free certification course site:coursera.org OR site:nptel.ac.in OR site:udemy.com'
        
        try:
            url = "https://serpapi.com/search"
            params = {
                "q": query,
                "api_key": self.serp_api_key,
                "engine": "google",
                "num": 2
            }
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self._extract_certifications(data, skill)
        except Exception:
            pass
        return []
    
    def _extract_certifications(self, data: dict, skill: str) -> List[dict]:
        certifications = []
        results = data.get("organic_results", [])[:2]
        
        for result in results:
            title = result.get("title", "")
            url = result.get("link", "")
            platform = self._identify_platform(url)
            duration_estimate = self._estimate_duration(result)
            
            certifications.append({
                "skill": skill,
                "title": title,
                "url": url,
                "platform": platform,
                "duration_estimate": duration_estimate
            })
        return certifications
    
    def _identify_platform(self, url: str) -> str:
        for platform in self.PLATFORMS:
            if platform in url:
                return platform.split(".")[0].capitalize()
        return "Online"
    
    def _estimate_duration(self, result: dict) -> str:
        snippet = result.get("snippet", "")
        if "month" in snippet.lower():
            return "1-2 months"
        elif "hour" in snippet.lower():
            return "10-20 hours"
        return "2-4 weeks"

def find(gaps: dict) -> list:
    agent = CertificateHunterAgent()
    return agent.find(gaps)