from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List
from .teacher import Teacher

@dataclass
class ScheduleEntry:
    """Represents a single teacher assignment for a date."""
    teacher: Teacher
    role: str  # "учитель" or "помошник"
    date: date

@dataclass
class Schedule:
    """Represents a complete schedule with teacher assignments."""
    entries: Dict[str, Dict[date, str]] = field(default_factory=dict)
    
    def add_entry(self, teacher_name: str, date: date, role: str):
        """Add a schedule entry."""
        if teacher_name not in self.entries:
            self.entries[teacher_name] = {}
        self.entries[teacher_name][date] = role
    
    def get_role(self, teacher_name: str, date: date) -> str:
        """Get the role for a teacher on a specific date."""
        return self.entries.get(teacher_name, {}).get(date, "")
    
    def get_teachers_for_date(self, date: date) -> List[str]:
        """Get all teachers assigned for a specific date."""
        teachers = []
        for teacher_name, date_assignments in self.entries.items():
            if date in date_assignments:
                teachers.append(teacher_name)
        return teachers
    
    def get_teacher_count(self, teacher_name: str, role: str) -> int:
        """Get the count of assignments for a teacher with a specific role."""
        count = 0
        if teacher_name in self.entries:
            for date_assignment in self.entries[teacher_name].values():
                if date_assignment == role:
                    count += 1
        return count