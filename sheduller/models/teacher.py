from dataclasses import dataclass, field
from datetime import date
from typing import List

@dataclass
class Teacher:
    """Represents a teacher with name, availability and allowed roles."""
    name: str
    unavailable_dates: List[date] = field(default_factory=list)
    allowed_roles: List[str] = field(default_factory=lambda: ["учитель", "помошник"])
    
    def is_available(self, date_to_check: date) -> bool:
        """Check if the teacher is available on a specific date."""
        return date_to_check not in self.unavailable_dates
    
    def is_allowed_role(self, role: str) -> bool:
        """Check if the teacher is allowed to take the given role."""
        return role in self.allowed_roles