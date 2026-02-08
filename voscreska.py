import pandas as pd
import random
from datetime import datetime, timedelta

def read_teachers_from_excel(filename):
    """Read teachers list from Excel file"""
    try:
        df = pd.read_excel(filename, sheet_name='teachers')
        teachers = df['ФИО'].tolist()
        # Also read unavailable dates for each teacher
        unavailable_dates = {}
        for _, row in df.iterrows():
            teacher = row['ФИО']
            unavailable_dates[teacher] = []
            # Check all "Недоступная дата" columns
            for i in range(1, 11):
                date_col = f'Недоступная дата {i}'
                if date_col in df.columns and pd.notna(row[date_col]):
                    unavailable_dates[teacher].append(row[date_col].date())
        print(f"Прочитано {len(teachers)} учителей из файла {filename}")
        return teachers, unavailable_dates
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")
        return [], {}

def generate_schedule_dates(start_date, end_date):
    """Generate list of Sundays between start_date and end_date"""
    sundays = []
    current_date = start_date
    while current_date <= end_date:
        sundays.append(current_date)
        current_date += timedelta(days=7)
    return sundays

def create_balanced_schedule(teachers, dates, unavailable_dates):
    """Create a balanced schedule where each teacher is equally distributed as teacher and assistant"""
    # Initialize schedule dictionary with empty strings for all teacher-date combinations
    schedule = {}
    for teacher in teachers:
        schedule[teacher] = {}
        for date in dates:
            schedule[teacher][date] = ""
    
    num_teachers = len(teachers)
    
    # For each date, assign one teacher as "учитель" and one as "помошник"
    for i, date in enumerate(dates):
        # Find available teachers for this date
        available_teachers = []
        for teacher in teachers:
            # Check if teacher is available on this date
            # Convert date to the same format as unavailable_dates
            date_to_check = date.date() if isinstance(date, datetime) else date
            teacher_unavailable_dates = unavailable_dates.get(teacher, [])
            # Convert all unavailable dates to date objects for comparison
            unavailable_date_objects = []
            for unavailable_date in teacher_unavailable_dates:
                if hasattr(unavailable_date, 'date'):
                    unavailable_date_objects.append(unavailable_date.date())
                else:
                    unavailable_date_objects.append(unavailable_date)
            
            if date_to_check not in unavailable_date_objects:
                available_teachers.append(teacher)
        
        # If we don't have enough available teachers, skip this date
        if len(available_teachers) < 2:
            print(f"Недостаточно доступных учителей для даты {date.strftime('%d.%m.%Y')}")
            continue
        
        # Special case: On January 18, 2026, ensure Даня is the teacher
        if date.date() == datetime(2026, 1, 18).date():
            # Find Даня in available teachers
            dans_index = -1
            for idx, teacher in enumerate(available_teachers):
                if teacher == "Даня":
                    dans_index = idx
                    break
            
            # If Даня is available, make him the teacher
            if dans_index != -1:
                teacher = available_teachers[dans_index]
                # Choose a different assistant (not Даня)
                assistant_idx = (dans_index + 1) % len(available_teachers)
                if assistant_idx == dans_index:
                    assistant_idx = (dans_index + 2) % len(available_teachers)
                assistant = available_teachers[assistant_idx]
            else:
                # If Даня is not available, use the normal round-robin approach
                teacher_idx = i % len(available_teachers)
                assistant_idx = (i + 1) % len(available_teachers)
                teacher = available_teachers[teacher_idx]
                assistant = available_teachers[assistant_idx]
        else:
            # Use a round-robin approach among available teachers
            # Teacher index for "учитель" role
            teacher_idx = i % len(available_teachers)
            # Assistant index (next teacher in rotation)
            assistant_idx = (i + 1) % len(available_teachers)
            
            # Assign roles
            teacher = available_teachers[teacher_idx]
            assistant = available_teachers[assistant_idx]
        
        # Store the assignments
        schedule[teacher][date] = "учитель"
        schedule[assistant][date] = "помошник"
    
    return schedule

def write_schedule_to_excel(filename, teachers, schedule, dates):
    """Write schedule to Excel file"""
    # Create DataFrame for sheduller sheet
    schedule_data = {}
    schedule_data['ФИО'] = teachers
    
    # Add date columns with abbreviations
    for date in dates:
        date_str = date.strftime('%d.%m.%Y')
        schedule_data[date_str] = []
        
        for teacher in teachers:
            value = schedule[teacher].get(date, "")
            # Use abbreviations
            if value == "учитель":
                schedule_data[date_str].append("У")
            elif value == "помошник":
                schedule_data[date_str].append("П")
            else:
                schedule_data[date_str].append("")
    
    schedule_df = pd.DataFrame(schedule_data)
    
    # Read existing file to preserve teachers sheet
    try:
        with pd.ExcelFile(filename) as xls:
            teachers_df = pd.read_excel(xls, sheet_name='teachers')
    except:
        # If teachers sheet doesn't exist, create it with 10 additional columns for unavailable dates
        teachers_data = {'ФИО': teachers}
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
    from openpyxl import load_workbook
    from openpyxl.styles import PatternFill
    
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
        teacher = ws.cell(row=row, column=1).value
        if teacher in schedule:
            for date in dates:
                date_str = date.strftime('%d.%m.%Y')
                if date_str in date_columns:
                    col = date_columns[date_str]
                    value = schedule[teacher].get(date, "")
                    cell = ws.cell(row=row, column=col)
                    if value == "учитель":
                        cell.fill = green_fill
                    elif value == "помошник":
                        cell.fill = orange_fill
    
    # Save the workbook
    wb.save(filename)
    
    print(f"Расписание записано в файл {filename}")

def print_schedule_summary(teachers, schedule, dates):
    """Print summary of teacher assignments"""
    print("\nСводка по распределению ролей:")
    for teacher in teachers:
        teacher_count = sum(1 for date in dates if schedule[teacher].get(date) == "учитель")
        assistant_count = sum(1 for date in dates if schedule[teacher].get(date) == "помошник")
        print(f"{teacher}: учитель - {teacher_count} раз, помошник - {assistant_count} раз")

def main():
    # Read teachers from Excel file
    teachers, unavailable_dates = read_teachers_from_excel('voskreska.xlsx')
    
    if not teachers:
        print("Не удалось прочитать список учителей")
        return
    
    # Generate schedule dates (Sundays from January 18, 2026 to June 28, 2026)
    start_date = datetime(2026, 1, 18)
    end_date = datetime(2026, 6, 28)
    dates = generate_schedule_dates(start_date, end_date)
    
    print(f"Создание расписания для {len(dates)} воскресений")
    print(f"Время: 10:00-11:00, Кабинет: 315")
    
    # Create balanced schedule
    schedule = create_balanced_schedule(teachers, dates, unavailable_dates)
    
    # Print summary
    print_schedule_summary(teachers, schedule, dates)
    
    # Write schedule to Excel file
    write_schedule_to_excel('voskreska.xlsx', teachers, schedule, dates)
    
    print("Расписание успешно создано и записано в файл")

if __name__ == "__main__":
    main()