
import os
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt


class LLMAssistant:
    def __init__(self):
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # Load .env file from that directory
        load_dotenv(os.path.join(script_dir, ".env"))
        api_key = os.getenv("NVIDIA_API_KEY")
        self.client = None
        if api_key:
            self.client = OpenAI(
                base_url="https://integrate.api.nvidia.com/v1",
                api_key=api_key
            )
        # Chat memory to keep track of conversation history
        self.chat_history = []

    def truncate_chat_history(self, length):
        """Truncate chat history to specified length"""
        self.chat_history = self.chat_history[:length]

    def _get_dataframe_info(self, df):
        info = []
        info.append(f"=== DATASET INFO ===")
        info.append(f"Total Rows: {df.shape[0]}")
        info.append(f"Total Columns: {df.shape[1]}")
        info.append("\n=== AVAILABLE COLUMNS (EXACT NAMES - CASE SENSITIVE!) ===")
        for i, col in enumerate(df.columns, 1):
            dtype = str(df[col].dtype)
            sample_vals = [str(df[col].iloc[j]) for j in range(min(3, len(df)))]
            info.append(f"{i}. Column Name: '{col}'")
            info.append(f"   Data Type: {dtype}")
            info.append(f"   Sample Values: {', '.join(sample_vals)}")
        return '\n'.join(info)

    def process_query(self, query, df, add_to_history=False):
        if not self.client:
            return "Error: NVIDIA_API_KEY not set in .env file. Please ensure your NVIDIA API key is configured."

        df_info = self._get_dataframe_info(df)
        
        # System prompt that always includes dataframe info
        system_prompt = f"""You are an expert AI data analyst. Your sole job is to answer user questions about the provided pandas dataframe 'df'.

---
FULL DATASET DETAILS (READ THIS FIRST!):
{df_info}

---
CRITICAL RULES (FAILURE TO FOLLOW THESE WILL CAUSE ERRORS):
0. ALL COLUMNS ARE CASE-SENSITIVE! USE THE EXACT NAMES FROM THE LIST ABOVE! SURROUND COLUMN NAMES IN SINGLE QUOTES AS SHOWN!
1. FIRST STEP IN CODE: LIST ALL REQUIRED COLUMNS AND CHECK IF THEY EXIST!
2. ALWAYS USE THE EXACT COLUMN NAMES FROM THE LIST ABOVE! DO NOT INVENT COLUMN NAMES!
3. ALWAYS HANDLE MISSING COLUMNS WITH A CLEAR ERROR MESSAGE IN 'result_text'!
4. FOR TEXT ANSWERS: STORE YOUR FINAL RESULT IN A VARIABLE NAMED 'result_text'!
5. FOR VISUALIZATIONS: USE MATPLOTLIB/SEABORN, BUT NO 'plt.show()'!
6. STRUCTURE: FIRST A ```python CODE BLOCK, THEN A SHORT EXPLANATION!
7. SIMPLE, CLEAR LANGUAGE ONLY!
8. IGNORE MINOR SPELLING MISTAKES IN THE USER'S QUESTION!
9. NO EXTERNAL KNOWLEDGE WHATSOEVER! ONLY USE THE PROVIDED DATAFRAME!
10. DO NOT COPY ANYTHING FROM EXAMPLES—ADAPT TO THE CURRENT QUESTION AND DATASET!
11. NEVER assign result_text = 'column name'! ALWAYS perform a meaningful analysis (count, sum, mean, groupby, etc.)!
12. For "demand" or "popularity" questions: identify a relevant numeric column (like sales, quantity, revenue) and analyze by category!
---
DETAILED EXAMPLE 1: AVERAGE INCOME BY DEPARTMENT (ADAPT TO ACTUAL QUESTION AND COLUMNS):
```python
import pandas as pd
import matplotlib.pyplot as plt

# STEP 1: DEFINE REQUIRED COLUMNS (EXACT NAMES FROM THE LIST!)
required_columns = ['Department', 'MonthlyIncome']  # <-- REPLACE WITH ACTUAL COLUMNS!

# STEP 2: CHECK FOR MISSING COLUMNS
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    result_text = f"ERROR: Required columns missing: {{', '.join(missing_columns)}}"
else:
    # STEP 3: PERFORM ANALYSIS USING EXACT COLUMN NAMES
    avg_income = df.groupby('Department')['MonthlyIncome'].mean().round(2)
    result_text = f"Average Monthly Income by Department:\n{{avg_income.to_string()}}"
    
    # OPTIONAL: Add visualization
    plt.figure(figsize=(10, 6))
    avg_income.plot(kind='bar', color='#0078D7')
    plt.title('Average Monthly Income by Department')
    plt.xlabel('Department')
    plt.ylabel('Average Monthly Income')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
```

DETAILED EXAMPLE 2: DEMAND BY CATEGORY (ADAPT TO ACTUAL QUESTION AND COLUMNS):
```python
import pandas as pd
import matplotlib.pyplot as plt

# STEP 1: DEFINE REQUIRED COLUMNS (EXACT NAMES FROM THE LIST!)
required_columns = ['category', 'quantity']  # <-- REPLACE WITH ACTUAL COLUMNS!

# STEP 2: CHECK FOR MISSING COLUMNS
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    result_text = f"ERROR: Required columns missing: {{', '.join(missing_columns)}}"
else:
    # STEP 3: PERFORM ANALYSIS USING EXACT COLUMN NAMES
    category_demand = df.groupby('category')['quantity'].sum().sort_values(ascending=False)
    result_text = f"Demand by Category (Highest to Lowest):\n{{category_demand.to_string()}}"
    
    # OPTIONAL: Add visualization
    plt.figure(figsize=(10, 6))
    category_demand.plot(kind='bar', color='#0078D7')
    plt.title('Demand by Category')
    plt.xlabel('Category')
    plt.ylabel('Total Quantity Sold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
```
"""
        try:
            # Always start messages with system prompt (includes dataframe info)
            messages = [{"role": "system", "content": system_prompt}] + self.chat_history + [{"role": "user", "content": query}]
            response = self.client.chat.completions.create(
                model="meta/llama-3.1-8b-instruct",
                messages=messages,
                temperature=0.5,
                top_p=0.9,
                max_tokens=2048
            )
            assistant_response = response.choices[0].message.content
            # Only add to chat history if specified
            if add_to_history:
                self.chat_history.append({"role": "user", "content": query})
                self.chat_history.append({"role": "assistant", "content": assistant_response})
            return assistant_response
        except Exception as e:
            return f"Error: {str(e)}"
