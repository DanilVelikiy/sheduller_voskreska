from typing import List
from ..models.teacher import Teacher
from ..models.schedule import Schedule
from ..models.constraints import ScheduleConstraints
from ..config.config import Config

class ConstraintChecker:
    """Validates teacher availability for specific dates."""
    
    @staticmethod
    def validate_schedule(schedule: Schedule, teachers: List[Teacher], constraints: ScheduleConstraints) -> bool:
        """
        Validate that the schedule respects all constraints.
        
        Args:
            schedule: Schedule to validate
            teachers: List of teachers
            constraints: Schedule constraints
            
        Returns:
            True if schedule is valid, False otherwise
        """
        # Check teacher availability constraints
        for teacher in teachers:
            if teacher.name in schedule.entries:
                for date_obj, role in schedule.entries[teacher.name].items():
                    if not teacher.is_available(date_obj):
                        print(f"Учитель {teacher.name} назначен на дату {date_obj}, но он недоступен")
                        return False
        
        # Check special date constraints
        for date_obj, special_constraint in constraints.special_dates.items():
            required_teacher = special_constraint.get('required_teacher')
            if required_teacher:
                # The required teacher must hold the "учитель" role on this date
                role = schedule.get_role(required_teacher, date_obj)
                if role != Config.TEACHER_ROLE:
                    print(
                        f"Обязательный учитель {required_teacher} должен быть «учителем» "
                        f"на дату {date_obj}, но назначен как «{role or 'не назначен'}»"
                    )
                    return False
        
        return True
    
    @staticmethod
    def get_validation_errors(schedule: Schedule, teachers: List[Teacher], constraints: ScheduleConstraints) -> List[str]:
        """
        Get list of validation errors for the schedule.
        
        Args:
            schedule: Schedule to validate
            teachers: List of teachers
            constraints: Schedule constraints
            
        Returns:
            List of error messages
        """
        errors = []
        
        # Check teacher availability constraints
        for teacher in teachers:
            if teacher.name in schedule.entries:
                for date_obj, role in schedule.entries[teacher.name].items():
                    if not teacher.is_available(date_obj):
                        errors.append(f"Учитель {teacher.name} назначен на дату {date_obj}, но он недоступен")
        
        # Check special date constraints
        for date_obj, special_constraint in constraints.special_dates.items():
            required_teacher = special_constraint.get('required_teacher')
            if required_teacher:
                # The required teacher must hold the "учитель" role on this date
                role = schedule.get_role(required_teacher, date_obj)
                if role != Config.TEACHER_ROLE:
                    errors.append(
                        f"Обязательный учитель {required_teacher} должен быть «учителем» "
                        f"на дату {date_obj}, но назначен как «{role or 'не назначен'}»"
                    )
        
        return errors