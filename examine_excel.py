import pandas as pd

# Read the Excel file
try:
    # Read teachers sheet
    teachers_df = pd.read_excel('voskreska.xlsx', sheet_name='teachers')
    print("Teachers sheet structure:")
    print(teachers_df)
    print("\nTeachers sheet columns:")
    print(teachers_df.columns.tolist())
    
    # Read sheduller sheet
    sheduller_df = pd.read_excel('voskreska.xlsx', sheet_name='sheduller')
    print("\nSheduller sheet structure:")
    print(sheduller_df.head())
    print("\nSheduller sheet columns:")
    print(sheduller_df.columns.tolist())
    
except Exception as e:
    print(f"Error reading Excel file: {e}")