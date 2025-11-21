# model/llm_analyzer.py

import os
import pandas as pd
import json
from model.logger import Logger
from collections import namedtuple
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

ChartReq = namedtuple("ChartReq", ["chart_type", "x", "y", "notes"])


class LLMAnalyzer:
    def __init__(self, logger=None, gemini_api_key=None, model_name="gemini-2.5-pro"):
        self.logger = logger or Logger()
        self.model_name = model_name

        # Load Gemini API key
        self.gemini_api_key = gemini_api_key or os.environ.get("GEMINI_API_KEY")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in environment or arguments.")
        
        # Configure Gemini client
        genai.configure(api_key=self.gemini_api_key)

    def _build_prompt(self, df: pd.DataFrame, max_cols=5) -> str:
        """
        Build a detailed prompt describing the DataFrame to help Gemini analyze and recommend visualizations.
        """
        cols = df.columns.tolist()
        sample_cols = cols[:max_cols]
        col_info = []
        for c in sample_cols:
            dtype = str(df[c].dtype)
            nunique = int(df[c].nunique(dropna=True)) if c in df else None
            col_info.append(f"- Column `{c}`: type={dtype}, unique_values≈{nunique}")
        col_info_text = "\n".join(col_info)

        prompt = (
        "You are an expert data visualization assistant specialized in analytics dashboards using Python and Matplotlib/Seaborn. "
        "Given a dataset with the following columns:\n"
        f"{col_info_text}\n\n"
        "Your task is to suggest all possible **analytical visualizations** for all  the columns in the data that would reveal insights about the data.\n"
        "Make suggestions that go beyond simple charts — include meaningful comparisons, trends, distributions, and correlations.And make sure you need to analyse each and every possibility in the file\n\n"
        "Each visualization suggestion must be represented as a JSON object with these keys:\n"
        "  - chart_type: one of ['Bar', 'Line', 'Pie', 'Scatter', 'Histogram', 'Box', 'Heatmap', 'Pairplot', 'StackedBar', 'Area', 'Countplot']\n"
        "  - x: x-axis column name\n"
        "  - y: y-axis column name (or null if not applicable)\n"
        "  - notes: a concise description of what insight the chart reveals\n"
        "  - show_values: true if numeric values should be displayed on the chart (for example, values above each bar)\n\n"
        "### Important Visualization Guidelines:\n"
        "1. For Bar and StackedBar charts — ensure that numeric values (aggregated results) are displayed on top of each bar.\n"
        "2. For Line and Area charts — emphasize trend analysis over time or categories and ensure that numeric values (aggregated results) are displayed above the point.\n"
        "3. For Scatter and Pairplot — focus on correlation between numeric columns.\n"
        "4. For Box and Histogram — highlight distributions and outliers.\n"
        "5. For Heatmap — use for correlation matrices or grouped comparisons.\n"
        "6. For Countplot — show frequency counts of categorical columns at the side without interepting the plot.\n"
        "7. Always prefer variety: include at least one of each relevant type based on column data.\n\n"
        "Ensure that for Bar, StackedBar, Countplot, and Area charts, the numeric values are displayed clearly on the chart using data labels above bars or points."

        "Respond **strictly** as a JSON array, for example:\n"
        "[\n"
        "  {\"chart_type\":\"Bar\",\"x\":\"Department\",\"y\":\"Salary\",\"notes\":\"Average salary by department\",\"show_values\":true},\n"
        "  {\"chart_type\":\"Line\",\"x\":\"Month\",\"y\":\"Revenue\",\"notes\":\"Monthly revenue trend\",\"show_values\":false},\n"
        "  {\"chart_type\":\"Heatmap\",\"x\":\"Correlation\",\"y\":null,\"notes\":\"Correlation between numeric columns\",\"show_values\":false}\n"
        "]\n\n"
        "Now, analyze the dataset columns and generate your **best and most diverse visualization suggestions** in this format only.**Important Note** Give me minimum totaly 20-30 charts where each and every chart need to be present" )

        return prompt

    def analyze_dataframe(self, df: pd.DataFrame) -> list[ChartReq]:
        """
        Send dataset info to Gemini and parse visualization suggestions from its response.
        """
        try:
            if df.empty:
                self.logger.warning("Empty DataFrame passed to LLMAnalyzer.")
                return []

            prompt = self._build_prompt(df)
            self.logger.info("✅ Sending prompt to Gemini for visualization analysis...")
            try:
                model = genai.GenerativeModel(self.model_name)
                response = model.generate_content(prompt)
            except Exception as e:
                # Fallback to gemini-pro if the newer model isn't available
                self.logger.warning("Model not found, falling back to gemini-pro.")
                model = genai.GenerativeModel("gemini-2.5-pro")
                response = model.generate_content(prompt)

            text = response.text.strip()
            self.logger.info("✅ Received response from Gemini.")


            # Attempt to parse JSON response
            try:
                # Gemini may sometimes output text with code fences, clean it
                if text.startswith("```json"):
                    text = text.replace("```json", "").replace("```", "").strip()
                suggestions_raw = json.loads(text)
            except json.JSONDecodeError:
                self.logger.error("Gemini response not valid JSON. Falling back to empty list.")
                suggestions_raw = []

            suggestions = []
            for item in suggestions_raw:
                ct = item.get("chart_type")
                x = item.get("x")
                y = item.get("y")
                notes = item.get("notes")
                if ct and x:
                    suggestions.append(ChartReq(chart_type=ct, x=x, y=y, notes=notes))

            self.logger.info(f"GeminiAnalyzer suggested {len(suggestions)} chart(s).")
            return suggestions

        except Exception as e:
            self.logger.exception(e)
            return []
