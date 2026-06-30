import config
import requests
from typing import List, Dict

class CertificateHunterAgent:
    PLATFORMS = ["coursera.org", "nptel.ac.in", "udemy.com"]
    
    def __init__(self):
        self.serp_api_key = config.SERP_API_KEY
    
    def find(self, gaps: dict) -> list:
        missing_skills = gaps.get("missing_skills", [])
        
        if not missing_skills:
            return {"recommendations": []}
        
        recommendations = []
        for skill in missing_skills[:5]:
            certs = self._search_certifications_for_skill(skill)
            if certs:
                recommendations.extend(certs)
        
        return {"recommendations": recommendations}
    
    def _search_certifications_for_skill(self, skill: str) -> List[dict]:
        if not self.serp_api_key:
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