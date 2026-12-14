import pandas as pd
import re

import sys
INPUT_CSV_DIR = sys.argv[1]
OUTPUT_CSV_DIR = sys.argv[2]

def process_sample_counts(input_csv, output_csv):
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: The file '{input_csv}' was not found.")
        return

    if 'File Name' not in df.columns:
        print("Error: Column 'File Name' not found in the CSV.")
        return

    # 1. Extract Name (everything before the last underscore)
    def extract_name(name):
        if isinstance(name, str) and '_' in name:
            return name.rsplit('_', 1)[0]
        return name

    # 2. Extract Resolution (looks for patterns like 100x, 200x, 400x)
    def extract_resolution(name):
        if isinstance(name, str):
            # Searches for one or more digits followed by 'x'
            match = re.search(r'(\d+x)', name)
            return match.group(1) if match else "Unknown"
        return "Unknown"

    # Create the new columns
    df['Name'] = df['File Name'].apply(extract_name)
    df['Resolution'] = df['File Name'].apply(extract_resolution)

    # 3. Count samples based on Name AND Resolution
    # We use .size() to count the number of rows for each unique pair
    summary = df.groupby(['Name', 'Resolution']).size().reset_index(name='Sample Count')

    # Save to CSV
    summary.to_csv(output_csv, index=False)
    print(f"Success! Detailed summary saved to '{output_csv}'.")

# Execution
process_sample_counts(INPUT_CSV_DIR, OUTPUT_CSV_DIR)