import pandas as pd
from datetime import date
from typing import List
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from ..models.teacher import Teacher
from ..models.schedule import Schedule
from ..config.config import Config

class ExcelDataWriter:
    """Writes formatted schedules to Excel with styling."""
    
    @staticmethod
    def write_schedule_to_excel(
        output_filename: str, 
        teachers: List[Teacher], 
        schedule: Schedule, 
        dates: List[date]
    ):
        """
        Write schedule to the output Excel file (single sheet with the schedule result).
        
        Args:
            output_filename: Path to the output Excel file
            teachers: List of teachers
            schedule: Schedule object
            dates: List of dates to include in the schedule
        """
        # Create DataFrame for the schedule sheet
        schedule_data = {}
        schedule_data['ФИО'] = [teacher.name for teacher in teachers]
        
        # Add date columns with abbreviations
        for date_obj in dates:
            date_str = date_obj.strftime('%d.%m.%Y')
            schedule_data[date_str] = []
            
            for teacher in teachers:
                value = schedule.get_role(teacher.name, date_obj)
                # Use teacher names with role abbreviations
                if value == Config.TEACHER_ROLE:
                    schedule_data[date_str].append(f"{teacher.name} ({Config.TEACHER_ABBREVIATION})")
                elif value == Config.ASSISTANT_ROLE:
                    schedule_data[date_str].append(f"{teacher.name} ({Config.ASSISTANT_ABBREVIATION})")
                else:
                    schedule_data[date_str].append("")
        
        schedule_df = pd.DataFrame(schedule_data)
        
        # Write only the schedule sheet to the output file
        with pd.ExcelWriter(output_filename, engine='openpyxl') as writer:
            schedule_df.to_excel(writer, sheet_name=Config.SCHEDULE_SHEET_NAME, index=False)
        
        # Apply formatting to the schedule sheet
        ExcelDataWriter._apply_formatting(output_filename, schedule, dates)
        
        print(f"Расписание записано в файл {output_filename}")
    
    @staticmethod
    def _apply_formatting(filename: str, schedule: Schedule, dates: List[date]):
        """
        Apply formatting to the schedule sheet.
        
        Args:
            filename: Path to the Excel file
            schedule: Schedule object
            dates: List of dates in the schedule
        """
        # Load the workbook
        wb = load_workbook(filename)
        ws = wb[Config.SCHEDULE_SHEET_NAME]
        
        # Define colors
        green_fill = PatternFill(start_color=Config.TEACHER_COLOR, end_color=Config.TEACHER_COLOR, fill_type='solid')
        orange_fill = PatternFill(start_color=Config.ASSISTANT_COLOR, end_color=Config.ASSISTANT_COLOR, fill_type='solid')
        
        # Apply formatting to cells
        # Find the column indices for dates
        date_columns = {}
        for col in range(2, ws.max_column + 1):  # Skip the 'ФИО' column
            date_str = ws.cell(row=1, column=col).value
            if date_str:
                date_columns[date_str] = col
        
        # Apply formatting to each cell
        for row in range(2, ws.max_row + 1):  # Skip the header row
            teacher_name = ws.cell(row=row, column=1).value
            if teacher_name and isinstance(teacher_name, str):
                for date_obj in dates:
                    date_str = date_obj.strftime('%d.%m.%Y')
                    if date_str in date_columns:
                        col = date_columns[date_str]
                        cell = ws.cell(row=row, column=col)
                        cell_value = cell.value
                        if cell_value and isinstance(cell_value, str):
                            if f"({Config.TEACHER_ABBREVIATION})" in cell_value:
                                cell.fill = green_fill
                            elif f"({Config.ASSISTANT_ABBREVIATION})" in cell_value:
                                cell.fill = orange_fill
        
        # Save the workbook
        wb.save(filename)