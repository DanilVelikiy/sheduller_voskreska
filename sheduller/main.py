import sys
import os

# Handle both module execution and direct execution
try:
    from .models.teacher import Teacher
    from .models.constraints import ScheduleConstraints
    from .data.excel_writer import ExcelDataWriter
    from .core.scheduler import ScheduleGenerator
    from .core.constraint_checker import ConstraintChecker
    from .presentation.formatter import ScheduleFormatter
    from .presentation.cli import CommandLineInterface
    from .config.config import Config
except ImportError:
    # Fallback for direct execution
    from sheduller.models.teacher import Teacher
    from sheduller.models.constraints import ScheduleConstraints
    from sheduller.data.excel_writer import ExcelDataWriter
    from sheduller.core.scheduler import ScheduleGenerator
    from sheduller.core.constraint_checker import ConstraintChecker
    from sheduller.presentation.formatter import ScheduleFormatter
    from sheduller.presentation.cli import CommandLineInterface
    from sheduller.config.config import Config

def build_teachers_and_constraints_from_config():
    """
    Build teachers list and constraints from Config.
    
    Returns:
        Tuple of (teachers_list, constraints)
    """
    teachers = []
    constraints = ScheduleConstraints()
    
    for entry in Config.TEACHERS:
        teacher_kwargs = {
            "name": entry["name"],
            "unavailable_dates": entry.get("unavailable_dates", []),
        }
        if "roles" in entry:
            teacher_kwargs["allowed_roles"] = entry["roles"]
        teacher = Teacher(**teacher_kwargs)
        teachers.append(teacher)
        constraints.unavailable_dates[teacher.name] = teacher.unavailable_dates
    
    # Add special date constraints from configuration
    for special_date, special_config in Config.SPECIAL_DATES.items():
        constraints.special_dates[special_date] = special_config
    
    return teachers, constraints

def main():
    """Main application entry point."""
    # Parse command-line arguments
    CommandLineInterface.print_welcome_message()
    output_filename, start_date, end_date = CommandLineInterface.parse_arguments()
    
    # Build teachers and constraints from config
    teachers, constraints = build_teachers_and_constraints_from_config()
    
    if not teachers:
        print("Не удалось прочитать список учителей из конфига")
        return
    
    print(f"Загружено {len(teachers)} учителей из конфигурации")
    
    # Generate schedule dates (Sundays between start_date and end_date)
    dates = ScheduleGenerator.generate_schedule_dates(start_date, end_date)
    
    CommandLineInterface.print_schedule_info(len(dates))
    
    # Create balanced schedule
    schedule = ScheduleGenerator.create_balanced_schedule(teachers, dates, constraints)
    
    # Validate schedule
    is_valid = ConstraintChecker.validate_schedule(schedule, teachers, constraints)
    if not is_valid:
        errors = ConstraintChecker.get_validation_errors(schedule, teachers, constraints)
        print("Ошибки в расписании:")
        for error in errors:
            print(f"  - {error}")
    
    # Print summary
    ScheduleFormatter.print_schedule_summary(teachers, schedule, dates)
    
    # Write schedule to the output Excel file
    ExcelDataWriter.write_schedule_to_excel(output_filename, teachers, schedule, dates)
    
    print("Расписание успешно создано и записано в файл")

if __name__ == "__main__":
    main()