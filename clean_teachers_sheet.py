import pandas as pd

# Read the Excel file
try:
    # Read teachers sheet
    teachers_df = pd.read_excel('voskreska.xlsx', sheet_name='teachers')
    print("Current teachers sheet structure:")
    print(teachers_df)
    print("\nCurrent teachers sheet columns:")
    print(teachers_df.columns.tolist())
    
    # Keep only the ФИО column and the 10 unavailable date columns
    columns_to_keep = ['ФИО']
    for i in range(1, 11):
        col_name = f'Недоступная дата {i}'
        columns_to_keep.append(col_name)
    
    # Create a new DataFrame with only the required columns
    # Fill missing columns with empty strings
    new_teachers_data = {}
    for col in columns_to_keep:
        if col in teachers_df.columns:
            new_teachers_data[col] = teachers_df[col]
        else:
            new_teachers_data[col] = [''] * len(teachers_df)
    
    new_teachers_df = pd.DataFrame(new_teachers_data)
    
    # Read sheduller sheet
    sheduller_df = pd.read_excel('voskreska.xlsx', sheet_name='sheduller')
    
    # Write both sheets back to the Excel file
    with pd.ExcelWriter('voskreska.xlsx', engine='openpyxl') as writer:
        new_teachers_df.to_excel(writer, sheet_name='teachers', index=False)
        sheduller_df.to_excel(writer, sheet_name='sheduller', index=False)
    
    print("\nCleaned teachers sheet structure:")
    print(new_teachers_df)
    print("\nCleaned teachers sheet columns:")
    print(new_teachers_df.columns.tolist())
    
    print("\nExcel file cleaned successfully!")
    
except Exception as e:
    print(f"Error processing Excel file: {e}")