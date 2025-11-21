# model/logger.py
import os
import logging
from datetime import datetime
from rich.console import Console
from rich.logging import RichHandler

class Logger:
    """Singleton Logger using Rich for colorful, interactive terminal output, saved to logs per run."""
    _instance = None

    def __new__(cls, log_dir="logs"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init(log_dir)
        return cls._instance

    def _init(self, log_dir):
        # --- Ensure logs directory exists ---
        os.makedirs(log_dir, exist_ok=True)

        # --- Create a NEW file each run (with timestamp to the second) ---
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        logfile = os.path.join(log_dir, f"dataweaver_{timestamp}.log")

        # --- Rich console handler for colored output ---
        self.console = Console()

        rich_handler = RichHandler(
            console=self.console,
            rich_tracebacks=True,
            markup=True,
            show_time=True,
            show_path=False,
            log_time_format="[%X]"
        )
        rich_handler.setLevel(logging.INFO)

        # --- File handler for persistent logging ---
        file_handler = logging.FileHandler(logfile, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)

        # --- Configure logger ---
        self.logger = logging.getLogger("DataWeaver")
        self.logger.setLevel(logging.DEBUG)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(rich_handler)
        self.logger.propagate = False

        # --- Log startup message ---
        self.console.rule("[bold blue]🚀 DataWeaver Logging Started")
        self.logger.info(f"Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"Log file created at: {logfile}")

    # ---------- Rich Wrapper Methods ----------
    def info(self, msg):
        self.logger.info(f"✅ [bold green]{msg}[/bold green]")

    def warning(self, msg):
        self.logger.warning(f"⚠️ [yellow]{msg}[/yellow]")

    def error(self, msg):
        self.logger.error(f"❌ [bold red]{msg}[/bold red]")

    def exception(self, exc):
        self.logger.exception(f"💥 [bold red]Exception:[/bold red] {exc}")

    def success(self, msg):
        self.console.print(f"🌟 [bold cyan]{msg}[/bold cyan]")
        self.logger.info(msg)
