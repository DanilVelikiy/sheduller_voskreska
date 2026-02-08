from datetime import date
from typing import List
from ..models.teacher import Teacher
from ..models.schedule import Schedule

class ScheduleFormatter:
    """Applies formatting and styling to output."""
    
    @staticmethod
    def print_schedule_summary(teachers: List[Teacher], schedule: Schedule, dates: List[date]):
        """
        Print summary of teacher assignments.
        
        Args:
            teachers: List of teachers
            schedule: Schedule object
            dates: List of dates in the schedule
        """
        print("\nСводка по распределению ролей:")
        for teacher in teachers:
            teacher_count = schedule.get_teacher_count(teacher.name, "учитель")
            assistant_count = schedule.get_teacher_count(teacher.name, "помошник")
            print(f"{teacher.name}: учитель - {teacher_count} раз, помошник - {assistant_count} раз")
    
    @staticmethod
    def format_role_abbreviation(role: str) -> str:
        """
        Format role as abbreviation.
        
        Args:
            role: Role name ("учитель" or "помошник")
            
        Returns:
            Abbreviation ("У" or "П")
        """
        if role == "учитель":
            return "У"
        elif role == "помошник":
            return "П"
        else:
            return ""