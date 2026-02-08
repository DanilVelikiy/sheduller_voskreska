import pandas as pd
from datetime import date
from typing import List
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from ..models.teacher import Teacher
from ..models.schedule import Schedule

class ExcelDataWriter:
    """Writes formatted schedules to Excel with styling."""
    
    @staticmethod
    def write_schedule_to_excel(
        filename: str, 
        teachers: List[Teacher], 
        schedule: Schedule, 
        dates: List[date]
    ):
        """
        Write schedule to Excel file with formatting.
        
        Args:
            filename: Path to the Excel file
            teachers: List of teachers
            schedule: Schedule object
            dates: List of dates to include in the schedule
        """
        # Create DataFrame for sheduller sheet
        schedule_data = {}
        schedule_data['ФИО'] = [teacher.name for teacher in teachers]
        
        # Add date columns with abbreviations
        for date_obj in dates:
            date_str = date_obj.strftime('%d.%m.%Y')
            schedule_data[date_str] = []
            
            for teacher in teachers:
                value = schedule.get_role(teacher.name, date_obj)
                # Use teacher names with role abbreviations
                if value == "учитель":
                    schedule_data[date_str].append(f"{teacher.name} (У)")
                elif value == "помошник":
                    schedule_data[date_str].append(f"{teacher.name} (П)")
                else:
                    schedule_data[date_str].append("")
        
        schedule_df = pd.DataFrame(schedule_data)
        
        # Read existing file to preserve teachers sheet or create new one
        try:
            with pd.ExcelFile(filename) as xls:
                teachers_df = pd.read_excel(xls, sheet_name='teachers')
        except:
            # If teachers sheet doesn't exist, create it
            teachers_data = {'ФИО': [teacher.name for teacher in teachers]}
            # Add 10 columns for unavailable dates
            for i in range(1, 11):
                teachers_data[f'Недоступная дата {i}'] = [''] * len(teachers)
            teachers_df = pd.DataFrame(teachers_data)
        
        # Ensure teachers_df has the required columns for unavailable dates
        for i in range(1, 11):
            col_name = f'Недоступная дата {i}'
            if col_name not in teachers_df.columns:
                teachers_df[col_name] = ''
        
        # Write both sheets to Excel file
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            teachers_df.to_excel(writer, sheet_name='teachers', index=False)
            schedule_df.to_excel(writer, sheet_name='sheduller', index=False)
        
        # Apply formatting to the sheduller sheet
        ExcelDataWriter._apply_formatting(filename, schedule, dates)
        
        print(f"Расписание записано в файл {filename}")
    
    @staticmethod
    def _apply_formatting(filename: str, schedule: Schedule, dates: List[date]):
        """
        Apply formatting to the sheduller sheet.
        
        Args:
            filename: Path to the Excel file
            schedule: Schedule object
            dates: List of dates in the schedule
        """
        # Load the workbook
        wb = load_workbook(filename)
        ws = wb['sheduller']
        
        # Define colors
        green_fill = PatternFill(start_color='00FF00', end_color='00FF00', fill_type='solid')
        orange_fill = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')
        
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
            if teacher_name:
                for date_obj in dates:
                    date_str = date_obj.strftime('%d.%m.%Y')
                    if date_str in date_columns:
                        col = date_columns[date_str]
                        role = schedule.get_role(teacher_name, date_obj)
                        cell = ws.cell(row=row, column=col)
                        cell_value = cell.value
                        if cell_value and isinstance(cell_value, str):
                            if "(У)" in cell_value:
                                cell.fill = green_fill
                            elif "(П)" in cell_value:
                                cell.fill = orange_fill
        
        # Save the workbook
        wb.save(filename)