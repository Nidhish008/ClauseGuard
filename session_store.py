import time
import uuid
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class ContractSession:
    session_id: str
    contract_id: str
    filename: str
    text: str
    created_at: float
    expires_at: float


class SessionStore:
    def __init__(self, ttl_seconds: int = 3600):
        self.ttl_seconds = ttl_seconds
        self._sessions: Dict[str, ContractSession] = {}

    def _now(self) -> float:
        return time.time()

    def _is_expired(self, session: ContractSession) -> bool:
        return self._now() > session.expires_at

    def cleanup_expired(self) -> int:
        expired_ids = [sid for sid, s in self._sessions.items() if self._is_expired(s)]
        for sid in expired_ids:
            del self._sessions[sid]
        return len(expired_ids)

    def create(self, filename: str, text: str) -> ContractSession:
        self.cleanup_expired()
        created_at = self._now()
        session = ContractSession(
            session_id=str(uuid.uuid4()),
            contract_id=str(uuid.uuid4()),
            filename=filename,
            text=text,
            created_at=created_at,
            expires_at=created_at + self.ttl_seconds,
        )
        self._sessions[session.session_id] = session
        return session

    def get(self, session_id: str) -> Optional[ContractSession]:
        session = self._sessions.get(session_id)
        if not session:
            return None
        if self._is_expired(session):
            del self._sessions[session_id]
            return None
        return session

    def end(self, session_id: str) -> bool:
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False