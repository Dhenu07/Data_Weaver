# model/data_processor.py
import pandas as pd
import numpy as np
from model.logger import Logger

class DataProcessor:
    def __init__(self, logger=None):
        self.logger = logger or Logger()

    def infer_and_cast(self, df):
        df = df.copy()
        try:
            for col in df.columns:
                if col == '_source_file':
                    continue
                series = df[col]

                # Try numeric
                # replace commas and spaces then to numeric
                try:
                    cleaned = series.astype(str).str.replace(',', '').str.strip()
                    numeric = pd.to_numeric(cleaned, errors='coerce')
                    # if many values converted, accept numeric
                    num_converted = numeric.notna().sum()
                    if num_converted >= max(1, len(df) * 0.3):
                        df[col] = numeric
                        self.logger.info(f"Column '{col}' casted to numeric (converted {num_converted}).")
                        continue
                except Exception:
                    pass

                
                try:
                    parsed = pd.to_datetime(series, errors='coerce', infer_datetime_format=True)
                    if parsed.notna().sum() >= max(1, len(df) * 0.3):
                        df[col] = parsed
                        self.logger.info(f"Column '{col}' parsed as datetime (converted {parsed.notna().sum()}).")
                        continue
                except Exception:
                    pass

                
                df[col] = series.replace({'': None, 'None': None, 'nan': None, 'NaN': None})
            return df
        except Exception as e:
            self.logger.exception(e)
            return df

    def clean(self, df, strategy_numeric='mean'):
        df = df.copy()
        try:
            df = self.infer_and_cast(df)
            # numeric fill
            num_cols = df.select_dtypes(include=['number']).columns.tolist()
            for col in num_cols:
                if df[col].isnull().any():
                    if strategy_numeric == 'mean':
                        fill = df[col].mean()
                    elif strategy_numeric == 'median':
                        fill = df[col].median()
                    else:
                        fill = 0
                    df[col].fillna(fill, inplace=True)
                    self.logger.info(f"Filled numeric column '{col}' missing with {strategy_numeric}={fill}")

            
            obj_cols = [c for c in df.columns if c not in num_cols and not pd.api.types.is_datetime64_any_dtype(df[c])]
            for col in obj_cols:
                if df[col].isnull().any():
                    mode = None
                    try:
                        mode = df[col].mode(dropna=True)[0]
                        df[col].fillna(mode, inplace=True)
                        self.logger.info(f"Filled object column '{col}' missing with mode='{mode}'")
                    except Exception:
                        df[col].fillna('Unknown', inplace=True)
                        self.logger.info(f"Filled object column '{col}' missing with 'Unknown'")
            # drop exact duplicate rows
            before = len(df)
            df.drop_duplicates(inplace=True)
            after = len(df)
            self.logger.info(f"Dropped {before - after} duplicate rows")
            return df
        except Exception as e:
            self.logger.exception(e)
            return df
