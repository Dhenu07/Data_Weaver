# model/file_handler.py
import os
import pandas as pd
from model.logger import Logger

class FileHandler:
    SUPPORTED = ('.csv', '.xlsx', '.xls', '.json')

    def __init__(self, data_dir="data", logger=None):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.logger = logger or Logger()

    def load_files(self):
        """Load all supported files from data_dir and concat into one DataFrame."""
        dfs = []
        try:
            files = [f for f in os.listdir(self.data_dir) if f.lower().endswith(self.SUPPORTED)]
            if not files:
                self.logger.warning(f"No supported files in {self.data_dir}")
                return pd.DataFrame()

            for f in files:
                path = os.path.join(self.data_dir, f)
                df = self.load_single_file(path)
                if not df.empty:
                    df['_source_file'] = f  # track origin
                    dfs.append(df)
            if dfs:
                combined = pd.concat(dfs, ignore_index=True, sort=False)
                self.logger.info(f"Loaded and merged {len(dfs)} files.")
                return combined
            else:
                return pd.DataFrame()
        except Exception as e:
            self.logger.exception(e)
            return pd.DataFrame()

    def load_single_file(self, file_path):
        """Load a single file and return DataFrame."""
        try:
            _, ext = os.path.splitext(file_path)
            ext = ext.lower()
            if ext == '.csv':
                df = pd.read_csv(file_path, dtype=str, keep_default_na=False, na_values=['', 'NaN', 'nan'])
            elif ext in ('.xlsx', '.xls'):
                df = pd.read_excel(file_path, dtype=str)
            elif ext == '.json':
                df = pd.read_json(file_path, dtype=False)
            else:
                raise ValueError("Unsupported file extension.")
            self.logger.info(f"Loaded file {os.path.basename(file_path)} with shape {df.shape}")
            return df
        except Exception as e:
            self.logger.exception(e)
            return pd.DataFrame()
