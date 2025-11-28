from dataclasses import dataclass

@dataclass
class ResponseFormat:
    response: str
    sources: str | None = None

@dataclass
class RequestFormat:
    user_id : str
    request: str