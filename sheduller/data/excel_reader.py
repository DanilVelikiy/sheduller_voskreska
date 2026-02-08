import pandas as pd
from datetime import date
from typing import List, Tuple, Dict
from ..models.teacher import Teacher
from ..models.constraints import ScheduleConstraints

class ExcelDataReader:
    """Reads teacher data and constraints from Excel."""
    
    @staticmethod
    def read_teachers_and_constraints(filename: str) -> Tuple[List[Teacher], ScheduleConstraints]:
        """
        Read teachers list and constraints from Excel file.
        
        Returns:
            Tuple of (teachers_list, constraints)
        """
        try:
            df = pd.read_excel(filename, sheet_name='teachers')
            teachers = []
            constraints = ScheduleConstraints()
            
            # Read teachers and their unavailable dates
            for _, row in df.iterrows():
                teacher_name = row['ФИО']
                unavailable_dates = []
                
                # Check all "Недоступная дата" columns
                for i in range(1, 11):
                    date_col = f'Недоступная дата {i}'
                    if date_col in df.columns and pd.notna(row[date_col]):
                        unavailable_dates.append(row[date_col].date())
                
                teacher = Teacher(name=teacher_name, unavailable_dates=unavailable_dates)
                teachers.append(teacher)
                
                # Store constraints
                constraints.unavailable_dates[teacher_name] = unavailable_dates
            
            print(f"Прочитано {len(teachers)} учителей из файла {filename}")
            return teachers, constraints
            
        except Exception as e:
            print(f"Ошибка при чтении файла: {e}")
            return [], ScheduleConstraints()
    
    @staticmethod
    def read_existing_schedule(filename: str) -> Dict[str, Dict[date, str]]:
        """
        Read existing schedule from Excel file.
        
        Returns:
            Dictionary mapping teacher names to their date assignments
        """
        try:
            df = pd.read_excel(filename, sheet_name='sheduller')
            schedule = {}
            
            # Read teacher names from the first column
            teachers = df['ФИО'].tolist()
            
            # Read date columns and assignments
            for _, row in df.iterrows():
                teacher_name = row['ФИО']
                schedule[teacher_name] = {}
                
                # Process each date column
                for col_name in df.columns:
                    if col_name != 'ФИО' and col_name in df.columns:
                        # Convert column name to date
                        try:
                            date_obj = pd.datetime.strptime(col_name, '%d.%m.%Y').date()
                            value = row[col_name]
                            if pd.notna(value):
                                # Convert abbreviations back to full names
                                if value == "У":
                                    schedule[teacher_name][date_obj] = "учитель"
                                elif value == "П":
                                    schedule[teacher_name][date_obj] = "помошник"
                                else:
                                    schedule[teacher_name][date_obj] = str(value)
                        except ValueError:
                            # Skip columns that aren't dates
                            continue
            
            return schedule
        except Exception as e:
            print(f"Ошибка при чтении существующего расписания: {e}")
            return {}