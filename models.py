from dataclasses import dataclass
from typing import Optional


@dataclass
class Task:
    title: str
    completed_at: Optional[str] = None
    category: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[str] = None  # local time; None for tasks made before 12-23-26
