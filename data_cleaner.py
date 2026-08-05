import os
import json
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class BatchDataCleaner:
    """
    Automated batch data cleaner for CSV and JSON datasets.
    Handles duplicate removal, missing value detection, and normalization.
    """

    def __init__(self, output_dir: str = "./cleaned_data"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def clean_csv(self, file_path: str) -> str:
        """Cleans CSV data by stripping whitespace, handling missing values, and dropping duplicates."""
        logging.info(f"Cleaning CSV dataset: {file_path}")
        df = pd.read_csv(file_path)
        
        initial_rows = len(df)
        
        # Strip trailing/leading spaces from string columns
        df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)
        
        # Drop exact duplicate records
        df = df.drop_duplicates()
        
        # Fill missing numeric values with 0 and strings with 'UNKNOWN'
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                df[col] = df[col].fillna(0)
            else:
                df[col] = df[col].fillna("UNKNOWN")

        cleaned_count = len(df)
        output_path = os.path.join(self.output_dir, f"cleaned_{os.path.basename(file_path)}")
        df.to_csv(output_path, index=False)
        
        logging.info(f"CSV Cleaned: {initial_rows - cleaned_count} duplicate rows removed. Saved to {output_path}")
        return output_path

    def clean_json(self, file_path: str) -> str:
        """Validates and formats JSON structures, eliminating null key entries."""
        logging.info(f"Cleaning JSON file: {file_path}")
        with open(file_path, 'r') as f:
            data = json.load(f)

        if isinstance(data, list):
            # Filter out empty or null objects in list
            data = [item for item in data if item]
        elif isinstance(data, dict):
            # Remove keys with None/null values
            data = {k: v for k, v in data.items() if v is not None}

        output_path = os.path.join(self.output_dir, f"cleaned_{os.path.basename(file_path)}")
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=4)

        logging.info(f"JSON Cleaned and saved to {output_path}")
        return output_path

if __name__ == "__main__":
    cleaner = BatchDataCleaner()
    print("[+] Batch Data Cleaner initialized and ready for execution.")