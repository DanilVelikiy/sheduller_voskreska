from datetime import date, timedelta
from typing import Callable, Dict, List, Optional
from ..models.teacher import Teacher
from ..models.schedule import Schedule
from ..models.constraints import ScheduleConstraints
from ..config.config import Config

class ScheduleGenerator:
    """Core algorithm for creating balanced schedules."""
    
    @staticmethod
    def generate_schedule_dates(start_date: date, end_date: date, days_of_week: List[int] = [6]) -> List[date]:
        """
        Generate list of dates between start_date and end_date for specified days of week.
        
        Args:
            start_date: Start date
            end_date: End date
            days_of_week: List of days of week (0=Monday, 6=Sunday)
            
        Returns:
            List of dates
        """
        dates = []
        current_date = start_date
        while current_date <= end_date:
            if current_date.weekday() in days_of_week:
                dates.append(current_date)
            current_date += timedelta(days=1)
        return dates
    
    @staticmethod
    def create_balanced_schedule(
        teachers: List[Teacher],
        dates: List[date],
        constraints: ScheduleConstraints
    ) -> Schedule:
        """
        Create a balanced schedule where each teacher is equally distributed as teacher and assistant.
        
        Balancing strategy (greedy, date by date):
            1. For each date the "учитель" is chosen from available teachers allowed to teach,
               minimizing the key (total_assigned, teacher_assigned, last_assigned_index).
               Primary criterion is TOTAL workload — not just teacher count — so a teacher who
               has already served as an assistant many times is deprioritized.
            2. The "помошник" is chosen from available teachers allowed to assist
               (and different from the teacher) minimizing the key
               (total_assigned, assistant_assigned, last_assigned_index).
               Again, total workload comes first. This is the crucial part: an assistant-only
               teacher (e.g. roles=["помошник"]) receives more assistant slots until his/her
               total workload catches up with the rest of the group.
            3. "last_assigned_index" is used as the final tie-breaker to spread assignments
               over time (a teacher who has not served for a long time is preferred among
               otherwise equal candidates).
        
        Teachers' allowed roles (Config.TEACHERS[i]["roles"]) are respected:
        - a teacher can be assigned "учитель" only if "учитель" is in his/her roles;
        - a teacher can be assigned "помошник" only if "помошник" is in his/her roles.
        
        Args:
            teachers: List of teachers
            dates: List of dates
            constraints: Schedule constraints
            
        Returns:
            Schedule object
        """
        # Initialize schedule
        schedule = Schedule()
        
        teacher_names = [teacher.name for teacher in teachers]
        name_order = {name: idx for idx, name in enumerate(teacher_names)}
        
        # Track assignment counts for each teacher (teacher role, assistant role)
        teacher_counts = {name: 0 for name in teacher_names}
        assistant_counts = {name: 0 for name in teacher_names}
        total_counts = {name: 0 for name in teacher_names}
        # Index of the last date on which the teacher served (-1 = never served)
        last_assigned = {name: -1 for name in teacher_names}
        
        # Build lookup maps for convenience
        teachers_by_name = {teacher.name: teacher for teacher in teachers}
        is_available = lambda name, date_obj: constraints.is_teacher_available(name, date_obj)
        
        def selection_key(
            total: Dict[str, int],
            role_count: Dict[str, int],
            last: Dict[str, int],
            order: Dict[str, int]
        ) -> Callable[[str], tuple]:
            """
            Build a sort key that balances TOTAL workload first, then the role-specific
            count, then spreads assignments over time, and finally keeps order stable.
            """
            return lambda name: (
                total[name],      # 1) equalize total load (teacher + assistant)
                role_count[name], # 2) equalize the specific role load
                last[name],       # 3) prefer those who haven't served for the longest
                order[name],      # 4) stable tie-break (config order)
            )
        
        # For each date, assign one teacher as "учитель" and one as "помошник"
        for date_idx, date_obj in enumerate(dates):
            # Find available teachers for this date
            available_teachers = []
            for teacher in teachers:
                if constraints.is_teacher_available(teacher.name, date_obj):
                    available_teachers.append(teacher)
            
            # If we don't have enough available teachers, skip this date
            min_teachers = constraints.get_min_teachers(date_obj)
            if len(available_teachers) < min_teachers:
                print(f"Недостаточно доступных учителей для даты {date_obj.strftime('%d.%m.%Y')}")
                continue
            
            # Split available teachers by allowed roles
            teachers_for_role = [t for t in available_teachers if t.is_allowed_role(Config.TEACHER_ROLE)]
            assistants_for_role = [t for t in available_teachers if t.is_allowed_role(Config.ASSISTANT_ROLE)]
            
            # Special case: Check if there's a required teacher configured for this date
            # (required teacher is taken from Config.SPECIAL_DATES, keyed by date object)
            required_teacher_name = constraints.get_required_teacher(date_obj)
            teacher_name = None
            if required_teacher_name:
                required_teacher = teachers_by_name.get(required_teacher_name)
                if (required_teacher and is_available(required_teacher_name, date_obj)
                        and required_teacher.is_allowed_role(Config.TEACHER_ROLE)):
                    teacher_name = required_teacher_name
            
            # For normal dates, select the teacher with the fewest TOTAL assignments
            if teacher_name is None:
                if teachers_for_role:
                    teacher_name = min(
                        (t.name for t in teachers_for_role),
                        key=selection_key(total_counts, teacher_counts, last_assigned, name_order)
                    )
                else:
                    print(f"Недостаточно учителей, допускающих роль 'учитель', для даты {date_obj.strftime('%d.%m.%Y')}")
                    continue
            
            # Assistant should balance total workload too
            # (must be allowed to be "помошник" and not the same as teacher)
            potential_assistants = [t.name for t in assistants_for_role if t.name != teacher_name]
            if not potential_assistants:
                print(f"Недостаточно учителей, допускающих роль 'помошник', для даты {date_obj.strftime('%d.%m.%Y')}")
                continue
            assistant_name = min(
                potential_assistants,
                key=selection_key(total_counts, assistant_counts, last_assigned, name_order)
            )
            
            # Store the assignments
            schedule.add_entry(teacher_name, date_obj, Config.TEACHER_ROLE)
            schedule.add_entry(assistant_name, date_obj, Config.ASSISTANT_ROLE)
            
            # Update assignment counts
            teacher_counts[teacher_name] += 1
            assistant_counts[assistant_name] += 1
            total_counts[teacher_name] += 1
            total_counts[assistant_name] += 1
            last_assigned[teacher_name] = date_idx
            last_assigned[assistant_name] = date_idx
        
        return schedule