# model/analytics_engine.py
import pandas as pd
from model.logger import Logger

class AnalyticsEngine:
    def __init__(self, logger=None):
        self.logger = logger or Logger()

    def summary_statistics(self, df):
        try:
            if df.empty:
                return pd.DataFrame()
            stats = {}
            for col in df.columns:
                if col == '_source_file':
                    continue
                ser = df[col]
                if pd.api.types.is_numeric_dtype(ser):
                    stats[col] = {
                        'count': int(ser.count()),
                        'mean': float(ser.mean()) if ser.count() else None,
                        'std': float(ser.std()) if ser.count() else None,
                        'min': float(ser.min()) if ser.count() else None,
                        'max': float(ser.max()) if ser.count() else None
                    }
                else:
                    stats[col] = {
                        'count': int(ser.count()),
                        'unique': int(ser.nunique(dropna=True)),
                        'top': ser.mode().iloc[0] if not ser.mode().empty else None
                    }
            summary_df = pd.DataFrame(stats).T
            self.logger.info("Generated summary statistics.")
            return summary_df
        except Exception as e:
            self.logger.exception(e)
            return pd.DataFrame()

    def top_n(self, df, col, n=5, ascending=False):
        try:
            if col not in df.columns:
                raise KeyError(col)
            return df.sort_values(by=col, ascending=ascending).head(n)
        except Exception as e:
            self.logger.exception(e)
            return df.head(n)
