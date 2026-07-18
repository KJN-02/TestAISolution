import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64


class EDA:
    def __init__(self, df):
        self.df = df
        
    def generate_eda_report(self):
        report = []
        
        report.append("# EXPLORATORY DATA ANALYSIS (EDA) REPORT")
        report.append("---")
        
        # Dataset overview
        report.append("## 1. Dataset Overview")
        report.append(f"  • Number of Rows: {len(self.df)}")
        report.append(f"  • Number of Columns: {len(self.df.columns)}")
        report.append("  • Columns:")
        for i, col in enumerate(self.df.columns, 1):
            dtype = str(self.df[col].dtype)
            report.append(f"    {i}. {col} ({dtype})")
        report.append("---")
        
        # Numeric columns descriptive stats
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            report.append("## 2. Descriptive Statistics (Numeric Columns)")
            desc_stats = self.df[numeric_cols].describe().round(2)
            report.append(desc_stats.to_string())
            report.append("---")
        else:
            report.append("## 2. Descriptive Statistics")
            report.append("  • No numeric columns found in the dataset")
            report.append("---")
        
        # Categorical columns summary
        categorical_cols = self.df.select_dtypes(include=['object', 'category', 'bool']).columns
        if len(categorical_cols) > 0:
            report.append("## 3. Categorical Columns Summary")
            for col in categorical_cols:
                report.append(f"\n  • {col}:")
                report.append(f"    - Unique Values: {self.df[col].nunique()}")
                value_counts = self.df[col].value_counts().head(10)  # Show top 10 values
                report.append(f"    - Top Values:")
                for val, count in value_counts.items():
                    pct = (count / len(self.df)) * 100
                    report.append(f"      - {val}: {count} ({pct:.1f}%)")
            report.append("---")
        
        # Correlation matrix
        if len(numeric_cols) >= 2:
            report.append("## 4. Correlation Matrix (Numeric Columns)")
            corr_matrix = self.df[numeric_cols].corr().round(2)
            report.append(corr_matrix.to_string())
            report.append("\n  Note: Values range from -1 (perfect negative correlation) to +1 (perfect positive correlation)")
            report.append("---")
        
        # Missing values recap
        report.append("## 5. Missing Values Recap")
        missing = self.df.isnull().sum()
        missing_pct = (missing / len(self.df)) * 100
        missing_df = pd.DataFrame({"Count": missing, "Percentage": missing_pct.round(2)})
        missing_df = missing_df[missing_df["Count"] > 0]
        if len(missing_df) > 0:
            report.append(missing_df.to_string())
        else:
            report.append("  • No missing values detected in any column")
        
        return '\n'.join(report)
