import pandas as pd
from datetime import datetime, timedelta

# Create sample teachers data
teachers_data = {
    'ФИО': [
        'Иванов Иван Иванович',
        'Петров Петр Петрович',
        'Сидоров Сидор Сидорович',
        'Козлов Алексей Владимирович',
        'Морозова Мария Сергеевна',
        'Новиков Дмитрий Андреевич'
    ]
}

teachers_df = pd.DataFrame(teachers_data)

# Create empty sheduller worksheet with proper structure
# Generate Sundays from January 18, 2026 to June 1, 2026
start_date = datetime(2026, 1, 18)
end_date = datetime(2026, 6, 1)

# Generate list of Sundays
sundays = []
current_date = start_date
while current_date <= end_date:
    sundays.append(current_date)
    current_date += timedelta(days=7)

# Create sheduller DataFrame with teachers as rows and dates as columns
sheduller_data = {}
sheduller_data['ФИО'] = teachers_data['ФИО']

# Add date columns (initially empty)
for sunday in sundays:
    date_str = sunday.strftime('%d.%m.%Y')
    sheduller_data[date_str] = [''] * len(teachers_data['ФИО'])

sheduller_df = pd.DataFrame(sheduller_data)

# Write to Excel file with two sheets
with pd.ExcelWriter('voskreska.xlsx', engine='openpyxl') as writer:
    teachers_df.to_excel(writer, sheet_name='teachers', index=False)
    sheduller_df.to_excel(writer, sheet_name='sheduller', index=False)

print(f"Created voskreska.xlsx with {len(teachers_df)} teachers and {len(sundays)} Sundays")
print("Teachers sheet:")
print(teachers_df)
print("\nSheduller sheet (structure):")
print(sheduller_df.head())