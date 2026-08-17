from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class WebsiteResearchProvider(ABC):
    @abstractmethod
    def fetch_public_pages(self, website_url: Optional[str], business_name: str) -> List[Dict[str, Any]]:
        """
        Fetches public pages/information for a given business.
        Returns list of pages with page_type, title, url, text content.
        """
        pass

class MockWebsiteResearchProvider(WebsiteResearchProvider):
    def __init__(self, mock_data: Optional[List[Dict[str, Any]]] = None):
        self.mock_data = mock_data or []

    def fetch_public_pages(self, website_url: Optional[str], business_name: str) -> List[Dict[str, Any]]:
        # Find business in mock data
        for b in self.mock_data:
            if b.get("name", "").lower() == business_name.lower():
                ev_items = b.get("public_evidence", [])
                pages = []
                for ev in ev_items:
                    pages.append({
                        "source_type": ev.get("source_type", "WEBSITE"),
                        "title": ev.get("title", "Public Info Page"),
                        "url": ev.get("url") or website_url or f"https://{business_name.lower().replace(' ', '')}.example.com",
                        "content": ev.get("evidence_text", ""),
                        "evidence_type": ev.get("evidence_type", "SIGNAL"),
                        "confidence": ev.get("confidence", 0.8)
                    })
                if pages:
                    return pages

        # Fallback for businesses with website
        if website_url:
            return [
                {
                    "source_type": "WEBSITE",
                    "title": "Homepage",
                    "url": website_url,
                    "content": f"{business_name} operational website home.",
                    "evidence_type": "SIGNAL",
                    "confidence": 0.7
                },
                {
                    "source_type": "WEBSITE",
                    "title": "About Services",
                    "url": f"{website_url}/services",
                    "content": f"{business_name} provides commercial products and services in region.",
                    "evidence_type": "SIGNAL",
                    "confidence": 0.7
                }
            ]

        # Fallback for businesses without website
        return [
            {
                "source_type": "DIRECTORY",
                "title": "Public Business Registry Listing",
                "url": None,
                "content": f"Public directory profile for {business_name} operating without an official web portal.",
                "evidence_type": "HYPOTHESIS",
                "confidence": 0.5
            }
        ]
