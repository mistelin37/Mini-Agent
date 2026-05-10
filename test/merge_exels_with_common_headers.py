import os
import pandas as pd

def merge_excel_files(directory):
    # Get a list of all Excel files in the directory
    excel_files = [f for f in os.listdir(directory) if f.endswith('.xlsx') or f.endswith('.xls')]
    
    # Initialize an empty DataFrame to store the merged data
    merged_df = None
    
    for file in excel_files:
        file_path = os.path.join(directory, file)
        # Read each Excel file into a DataFrame
        df = pd.read_excel(file_path)
        
        # If it's the first file, assign it to merged_df
        if merged_df is None:
            merged_df = df.copy()
        else:
            # Append data from the current file, dropping duplicate headers
            merged_df = pd.concat([merged_df, df], ignore_index=True).drop_duplicates(keep='first')
    
    # Save the merged DataFrame to a new Excel file
    merged_df.to_excel(os.path.join(directory, 'merged_output.xlsx'), index=False)

# Call the function with the current directory
merge_excel_files('.')