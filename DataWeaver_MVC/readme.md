# 🧩 DataWeaver

**DataWeaver** is a Python-based data analysis and visualization desktop application built using the **MVC (Model-View-Controller)** architecture with **Tkinter** as the GUI framework.  
It helps users **import datasets, clean data, summarize insights, generate reports, and visualize results dynamically** — all in one unified interface.

---

## 📘 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Workflow](#workflow)
- [Modules Explained](#modules-explained)
- [How to Run](#how-to-run)
- [Dependencies](#dependencies)
- [Output Files](#output-files)
- [Future Enhancements](#future-enhancements)

---

## 🚀 Overview

DataWeaver is designed to simplify **data analysis automation**.  
It reads raw files (CSV/Excel), processes and cleans data, generates detailed summary reports, and provides meaningful visualizations.  
Users can interact with it through a **Tkinter-based dashboard**.

The project uses **modular architecture** — separating the logic into models, views, and controllers — ensuring clarity, scalability, and maintainability.

---

## ✨ Features

- 📂 Load multiple CSV/Excel datasets easily  
- 🧹 Automatic data cleaning and validation  
- 📊 Generate detailed statistical summaries  
- 🧠 Intelligent analysis via `LLMAnalyzer` (AI-based insights)  
- 📈 Data visualization (bar charts, pie charts, etc.)  
- 🪵 Logging system to monitor all processes  
- 📁 Automatic report generation in CSV, Excel, and JSON formats  
- ⚙️ Organized MVC design  

---

## 🏗 Architecture

DataWeaver follows the **MVC pattern**:

- **Model** → Handles backend logic like data cleaning, analytics, and report generation.
- **View** → The Tkinter dashboard that displays user interface and charts.
- **Controller** → Bridges the user interactions (View) with backend logic (Model).

---

## 📁 Folder Structure

DataWeaver/
│
├── main.py # Application entry point
│
├── controller/
│ └── app_controller.py # Connects View & Model, manages control flow
│
├── model/
│ ├── file_handler.py # Handles file loading & format validation
│ ├── data_processor.py # Cleans and processes the dataset
│ ├── analytic_engine.py # Performs numeric & categorical analysis
│ ├── llm_analyzer.py # AI-based descriptive insights generator
│ ├── report_generator.py # Generates and saves reports
│ └── logger.py # Logging system for tracking app activity
│
└── view/
└── dashboard_view.py # Tkinter GUI for user interaction



---

## 🔄 Workflow (Control Flow)

1. **Application Starts**  
   `main.py` → Creates an instance of `AppController` → launches the dashboard.

2. **User Uploads a File**  
   - The GUI (`DashboardView`) triggers `AppController.load_file()`.
   - Controller calls `FileHandler` to read and validate the file.
   - Logger records each step.

3. **Data Cleaning & Processing**  
   - `DataProcessor` cleans missing or duplicate data.
   - Cleaned file is saved via `ReportGenerator.save_cleaned()`.

4. **Data Analysis**  
   - `AnalyticEngine` computes summaries like mean, median, and frequency.
   - `LLMAnalyzer` (optional) generates narrative insights.

5. **Report Generation**  
   - `ReportGenerator.save_summary()` stores summaries in Excel and JSON.

6. **Visualization**  
   - User clicks “Visualize” → Chart is generated dynamically in a dialog window.

7. **Logging & Output**  
   - `Logger` maintains a complete execution log.
   - Reports and visuals are saved in structured output folders.

---

## 🧠 Modules Explained

### 🧩 main.py
- The entry point of the application.
- Initializes `AppController` and starts the Tkinter main loop.

### 🧠 controller/app_controller.py
- Acts as the communication bridge.
- Handles button clicks and user actions from the GUI.
- Delegates tasks to respective models and updates the view.
- Key Methods:
  - `load_file()`
  - `clean_data()`
  - `analyze_data()`
  - `visualize_data()`

### 🗂 model/file_handler.py
- Handles reading files (CSV, XLSX).
- Validates file type and converts data to DataFrame.
- Returns loaded DataFrame to the controller.

### 🧹 model/data_processor.py
- Cleans data by removing duplicates, nulls, and formatting issues.
- Ensures consistent schema and returns a cleaned DataFrame.

### 📊 model/analytic_engine.py
- Performs statistical and categorical summarization.
- Creates summary DataFrames with metrics like:
  - Count, Mean, Std, Min, Max
  - Value counts for categorical data

### 🤖 model/llm_analyzer.py
- Uses language model-based analysis to describe trends or anomalies.
- Returns short text insights to display in the dashboard.

### 🧾 model/report_generator.py
- Handles saving of cleaned data, summaries, and visualizations.
- Creates timestamped folders automatically for organization.
- Key Methods:
  - `_get_file_folder()` – creates subfolder for each dataset
  - `save_cleaned()` – saves processed data
  - `save_summary()` – exports Excel & JSON summaries
  - `ensure_folder_for_file()` – creates visualization folder

### 🪵 model/logger.py
- Manages structured logging.
- Captures events like file upload, cleaning, analysis, and visualization.

### 🖥 view/dashboard_view.py
- The Tkinter GUI for user interaction.
- Contains buttons for:
  - Upload File
  - Clean Data
  - Analyze
  - Visualize
- Displays outputs in labels, tables, and dialog boxes.
- Uses Matplotlib for plotting charts in popup windows.

---