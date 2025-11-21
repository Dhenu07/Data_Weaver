# controller/app_controller.py
import os
import matplotlib
from datetime import datetime
matplotlib.use('Agg')  # safe backend for saving charts (GUI will still show charts with pyplot)
from model.logger import Logger
from model.file_handler import FileHandler
from model.data_processor import DataProcessor
from model.analytics_engine import AnalyticsEngine
from model.report_generator import ReportGenerator
from model.llm_analyzer import LLMAnalyzer
from view.dashboard_view import DashboardView
from view.dashboard_view import VisualGenerator
from model.llm_analyzer import ChartReq


class AppController:
    def __init__(self):
        self.logger = Logger()
        self.file_handler = FileHandler(logger=self.logger)
        self.processor = DataProcessor(logger=self.logger)
        self.analytics = AnalyticsEngine(logger=self.logger)
        self.reporter = ReportGenerator(output_dir="output",logger=self.logger)
        self.analyzer = LLMAnalyzer(logger=self.logger)
        self.view = DashboardView(self)

    def run(self):
        # Launch GUI (blocking)
        self.logger.info("Starting DataWeaver (MVC)...")
        self.view.launch()

    # The following methods are called by the view (controller actions)
    def load_file_dialog(self):
        # Use view to pick file path; file loaded by file handler
        file_path = self.view.ask_file()
        if not file_path:
            return None, "No file chosen"
        df = self.file_handler.load_single_file(file_path)
        if df.empty:
            return None, f"Failed to load {file_path}"
        # set source filename attribute on controller for subsequent operations
        self.current_file = file_path
        return df, file_path

    def process_loaded_dataframe(self, df):
        # store raw df, then clean
        self.raw_df = df.copy()
        self.cleaned_df = self.processor.clean(df)
        return self.cleaned_df

    def generate_summary(self, df):
        summary = self.analytics.summary_statistics(df)
        return summary

    def export_reports(self, df, summary_df, source_filename):
        # save cleaned and summary in output
        cleaned_path = self.reporter.save_cleaned(df, source_filename)
        summary_path = self.reporter.save_summary(summary_df, source_filename)
        return cleaned_path, summary_path
    
    def analyze_and_visualize_all(self, df, filename, show_in_gui=False):
        """
        Ask the LLMAnalyzer for chart suggestions and generate all possible charts.
        """
        try:
            if df is None or df.empty:
                self.logger.warning("Empty DataFrame passed to analyze_and_visualize_all.")
                return []

            # Get suggestions from the LLM model
            chart_suggestions = self.analyzer.analyze_dataframe(df)
            if not chart_suggestions:
                self.logger.warning("No chart suggestions from LLMAnalyzer.")
                return []

            # Create an output folder specific to this file
            out_folder = self.reporter.ensure_folder_for_file(filename)
            saved_paths = []
             
            from view.dashboard_view import VisualGenerator
            vg = VisualGenerator(self.logger)

            # Generate charts
            for chart_req in chart_suggestions:
                saved_path = vg.generate_and_save_chart(df, chart_req, out_folder)
                if saved_path:
                    saved_paths.append(saved_path)

            if not saved_paths:
                self.logger.warning("LLMAnalyzer gave charts, but none were generated.")
                return []

            self.logger.info(f"Generated and saved {len(saved_paths)} charts.")
            return saved_paths

        except Exception as e:
            self.logger.exception(e)
            return []
        
    def generate_user_chart(self, df, x, y, chart_type, source_filename):
        """
        Generate a single chart requested by the user.
        - df: cleaned DataFrame
        - x: column name for x-axis (string)
        - y: column name for y-axis (string) or None
        - chart_type: string, one of supported chart types
        - source_filename: the original filename (used to place outputs in the per-file folder)
        Returns the saved image path or None.
        """
        try:
            # Normalize y (in UI we used "(None)" option)
            if isinstance(y, str) and y.strip() == "(None)":
                y = None

            # Validate columns
            if x not in df.columns:
                raise KeyError(f"X column '{x}' not found in DataFrame columns.")
            if y is not None and y not in df.columns:
                raise KeyError(f"Y column '{y}' not found in DataFrame columns.")

            # Build folder structure using ReportGenerator helper (keeps outputs grouped)
            base_folder = self.reporter._get_file_folder(source_filename)  # returns output/<basename>/
            # create a subfolder for user visuals with timestamp
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            vis_folder = os.path.join(base_folder, f"{os.path.splitext(os.path.basename(source_filename))[0]}_user_visuals_{ts}")
            os.makedirs(vis_folder, exist_ok=True)

            # Use the View's VisualGenerator for plotting (keeps plotting code in view layer)
            vg = VisualGenerator(self.logger)

            # Use the canonical ChartReq type for compatibility
            chart_req = ChartReq(chart_type=chart_type, x=x, y=y, notes="User requested visualization")

            saved_path = vg.generate_and_save_chart(df, chart_req, vis_folder)
            if saved_path:
                self.logger.info(f"User chart generated: {saved_path}")
            else:
                self.logger.warning("User chart generation returned no path (possibly unsupported chart type).")
            return saved_path

        except Exception as e:
            self.logger.exception(f"Error generating user chart: {e}")
            return None
    


    