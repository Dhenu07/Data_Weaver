import os
import json
from datetime import datetime
import pandas as pd
from model.logger import Logger


class ReportGenerator:
    def __init__(self, output_dir="output", logger=None):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.logger = logger or Logger()
        self.logger.info(f"ReportGenerator initialized with output directory: {self.output_dir}")

    def _get_file_folder(self, source_filename):
        """Create (if not exists) a dedicated subfolder for each source file."""
        name = os.path.splitext(os.path.basename(source_filename))[0]
        folder_path = os.path.join(self.output_dir, name)
        os.makedirs(folder_path, exist_ok=True)
        return folder_path

    def save_cleaned(self, df, source_filename):
        try:
            folder = self._get_file_folder(source_filename)
            name = os.path.splitext(os.path.basename(source_filename))[0]
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            outname = f"{name}__cleaned__{timestamp}.csv"
            path = os.path.join(folder, outname)
            df.to_csv(path, index=False)
            self.logger.info(f"Saved cleaned data to {path}")
            return path
        except Exception as e:
            self.logger.exception(e)
            return None

    def save_summary(self, summary_df, source_filename):
        try:
            folder = self._get_file_folder(source_filename)
            name = os.path.splitext(os.path.basename(source_filename))[0]
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            excel_path = os.path.join(folder, f"{name}__summary__{timestamp}.xlsx")
            json_path = os.path.join(folder, f"{name}__summary__{timestamp}.json")

            summary_df.to_excel(excel_path, index=True)
            summary_df.fillna('').to_json(json_path, orient='index', indent=4)

            self.logger.info(f"Saved summary Excel to {excel_path}")
            self.logger.info(f"Saved summary JSON to {json_path}")

            return excel_path
        except Exception as e:
            self.logger.exception(e)
            return None

    def ensure_folder_for_file(self, source_filename):
        """Create a dedicated visuals folder inside that file’s subfolder."""
        try:
            parent_folder = self._get_file_folder(source_filename)
            name = os.path.splitext(os.path.basename(source_filename))[0]
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            folder = os.path.join(parent_folder, f"{name}_visuals_{timestamp}")
            os.makedirs(folder, exist_ok=True)
            self.logger.info(f"Visualization folder created: {folder}")
            return folder
        except Exception as e:
            self.logger.exception(e)
            return self.output_dir
