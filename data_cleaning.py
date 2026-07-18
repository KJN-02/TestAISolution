
import pandas as pd
import numpy as np
import re


class DataCleaner:
    def __init__(self, df):
        self.original_df = df.copy()
        self.df = df.copy()
        self.report = []
        
    def clean(self):
        self.report.append("# DATA CLEANING REPORT")
        self.report.append("---")
        self.report.append(f"Initial Row Count: {len(self.df)}")
        self.report.append(f"Initial Column Count: {len(self.df.columns)}")
        self.report.append("---")
        
        # Step 1: Standardize column names
        self._standardize_column_names()
        
        # Step 2: Remove duplicates
        self._remove_duplicates()
        
        # Step 3: Handle missing values
        self._handle_missing_values()
        
        # Step 4: Convert data types
        self._convert_data_types()
        
        # Step 5: Parse dates
        self._parse_dates()
        
        self.report.append("---")
        self.report.append(f"Final Row Count: {len(self.df)}")
        self.report.append(f"Final Column Count: {len(self.df.columns)}")
        
        return self.df
        
    def _standardize_column_names(self):
        original_cols = self.df.columns.tolist()
        new_cols = [self._clean_column_name(col) for col in original_cols]
        self.df.columns = new_cols
        
        if original_cols != new_cols:
            self.report.append("\n## Step 1: Standardized Column Names")
            for orig, new in zip(original_cols, new_cols):
                if orig != new:
                    self.report.append(f"  • {orig} → {new}")
        else:
            self.report.append("\n## Step 1: Standardized Column Names")
            self.report.append("  • No changes needed")
        
    def _clean_column_name(self, col):
        # Remove special characters, replace spaces with underscores, lowercase
        col = re.sub(r'[^\w\s]', '', col)
        col = col.strip().lower().replace(' ', '_')
        return col
        
    def _remove_duplicates(self):
        initial_count = len(self.df)
        self.df = self.df.drop_duplicates()
        removed = initial_count - len(self.df)
        
        self.report.append("\n## Step 2: Remove Duplicates")
        self.report.append(f"  • Initial Rows: {initial_count}")
        self.report.append(f"  • Duplicates Removed: {removed}")
        self.report.append(f"  • Final Rows: {len(self.df)}")
        
    def _handle_missing_values(self):
        self.report.append("\n## Step 3: Handle Missing Values")
        any_missing = False
        
        for col in self.df.columns:
            missing_count = self.df[col].isnull().sum()
            if missing_count > 0:
                any_missing = True
                missing_pct = (missing_count / len(self.df)) * 100
                
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    median = self.df[col].median()
                    self.df[col] = self.df[col].fillna(median)
                    self.report.append(f"  • {col}")
                    self.report.append(f"    - Missing Values: {missing_count} ({missing_pct:.1f}%)")
                    self.report.append(f"    - Action: Filled with Median ({median:.2f})")
                else:
                    mode = self.df[col].mode()[0] if not self.df[col].mode().empty else 'Unknown'
                    self.df[col] = self.df[col].fillna(mode)
                    self.report.append(f"  • {col}")
                    self.report.append(f"    - Missing Values: {missing_count} ({missing_pct:.1f}%)")
                    self.report.append(f"    - Action: Filled with Mode ({mode})")
        
        if not any_missing:
            self.report.append("  • No missing values found")
                    
    def _convert_data_types(self):
        self.report.append("\n## Step 4: Convert Data Types")
        any_conversions = False
        
        for col in self.df.columns:
            if self.df[col].dtype == 'object':
                try:
                    self.df[col] = pd.to_numeric(self.df[col])
                    any_conversions = True
                    self.report.append(f"  • {col}: Object → Numeric")
                except:
                    pass
        
        if not any_conversions:
            self.report.append("  • No data type conversions needed")
                    
    def _parse_dates(self):
        self.report.append("\n## Step 5: Parse Date Columns")
        any_parsed = False
        
        for col in self.df.columns:
            if self.df[col].dtype == 'object':
                try:
                    parsed = pd.to_datetime(self.df[col], errors='coerce')
                    if parsed.notnull().sum() > 0.8 * len(self.df):
                        self.df[col] = parsed
                        any_parsed = True
                        self.report.append(f"  • {col}: Object → DateTime")
                except:
                    pass
        
        if not any_parsed:
            self.report.append("  • No date columns detected")
                    
    def generate_report(self):
        return '\n'.join(self.report)

