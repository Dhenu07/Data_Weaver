# view/dashboard_view.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd
import os
import seaborn as sns
from datetime import datetime

class VisualGenerator:
    """Utility to generate and save charts from ChartReq (from analyzer)."""
    def __init__(self, logger):
        self.logger = logger

    def generate_and_save_chart(self, df, chart_req, out_folder):
        try:
            chart_type = chart_req.chart_type
            x = chart_req.x
            y = chart_req.y
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            safe_x = str(x).replace('/', '_') if x else ''
            safe_y = str(y).replace('/', '_') if y else ''
            filename = f"{safe_x}__{safe_y}__{chart_type}__{timestamp}.png"
            path = os.path.join(out_folder, filename)

            # Setup figure
            plt.figure(figsize=(8, 5))
            ax = plt.gca()

            # ─── Standard Charts ─────────────────────────────────────    
            if chart_type == "Line" and y:
                # Compute the average y for each x to match what lineplot displays
                line_data = df.groupby(x, dropna=False)[y].mean().reset_index()

                sns.lineplot(data=line_data, x=x, y=y, marker='o', ax=ax)

                # Annotate each point with its value (only one per point)
                for i, row in line_data.iterrows():
                    ax.text(
                        row[x], row[y],
                        f"{row[y]:.1f}",
                        ha='center', va='bottom', fontsize=9, color='black'
                    )

                ax.set_xlabel(x)
                ax.set_ylabel(y)


            elif chart_type == "Bar" and y:
                grouped = df.groupby(x, dropna=False)[y].mean().sort_values(ascending=False)
                bars = grouped.plot(kind='bar', ax=ax)
                ax.bar_label(bars.containers[0], fmt="%.1f", padding=3)
                ax.set_xlabel(x); ax.set_ylabel(f"Avg {y}")

            elif chart_type == "StackedBar" and y:
                pivot = df.pivot_table(index=x, columns=y, aggfunc='size', fill_value=0)
                pivot.plot(kind='bar', stacked=True, ax=ax, figsize=(8, 5))

                ax.set_xlabel(x)
                ax.set_ylabel("Count")
                ax.set_title(f"StackedBar: {x} vs {y}")

                # Move legend outside the chart area on the right
                ax.legend(
                    title=y,
                    bbox_to_anchor=(1.05, 1),   # Move legend outside
                    loc='upper left',
                    borderaxespad=0.,
                    fontsize=8,
                    title_fontsize=9
                )

                # Tight layout to prevent clipping
                plt.tight_layout(rect=[0, 0, 0.85, 1])


            elif chart_type == "Pie":
                data = df[x].value_counts()
                data.plot(kind='pie', autopct='%1.1f%%', ax=ax, startangle=90)
                ax.set_ylabel('')

            elif chart_type == "Scatter" and y:
                sns.scatterplot(data=df, x=x, y=y, ax=ax)

                # Annotate each point with its (x, y) value
                for i, row in df.iterrows():
                    ax.text(
                        row[x], row[y],
                        f"{row[y]:.1f}",
                        ha='center', va='bottom', fontsize=9, color='black'
                    )

                ax.set_xlabel(x)
                ax.set_ylabel(y)

            elif chart_type == "Histogram":
                hist = sns.histplot(df[x].dropna(), bins=20, kde=True, ax=ax)

                for patch in hist.patches:
                    height = patch.get_height()
                    if height > 0:
                        ax.text(
                            patch.get_x() + patch.get_width() / 2,   
                            height,                                 
                            f"{int(height)}",                        
                            ha="center", va="bottom", fontsize=9, color="black"
                        )

                ax.set_xlabel(x)
                ax.set_ylabel("Count")

            # ─── Advanced Analytical Charts ─────────────────────────
            elif chart_type == "Box" and y:
                sns.boxplot(data=df, x=x, y=y, ax=ax)
                ax.set_xlabel(x); ax.set_ylabel(y)

            elif chart_type == "Heatmap":
                numeric_df = df.select_dtypes(include='number')
                corr = numeric_df.corr()
                sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", ax=ax)
                ax.set_title("Correlation Heatmap")

            elif chart_type == "Pairplot":
                sns.pairplot(df.select_dtypes(include='number'))
                plt.suptitle("Pairplot of Numerical Columns", y=1.02)

            elif chart_type == "Area" and y:
                df_sorted = df.sort_values(by=x)
                plt.fill_between(df_sorted[x], df_sorted[y], alpha=0.5)
                plt.plot(df_sorted[x], df_sorted[y], marker='o')
                ax.set_xlabel(x); ax.set_ylabel(y)

            elif chart_type == "Countplot":
                sns.countplot(data=df, x=x, ax=ax)
                for container in ax.containers:
                    ax.bar_label(container, fmt='%d', padding=3)
                ax.set_xlabel(x); ax.set_ylabel("Count")

            else:
                self.logger.warning(f"⚠️ Skipping chart generation for unsupported type: {chart_type}")
                plt.close()
                return None

            # ─── Common Formatting ──────────────────────────────────
            ax.set_title(f"{chart_type}: {x}" + (f" vs {y}" if y else ""))
            plt.tight_layout()
            plt.savefig(path)
            plt.close()

            self.logger.info(f"✅ Saved chart: {path}")
            return path

        except Exception as e:
            self.logger.exception(f"💥 Error in chart generation ({chart_type}): {e}")
            return None


