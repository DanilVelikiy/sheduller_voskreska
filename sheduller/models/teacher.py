from dataclasses import dataclass
from datetime import date
from typing import List, Optional

@dataclass
class Teacher:
    """Represents a teacher with name and availability constraints."""
    name: str
    unavailable_dates: List[date] = None
    
    def __post_init__(self):
        if self.unavailable_dates is None:
            self.unavailable_dates = []
    
    def is_available(self, date_to_check: date) -> bool:
        """Check if the teacher is available on a specific date."""
        return date_to_check not in self.unavailable_dates