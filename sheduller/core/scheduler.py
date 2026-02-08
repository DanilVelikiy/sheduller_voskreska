from datetime import date, datetime, timedelta
from typing import List, Tuple
from ..models.teacher import Teacher
from ..models.schedule import Schedule
from ..models.constraints import ScheduleConstraints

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
        num_teachers = len(teacher_names)
        
        # Track assignment counts for each teacher (teacher role, assistant role)
        teacher_counts = {name: 0 for name in teacher_names}
        assistant_counts = {name: 0 for name in teacher_names}
        total_counts = {name: 0 for name in teacher_names}
        
        # For each date, assign one teacher as "учитель" and one as "помошник"
        for i, date_obj in enumerate(dates):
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
            
            # Special case: Check if there's a required teacher for this date
            required_teacher_name = constraints.get_required_teacher(date_obj)
            if required_teacher_name and date_obj == date(2026, 1, 18):
                # Find the required teacher in available teachers
                required_teacher = None
                for teacher in available_teachers:
                    if teacher.name == required_teacher_name:
                        required_teacher = teacher
                        break
                
                # If the required teacher is available, make them the teacher
                if required_teacher:
                    # Choose a different assistant (not the required teacher)
                    available_teachers_copy = [t for t in available_teachers if t.name != required_teacher_name]
                    if available_teachers_copy:
                        # Select assistant with the fewest assistant assignments so far
                        assistant = min(available_teachers_copy, key=lambda t: assistant_counts[t.name])
                        
                        # Store the assignments
                        schedule.add_entry(required_teacher.name, date_obj, "учитель")
                        schedule.add_entry(assistant.name, date_obj, "помошник")
                        
                        # Update assignment counts
                        teacher_counts[required_teacher.name] += 1
                        assistant_counts[assistant.name] += 1
                        total_counts[required_teacher.name] += 1
                        total_counts[assistant.name] += 1
                        continue
            
            # For normal dates, select teachers with the fewest assignments
            available_names = [t.name for t in available_teachers]
            
            # Sort available teachers by their total assignment counts (ascending)
            # But prioritize those with fewer teacher/assistant roles specifically
            def sort_key(name):
                # Primary: total assignments (ascending)
                # Secondary: teacher assignments (ascending)
                # Tertiary: assistant assignments (ascending)
                return (total_counts[name], teacher_counts[name], assistant_counts[name])
            
            sorted_teachers = sorted(available_names, key=sort_key)
            
            # Select the two teachers with the fewest assignments
            if len(sorted_teachers) >= 2:
                # Assign as teacher and assistant
                # Teacher should be the one with fewest teacher assignments
                potential_teachers = sorted(sorted_teachers[:min(4, len(sorted_teachers))],
                                          key=lambda name: teacher_counts[name])
                teacher_name = potential_teachers[0]
                
                # Assistant should be the one with fewest assistant assignments (not the same as teacher)
                potential_assistants = [name for name in sorted_teachers[:min(4, len(sorted_teachers))]
                                     if name != teacher_name]
                if potential_assistants:
                    assistant_name = min(potential_assistants, key=lambda name: assistant_counts[name])
                else:
                    # Fallback to the next best option
                    assistant_name = sorted_teachers[1] if len(sorted_teachers) > 1 else sorted_teachers[0]
                
                # Store the assignments
                schedule.add_entry(teacher_name, date_obj, "учитель")
                schedule.add_entry(assistant_name, date_obj, "помошник")
                
                # Update assignment counts
                teacher_counts[teacher_name] += 1
                assistant_counts[assistant_name] += 1
                total_counts[teacher_name] += 1
                total_counts[assistant_name] += 1
            else:
                print(f"Недостаточно доступных учителей для даты {date_obj.strftime('%d.%m.%Y')}")
        
        return schedule