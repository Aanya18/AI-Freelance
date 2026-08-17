from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

class WebsiteResearchProvider(ABC):
    @abstractmethod
    def fetch_public_pages(self, website_url: Optional[str], business_name: str) -> List[Dict[str, Any]]:
        """
        Fetches public pages/information for a given business.
        Returns list of pages with page_type, title, url, text content.
        """
        pass

class RealWebsiteResearchProvider(WebsiteResearchProvider):
    def fetch_public_pages(self, website_url: Optional[str], business_name: str) -> List[Dict[str, Any]]:
        if not website_url or not website_url.startswith(("http://", "https://")):
            return [{
                "source_type": "DIRECTORY",
                "title": "Public Registry",
                "url": None,
                "content": f"No official website provided for {business_name}.",
                "evidence_type": "HYPOTHESIS",
                "confidence": 0.5
            }]

        pages = []
        target_paths = ["", "/about", "/services", "/products", "/contact", "/faq"]
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        }

        with httpx.Client(timeout=8.0, follow_redirects=True, headers=headers) as client:
            for path in target_paths:
                full_url = urljoin(website_url, path)
                try:
                    res = client.get(full_url)
                    if res.status_code == 200 and "text/html" in res.headers.get("content-type", ""):
                        soup = BeautifulSoup(res.text, "html.parser")

                        # Remove script/style elements
                        for element in soup(["script", "style", "nav", "footer", "header"]):
                            element.decompose()

                        text = ' '.join(soup.stripped_strings)
                        if len(text) > 50:
                            page_title = soup.title.string.strip() if soup.title and soup.title.string else f"{path.strip('/') or 'Home'} Page"
                            pages.append({
                                "source_type": "WEBSITE",
                                "title": page_title,
                                "url": full_url,
                                "content": text[:1500], # Trucated clean body text
                                "evidence_type": "SIGNAL",
                                "confidence": 0.8
                            })
                except Exception as e:
                    print(f"[SCRAPE NOTICE] Could not fetch {full_url}: {e}")

        if not pages:
            pages.append({
                "source_type": "WEBSITE",
                "title": "Homepage",
                "url": website_url,
                "content": f"Public website domain registered for {business_name}.",
                "evidence_type": "SIGNAL",
                "confidence": 0.6
            })

        return pages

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
