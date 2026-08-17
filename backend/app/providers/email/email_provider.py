from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import uuid
from datetime import datetime

class EmailProvider(ABC):
    @abstractmethod
    def send_email(self, recipient: str, subject: str, body: str) -> Dict[str, Any]:
        """
        Sends an email message.
        """
        pass

class MockEmailProvider(EmailProvider):
    def send_email(self, recipient: str, subject: str, body: str) -> Dict[str, Any]:
        msg_id = f"mock_msg_{uuid.uuid4().hex[:8]}"
        print(f"[MOCK EMAIL SENT] ID: {msg_id} To: {recipient} | Subject: {subject}")
        return {
            "status": "SENT",
            "provider_message_id": msg_id,
            "sent_at": datetime.utcnow().isoformat()
        }

def get_email_provider() -> EmailProvider:
    return MockEmailProvider()