class DashboardView:
    def __init__(self, controller):
        self.controller = controller
        self.logger = controller.logger
        self.root = None
        self.current_df = None
        self.current_filename = None

    def launch(self):
        self.root = tk.Tk()
        self.root.title("DataWeaver - Dashboard")
        self.root.geometry("1100x700")
        self.root.configure(bg="#f7f7f7")

        header = tk.Label(self.root, text="DataWeaver Dashboard", font=("Segoe UI", 18, "bold"), bg="#f7f7f7")
        header.pack(pady=8)

        # Buttons
        btn_frame = tk.Frame(self.root, bg="#f7f7f7")
        btn_frame.pack(pady=6)

        ttk.Button(btn_frame, text="Load File", command=self.on_load).grid(row=0, column=0, padx=8)
        # REMOVED Clean Data button
        ttk.Button(btn_frame, text="Generate Summary", command=self.on_summary).grid(row=0, column=1, padx=8)
        ttk.Button(btn_frame, text="Visualize By AI", command=self.on_visualize_all).grid(row=0, column=2, padx=8)
        ttk.Button(btn_frame, text="Visualize by User", command=self.on_visualize_user).grid(row=0, column=3, padx=8)
        ttk.Button(btn_frame, text="Export Reports", command=self.on_export).grid(row=0, column=4, padx=8)

        # Log box
        self.log_box = tk.Text(self.root, height=8, width=120, state='disabled', bg='#ffffff')
        self.log_box.pack(pady=8)

        # Table area
        self.table_frame = tk.Frame(self.root, bg="#f7f7f7")
        self.table_frame.pack(fill='both', expand=True, padx=8, pady=8)

        self.root.mainloop()

    # --- UI helpers ---
    def ask_file(self):
        f = filedialog.askopenfilename(title="Select data file", filetypes=[("Data files", "*.csv *.xlsx *.json"), ("All files", "*.*")])
        return f

    def log(self, msg):
        self.logger.info(msg)
        self.log_box.config(state='normal')
        self.log_box.insert('end', msg + "\n")
        self.log_box.config(state='disabled')
        self.log_box.see('end')

    def show_table(self, df, rows=20):
        for w in self.table_frame.winfo_children():
            w.destroy()
        if df is None or df.empty:
            lbl = tk.Label(self.table_frame, text="No data to display", bg="#f7f7f7")
            lbl.pack()
            return
        cols = list(df.columns)
        tree = ttk.Treeview(self.table_frame, columns=cols, show='headings', height=min(rows, 25))
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120, anchor='center')
        for _, row in df.head(rows).iterrows():
            tree.insert('', 'end', values=[str(x) if not pd.isna(x) else "" for x in row.tolist()])
        tree.pack(fill='both', expand=True)

    # --- Button callbacks ---
    def on_load(self):
        df, info = self.controller.load_file_dialog()
        if df is None:
            self.log(f"Load canceled or failed: {info}")
            messagebox.showwarning("Load", info)
            return

        self.current_filename = info
        self.log(f"Loaded file: {info}")

        # ✅ Automatically clean the data after loading
        cleaned_df = self.controller.process_loaded_dataframe(df)
        self.current_df = cleaned_df

        # Show cleaned data directly
        self.show_table(cleaned_df)
        self.log("Data automatically cleaned and displayed.")
        messagebox.showinfo("Load Complete", "File loaded and cleaned successfully!")

    def on_clean(self):
        if self.current_df is None:
            messagebox.showwarning("Clean", "Load a file first.")
            return
        cleaned = self.controller.process_loaded_dataframe(self.current_df)
        self.current_df = cleaned
        self.show_table(cleaned)
        self.log("Data cleaned.")

    def on_summary(self):
        if self.current_df is None:
            messagebox.showwarning("Summary", "Load and clean a file first.")
            return
        summary = self.controller.generate_summary(self.current_df)
        # display summary as table
        self.show_table(summary)
        self.log("Summary generated.")

    def on_export(self):
        if self.current_df is None or self.current_filename is None:
            messagebox.showwarning("Export", "Load and clean a file first.")
            return
        cleaned_path, summary_path = self.controller.export_reports(self.current_df, self.controller.generate_summary(self.current_df), self.current_filename)
        msg = f"Exported: cleaned->{cleaned_path}, summary->{summary_path}"
        self.log(msg)
        messagebox.showinfo("Export", msg)

    def on_visualize_all(self):
        """
        Trigger the LLM-based analysis and visualization generation.
        """
        if self.current_df is None or self.current_filename is None:
            messagebox.showwarning("Visualize", "Load and clean a file first.")
            return

        confirm = messagebox.askyesno(
            "Visualize By AI",
            "This will analyze your data using LLM and auto-generate charts.\nDo you want to continue?"
        )
        if not confirm:
            return

        self.log("Analyzing dataframe with LLM and generating visualizations...")

        saved = self.controller.analyze_and_visualize_all(
            self.current_df, self.current_filename, show_in_gui=False
        )

        if saved:
            self.log(f"✅ Generated {len(saved)} charts:")
            for s in saved[:5]:
                self.log(f" - {os.path.basename(s)}")
            messagebox.showinfo("Visualize", f"Generated {len(saved)} chart(s). Check output folder.")
        else:
            self.log("⚠️ No charts were generated.")
            messagebox.showinfo("Visualize", "No charts were generated.")
    
    def on_visualize_user(self):
        """Allow user to select X, Y, and chart type manually."""
        if self.current_df is None:
            messagebox.showwarning("Visualize", "Load a dataset first.")
            return

        # Destroy previous frames (if any)
        for w in self.table_frame.winfo_children():
            w.destroy()

        frame = tk.Frame(self.table_frame, bg="#f7f7f7")
        frame.pack(pady=15)

        tk.Label(frame, text="Select X-axis:", bg="#f7f7f7").grid(row=0, column=0, padx=5, pady=5)
        tk.Label(frame, text="Select Y-axis:", bg="#f7f7f7").grid(row=1, column=0, padx=5, pady=5)
        tk.Label(frame, text="Select Chart Type:", bg="#f7f7f7").grid(row=2, column=0, padx=5, pady=5)

        cols = list(self.current_df.columns)
        x_var = tk.StringVar(value=cols[0] if cols else "")
        y_var = tk.StringVar(value=cols[1] if len(cols) > 1 else "")
        chart_var = tk.StringVar(value="Bar")

        x_menu = ttk.Combobox(frame, textvariable=x_var, values=cols, state="readonly", width=25)
        y_menu = ttk.Combobox(frame, textvariable=y_var, values=["(None)"] + cols, state="readonly", width=25)
        chart_menu = ttk.Combobox(
            frame,
            textvariable=chart_var,
            values=["Bar", "Line", "Pie", "Scatter", "Histogram", "Box", "Area", "Countplot", "Heatmap","StackedBar"],
            state="readonly",
            width=25
        )

        x_menu.grid(row=0, column=1, padx=5)
        y_menu.grid(row=1, column=1, padx=5)
        chart_menu.grid(row=2, column=1, padx=5)

        def generate_user_chart():
            x = x_var.get()
            y = y_var.get() if y_var.get() != "(None)" else None
            chart_type = chart_var.get()

            if not x or not chart_type:
                messagebox.showwarning("Visualize", "Select at least X-axis and chart type.")
                return

            self.log(f"User requested chart: {chart_type} ({x} vs {y})")
            result = self.controller.generate_user_chart(self.current_df, x, y, chart_type, self.current_filename)

            if result:
                self.log(f"✅ User chart saved: {result}")

                # --- Display saved chart in a new dialog box ---
                from PIL import Image, ImageTk

                chart_window = tk.Toplevel()
                chart_window.title(f"{chart_type} Chart - {x} vs {y}")
                chart_window.geometry("700x700")

                try:
                    # Open and display the saved chart
                    chart_window = tk.Toplevel(self.root if hasattr(self, "root") else None)
                    chart_window.title(f"{chart_type} Chart - {x} vs {y}")
                    chart_window.geometry("900x700")

                    img = Image.open(result)
                    img = img.resize((850, 600))
                    img_tk = ImageTk.PhotoImage(img)

                    label = tk.Label(chart_window, image=img_tk)
                    label.image = img_tk  # Keep reference
                    label.pack(pady=10)

                    tk.Button(chart_window, text="Close", command=chart_window.destroy,
                            bg="#dc3545", fg="white", width=10).pack(pady=10)

                    messagebox.showinfo("Chart Saved", f"Chart generated and saved to:\n{result}")


                except Exception as e:
                    self.log(f"⚠️ Error displaying chart: {e}")
                    messagebox.showerror("Error", f"Error displaying chart:\n{e}")

            else:
                messagebox.showerror("Error", "Failed to generate chart. Check logs.")


        ttk.Button(frame, text="Generate Chart", command=generate_user_chart).grid(row=3, column=0, columnspan=2, pady=10)

