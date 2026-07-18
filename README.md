# BusinessAI: AI-Powered Data Analytics Platform

## Overview
BusinessAI is a desktop application that allows you to upload datasets, automatically clean and analyze data, and ask questions about your data using an AI assistant. The AI generates analysis using NVIDIA's Llama 3.1 model to generate Python code to analyze your data and provides clear explanations.

## Features
- **Data Upload**: Supports CSV, Excel, XML, and JSON files
- **Data Cleaning**: Automatic data cleaning and profiling
- **Exploratory Data Analysis (EDA)**: Automated EDA reports
- **AI Assistant**: Ask questions in natural language and get answers with charts and supporting data
- **Copy Results**: Copy text answers to clipboard
- **Download Graphs**: Save generated charts as PNG or PDF files
- **Scrollable Chat**: Use mouse wheel to scroll through chat history

## Installation

### Prerequisites
1. Python 3.8 or higher
2. NVIDIA API Key (for the AI assistant to work

### Setup
1. Clone or download this project files
2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   # source venv/bin/activate  # macOS/Linux
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project directory with your NVIDIA API key:
   ```env
   NVIDIA_API_KEY=your_api_key_here
   ```

## How to Use
1. Run the application:
   ```bash
   python main.py
   ```
2. Click "Upload Dataset" to select your data file
3. The application will automatically load, profile, clean, and run EDA on your data
4. Go to the different tabs to see:
   - **Data Preview**: View the raw and cleaned data
   - **Data Profiling**: Detailed statistics about your dataset
   - **Data Cleaning**: Data cleaning report
   - **Exploratory Analysis**: EDA report
   - **AI Assistant**: Ask questions in natural language!

### Asking Questions
Type your question in the input box at the bottom of the AI Assistant tab and click "Send" or press Enter. The AI will analyze your data and give you an answer with supporting data and optional chart

### Copying and Downloading
- Next to each message: Click "Copy" to copy text
- Below each chart: Click "Download" to save as PNG or PDF

## Project Structure
```
BusinessAI/
├── main.py              # Main application and GUI
├── llm_assistant.py    # AI assistant integration
├── data_ingestion.py   # Data loading
├── data_profiling.py  # Data profiling
├── data_cleaning.py  # Data cleaning
├── eda.py           # EDA
├── requirements.txt  # Dependencies
└── .env             # Environment variables (API key)
```

## Troubleshooting
- If the AI assistant isn't working: Make sure your NVIDIA API key is correctly set in .env
- If you get an error about missing modules: Run `pip install -r requirements.txt`


