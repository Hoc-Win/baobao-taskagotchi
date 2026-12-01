from dataclasses import dataclass
from typing import Optional


@dataclass
class Task:
    title: str
    completed_at: Optional[str] = None
    category: Optional[str] = None
    id: Optional[int] = None
