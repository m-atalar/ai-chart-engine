"""
File Manager - Handles file operations, data preparation for R, and unique filename generation
"""

import uuid
import re
from datetime import datetime
from pathlib import Path
from typing import List
import pandas as pd
import streamlit as st

from config.settings import (
    TEMP_DATA_DIR,
    CHARTS_DIR,
    CSV_ENCODINGS,
    MAX_ROWS_FOR_PROCESSING
)


class FileManager:
    """
    Manages file operations for the AI Chart Engine.

    Responsibilities:
    - Load uploaded files (CSV/Excel)
    - Prepare data for R (convert to CSV)
    - Generate unique filenames for charts
    - Clean up temporary files
    """

    def __init__(self):
        self.temp_data_dir = Path(TEMP_DATA_DIR)
        self.charts_dir = Path(CHARTS_DIR)

    def load_file(self, uploaded_file) -> pd.DataFrame:
        """
        Load uploaded CSV or Excel file with encoding handling.

        Args:
            uploaded_file: Streamlit uploaded file object

        Returns:
            pd.DataFrame: Loaded dataframe

        Raises:
            ValueError: If file format is unsupported or unreadable
        """
        filename = uploaded_file.name.lower()

        try:
            if filename.endswith('.csv'):
                # Try different encodings
                for encoding in CSV_ENCODINGS:
                    try:
                        uploaded_file.seek(0)
                        df = pd.read_csv(uploaded_file, encoding=encoding)
                        return df
                    except UnicodeDecodeError:
                        continue
                raise ValueError(f"CSV encoding could not be detected. Tried: {', '.join(CSV_ENCODINGS)}")

            elif filename.endswith(('.xlsx', '.xls')):
                return pd.read_excel(uploaded_file)

            else:
                raise ValueError(f"Unsupported file format: {filename}")

        except Exception as e:
            raise ValueError(f"Error reading file: {str(e)}")

    def prepare_data_for_r(self, df: pd.DataFrame, columns: List[str], limit_rows: bool = True) -> str:
        """
        Prepare DataFrame for R by creating a temporary CSV file.

        Args:
            df: Source DataFrame
            columns: List of column names to include
            limit_rows: If True, limit to MAX_ROWS_FOR_PROCESSING rows

        Returns:
            str: Path to temporary CSV file
        """
        # Select only required columns
        subset_df = df[columns].copy()

        # Apply row limit if needed (user preference)
        if limit_rows and len(subset_df) > MAX_ROWS_FOR_PROCESSING:
            subset_df = subset_df.head(MAX_ROWS_FOR_PROCESSING)

        # Clean data
        subset_df = subset_df.dropna()  # Remove NA values

        # Clean column names (remove special characters, replace spaces with underscores)
        subset_df.columns = [self._sanitize_column_name(c) for c in subset_df.columns]

        # Convert datetime columns to string (R compatibility)
        for col in subset_df.columns:
            if pd.api.types.is_datetime64_any_dtype(subset_df[col]):
                subset_df[col] = subset_df[col].dt.strftime('%Y-%m-%d')

        # Generate unique temp filename
        temp_id = uuid.uuid4().hex[:12]
        temp_filename = f"temp_{temp_id}.csv"
        temp_path = self.temp_data_dir / temp_filename

        # Save to CSV
        subset_df.to_csv(temp_path, index=False, encoding='utf-8')

        return str(temp_path)

    def generate_chart_filename(self, chart_type: str, columns: dict, extension: str = "png") -> str:
        """
        Generate unique and descriptive filename for charts.

        Format: {chart_type}_{columns}_{YYYYMMDD_HHMMSS}_{uuid8}.{ext}
        Example: histogram_price_20241210_143052_a1b2c3d4.png

        Args:
            chart_type: Type of chart (e.g., "histogram", "scatterplot")
            columns: Dictionary of column mappings (e.g., {"x": "price", "y": "age"})
            extension: File extension (default: "png")

        Returns:
            str: Unique filename
        """
        # Timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # UUID (8 characters)
        unique_id = uuid.uuid4().hex[:8]

        # Column names (sanitized, max 30 characters total)
        col_names = "_".join([
            self._sanitize_filename(str(v))[:10]
            for v in columns.values()
            if v
        ])
        col_names = col_names[:30] if col_names else "data"

        # Clean chart type
        clean_chart_type = self._sanitize_filename(chart_type)

        return f"{clean_chart_type}_{col_names}_{timestamp}_{unique_id}.{extension}"

    def get_chart_path(self, filename: str) -> str:
        """
        Get full path for a chart file.

        Args:
            filename: Chart filename

        Returns:
            str: Full path to chart file
        """
        return str(self.charts_dir / filename)

    def cleanup_temp_files(self, older_than_hours: int = 24):
        """
        Clean up old temporary files.

        Args:
            older_than_hours: Remove files older than this many hours
        """
        import time
        current_time = time.time()
        cutoff_time = current_time - (older_than_hours * 3600)

        for temp_file in self.temp_data_dir.glob("temp_*.csv"):
            if temp_file.stat().st_mtime < cutoff_time:
                try:
                    temp_file.unlink()
                except Exception:
                    pass  # Ignore errors

    @staticmethod
    def _sanitize_filename(text: str) -> str:
        """
        Sanitize text for safe filename usage.

        Args:
            text: Input text

        Returns:
            str: Sanitized text (only alphanumeric and underscores)
        """
        return re.sub(r'[^a-zA-Z0-9_]', '', str(text).lower())

    @staticmethod
    def _sanitize_column_name(text: str) -> str:
        """
        Sanitize column name for R compatibility.

        Args:
            text: Column name

        Returns:
            str: Sanitized column name
        """
        # Replace spaces and hyphens with underscores
        text = str(text).replace(" ", "_").replace("-", "_")
        # Remove other special characters
        text = re.sub(r'[^a-zA-Z0-9_]', '', text)
        return text
