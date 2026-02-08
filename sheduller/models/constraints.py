from dataclasses import dataclass
from datetime import date
from typing import Optional
from .teacher import Teacher

@dataclass
class DateConstraint:
    """Represents date availability constraints."""
    date: date
    required_teacher: Optional[str] = None
    min_teachers: int = 2

@dataclass
class ScheduleConstraints:
    """Represents all constraints for schedule generation."""
    unavailable_dates: dict = None
    special_dates: dict = None
    min_teachers_per_date: int = 2
    
    def __post_init__(self):
        if self.unavailable_dates is None:
            self.unavailable_dates = {}
        if self.special_dates is None:
            self.special_dates = {}
    
    def is_teacher_available(self, teacher_name: str, date: date) -> bool:
        """Check if a teacher is available on a specific date."""
        if teacher_name in self.unavailable_dates:
            return date not in self.unavailable_dates[teacher_name]
        return True
    
    def get_required_teacher(self, date: date) -> Optional[str]:
        """Get the required teacher for a specific date, if any."""
        return self.special_dates.get(date, {}).get('required_teacher')
    
    def get_min_teachers(self, date: date) -> int:
        """Get the minimum number of teachers required for a specific date."""
        return self.special_dates.get(date, {}).get('min_teachers', self.min_teachers_per_date)