
import pandas as pd
import numpy as np


class DataProfiler:
    def __init__(self, df):
        self.df = df
        
    def generate_profile(self):
        profile = []
        
        # Basic info
        profile.append("=== DATASET SUMMARY ===")
        profile.append(f"Number of rows: {self.df.shape[0]}")
        profile.append(f"Number of columns: {self.df.shape[1]}")
        profile.append(f"Memory usage: {self.df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
        profile.append("")
        
        # Column info
        profile.append("=== COLUMN INFORMATION ===")
        for col in self.df.columns:
            profile.append(f"\nColumn: {col}")
            profile.append(f"  Data type: {self.df[col].dtype}")
            profile.append(f"  Non-null values: {self.df[col].notnull().sum()}")
            profile.append(f"  Null values: {self.df[col].isnull().sum()}")
            profile.append(f"  Unique values: {self.df[col].nunique()}")
            
            if pd.api.types.is_numeric_dtype(self.df[col]):
                profile.append(f"  Min: {self.df[col].min()}")
                profile.append(f"  Max: {self.df[col].max()}")
                profile.append(f"  Mean: {self.df[col].mean():.2f}")
                profile.append(f"  Median: {self.df[col].median()}")
                profile.append(f"  Std: {self.df[col].std():.2f}")
                
        # Missing values summary
        profile.append("\n=== MISSING VALUES SUMMARY ===")
        missing = self.df.isnull().sum()
        missing = missing[missing > 0]
        if len(missing) > 0:
            for col, count in missing.items():
                profile.append(f"  {col}: {count} ({count / len(self.df) * 100:.2f}%)")
        else:
            profile.append("  No missing values found")
            
        # Duplicates
        profile.append("\n=== DUPLICATES ===")
        duplicates = self.df.duplicated().sum()
        profile.append(f"  Number of duplicate rows: {duplicates}")
        
        return '\n'.join(profile)

