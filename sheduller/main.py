import sys
import os

# Handle both module execution and direct execution
try:
    from .models.teacher import Teacher
    from .models.constraints import ScheduleConstraints
    from .data.excel_reader import ExcelDataReader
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
    from sheduller.data.excel_reader import ExcelDataReader
    from sheduller.data.excel_writer import ExcelDataWriter
    from sheduller.core.scheduler import ScheduleGenerator
    from sheduller.core.constraint_checker import ConstraintChecker
    from sheduller.presentation.formatter import ScheduleFormatter
    from sheduller.presentation.cli import CommandLineInterface
    from sheduller.config.config import Config

def main():
    """Main application entry point."""
    # Parse command-line arguments
    CommandLineInterface.print_welcome_message()
    filename, start_date, end_date = CommandLineInterface.parse_arguments()
    
    # Read teachers and constraints from Excel file
    teachers, constraints = ExcelDataReader.read_teachers_and_constraints(filename)
    
    if not teachers:
        print("Не удалось прочитать список учителей")
        return
    
    # Add special date constraints from configuration
    for special_date, special_config in Config.SPECIAL_DATES.items():
        constraints.special_dates[special_date] = special_config
    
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
    
    # Write schedule to Excel file
    ExcelDataWriter.write_schedule_to_excel(filename, teachers, schedule, dates)
    
    print("Расписание успешно создано и записано в файл")

if __name__ == "__main__":
    main()