
import pandas as pd
import json
import xml.etree.ElementTree as ET


class DataIngestion:
    def __init__(self):
        pass
        
    def load_data(self, file_path):
        file_extension = file_path.split('.')[-1].lower()
        
        if file_extension == 'csv':
            return self._load_csv(file_path)
        elif file_extension in ['xlsx', 'xls']:
            return self._load_excel(file_path)
        elif file_extension == 'json':
            return self._load_json(file_path)
        elif file_extension == 'xml':
            return self._load_xml(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
            
    def _load_csv(self, file_path):
        return pd.read_csv(file_path)
        
    def _load_excel(self, file_path):
        return pd.read_excel(file_path)
        
    def _load_json(self, file_path):
        with open(file_path, 'r') as f:
            data = json.load(f)
            
        if isinstance(data, list):
            return pd.DataFrame(data)
        elif isinstance(data, dict):
            # Try to find a list in the dict
            for key, value in data.items():
                if isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
                    return pd.DataFrame(value)
            return pd.DataFrame([data])
        else:
            raise ValueError("Invalid JSON format")
            
    def _load_xml(self, file_path):
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        data = []
        for child in root:
            row = {}
            for subchild in child:
                row[subchild.tag] = subchild.text
            data.append(row)
            
        return pd.DataFrame(data)

