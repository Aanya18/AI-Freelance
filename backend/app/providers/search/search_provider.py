from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BusinessSearchProvider(ABC):
    @abstractmethod
    def search_businesses(self, location: str, industry: str, keywords: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Searches for businesses matching location, industry, and optional keywords.
        Returns list of dicts with business info.
        """
        pass

class MockBusinessSearchProvider(BusinessSearchProvider):
    def __init__(self, mock_data: List[Dict[str, Any]]):
        self.mock_data = mock_data

    def search_businesses(self, location: str, industry: str, keywords: Optional[str] = None) -> List[Dict[str, Any]]:
        results = []
        loc_clean = location.lower().strip() if location else ""
        ind_clean = industry.lower().strip() if industry else ""
        kw_clean = keywords.lower().strip() if keywords else ""

        for b in self.mock_data:
            b_loc = b.get("location", "").lower()
            b_ind = b.get("industry", "").lower()
            b_name = b.get("name", "").lower()
            b_desc = b.get("description", "").lower()

            loc_match = not loc_clean or loc_clean in b_loc
            ind_match = not ind_clean or ind_clean in b_ind
            kw_match = not kw_clean or (kw_clean in b_name or kw_clean in b_desc or kw_clean in b_ind)

            if loc_match and ind_match and kw_match:
                results.append(b)

        return results
