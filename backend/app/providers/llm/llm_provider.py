from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json
import httpx
from backend.app.config import settings

class LLMProvider(ABC):
    @abstractmethod
    def generate_json(self, prompt: str, schema_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generates structured JSON response given a prompt.
        """
        pass

class MockLLMProvider(LLMProvider):
    def generate_json(self, prompt: str, schema_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        prompt_lower = prompt.lower()

        # 1. Opportunity Detection Mock Response
        if "identify potential opportunities" in prompt_lower or "potential_problem" in prompt_lower:
            if "furniture" in prompt_lower or "distributor" in prompt_lower:
                return {
                    "potential_problem": "Manual order tracking and custom quote calculations across distributor spreadsheet channels.",
                    "why_it_matters": "Leads to order fulfillment delays and pricing errors.",
                    "confidence": "Medium",
                    "opportunity_type": "Excel/Manual Workflow → Web Application"
                }
            elif "logistics" in prompt_lower or "warehouse" in prompt_lower or "invoice" in prompt_lower:
                return {
                    "potential_problem": "Heavy physical document, invoice, and bill of lading paper processing.",
                    "why_it_matters": "High manual data-entry overhead and risk of document lost in transmission.",
                    "confidence": "High",
                    "opportunity_type": "Document AI / OCR / Data Extraction"
                }
            elif "qc" in prompt_lower or "gear" in prompt_lower or "quality" in prompt_lower:
                return {
                    "potential_problem": "Manual visual defect inspection of manufactured components under magnifying glasses.",
                    "why_it_matters": "Subjective human error and slow throughput on production line.",
                    "confidence": "High",
                    "opportunity_type": "Computer Vision / Counting / Quality Inspection"
                }
            else:
                return {
                    "potential_problem": "Repetitive manual administrative tracking across operational departments.",
                    "why_it_matters": "Slows down response times and creates operational silos.",
                    "confidence": "Medium",
                    "opportunity_type": "Business Process Automation"
                }

        # 2. Outreach Generation Mock Response
        if "outreach message" in prompt_lower or "generate personalized outreach" in prompt_lower:
            return {
                "subject": "Quick question regarding operational workflow automation",
                "body": "Hi team,\n\nI came across your operations and noticed your extensive work across multi-category channels. I specialize in building custom web workflows and automated document processing tools using Python, FastAPI, and React.\n\nIf your team currently handles any catalog pricing, orders, or intake receipts through manual spreadsheets, I'd be happy to share a brief demo on how lightweight web tools can automate that.\n\nBest regards,\nAnanya"
            }

        # Generic default fallback
        return {
            "result": "Analyzed successfully",
            "potential_problem": "Manual operational workflow tracking",
            "why_it_matters": "Decreases staff efficiency",
            "confidence": "Medium"
        }

class GeminiLLMProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        self.api_key = api_key
        self.model = model or "gemini-1.5-flash"

    def generate_json(self, prompt: str, schema_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            m = genai.GenerativeModel(self.model)
            response = m.generate_content(
                prompt + "\nReturn ONLY valid JSON matching expected schema.",
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            # Fallback to Mock if API call fails
            return MockLLMProvider().generate_json(prompt, schema_dict)

class OpenRouterLLMProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "openai/gpt-3.5-turbo"):
        self.api_key = api_key
        self.model = model or "openai/gpt-3.5-turbo"

    def generate_json(self, prompt: str, schema_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt + "\nReturn ONLY valid JSON."}],
                "response_format": {"type": "json_object"}
            }
            with httpx.Client(timeout=30.0) as client:
                res = client.post(url, headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()
                content = data["choices"][0]["message"]["content"]
                return json.loads(content)
        except Exception:
            return MockLLMProvider().generate_json(prompt, schema_dict)

class GroqLLMProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "llama3-70b-8192"):
        self.api_key = api_key
        self.model = model or "llama3-70b-8192"

    def generate_json(self, prompt: str, schema_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        try:
            from groq import Groq
            client = Groq(api_key=self.api_key)
            chat_completion = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt + "\nReturn ONLY valid JSON."}],
                model=self.model,
                response_format={"type": "json_object"}
            )
            return json.loads(chat_completion.choices[0].message.content)
        except Exception:
            return MockLLMProvider().generate_json(prompt, schema_dict)

def get_llm_provider() -> LLMProvider:
    provider_type = settings.LLM_PROVIDER.lower()
    if provider_type == "gemini" and settings.GEMINI_API_KEY:
        return GeminiLLMProvider(settings.GEMINI_API_KEY, settings.LLM_MODEL)
    elif provider_type == "openrouter" and settings.OPENROUTER_API_KEY:
        return OpenRouterLLMProvider(settings.OPENROUTER_API_KEY, settings.LLM_MODEL)
    elif provider_type == "groq" and settings.GROQ_API_KEY:
        return GroqLLMProvider(settings.GROQ_API_KEY, settings.LLM_MODEL)
    return MockLLMProvider()
