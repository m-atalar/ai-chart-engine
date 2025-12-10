"""
Data Analyzer - Analyzes DataFrame to detect column types and data characteristics
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class DataProfile:
    """Profile of analyzed data"""
    numeric_cols: List[str]
    categorical_cols: List[str]
    date_cols: List[str]
    text_cols: List[str]
    is_time_series: bool
    has_ordered_data: bool
    row_count: int
    column_count: int
    group_observation_types: Dict[str, str]  # {cat_col: "single" | "multiple"}


class DataAnalyzer:
    """
    Analyzes Pandas DataFrame to determine data types and characteristics.

    Methods:
    - analyze_dataframe(df) → DataProfile
    - detect_column_type(series) → str
    - is_time_series(df, col) → bool
    - is_ordered(df, col) → bool
    - count_observations_per_group(df, cat_col, num_col) → str
    """

    # Date-related keywords
    DATE_KEYWORDS = ['date', 'time', 'tarih', 'timestamp', 'year', 'month', 'day', 'zaman']

    def analyze_dataframe(self, df: pd.DataFrame) -> DataProfile:
        """
        Analyze entire DataFrame and categorize all columns.

        Args:
            df: Input DataFrame

        Returns:
            DataProfile: Complete data profile
        """
        numeric_cols = []
        categorical_cols = []
        date_cols = []
        text_cols = []

        # Analyze each column
        for col in df.columns:
            col_type = self.detect_column_type(df[col])

            if col_type == "numeric":
                numeric_cols.append(col)
            elif col_type == "categorical":
                categorical_cols.append(col)
            elif col_type == "date":
                date_cols.append(col)
            elif col_type == "text":
                text_cols.append(col)

        # Check if data has time series characteristics
        is_ts = self._is_dataframe_time_series(df, date_cols)

        # Check if numeric columns are ordered
        has_ordered = self._has_ordered_numeric_cols(df, numeric_cols)

        # Analyze group observation patterns
        group_obs_types = {}
        if categorical_cols and numeric_cols:
            for cat_col in categorical_cols:
                for num_col in numeric_cols:
                    key = f"{cat_col}_{num_col}"
                    group_obs_types[key] = self.count_observations_per_group(df, cat_col, num_col)

        return DataProfile(
            numeric_cols=numeric_cols,
            categorical_cols=categorical_cols,
            date_cols=date_cols,
            text_cols=text_cols,
            is_time_series=is_ts,
            has_ordered_data=has_ordered or is_ts,
            row_count=len(df),
            column_count=len(df.columns),
            group_observation_types=group_obs_types
        )

    def detect_column_type(self, series: pd.Series) -> str:
        """
        Detect type of a single column.

        Args:
            series: Pandas Series

        Returns:
            str: "numeric", "categorical", "date", or "text"
        """
        # Check for numeric type
        if pd.api.types.is_numeric_dtype(series):
            return "numeric"

        # Check for datetime type
        if pd.api.types.is_datetime64_any_dtype(series):
            return "date"

        # Check for boolean type
        if pd.api.types.is_bool_dtype(series):
            return "categorical"

        # For object/string types, need more analysis
        if pd.api.types.is_object_dtype(series):
            # Try to parse as date
            if self._is_parseable_as_date(series):
                return "date"

            # Calculate unique ratio
            unique_ratio = series.nunique() / len(series)

            # If unique ratio is low, likely categorical
            if unique_ratio < 0.3:
                return "categorical"
            else:
                return "text"

        return "text"

    def is_time_series(self, df: pd.DataFrame, col: str) -> bool:
        """
        Check if a column represents a time series.

        Args:
            df: DataFrame
            col: Column name

        Returns:
            bool: True if column is time series
        """
        # Check if column name contains date keywords
        col_lower = col.lower()
        if any(keyword in col_lower for keyword in self.DATE_KEYWORDS):
            # Check if values are sorted
            if self._is_column_sorted(df[col]):
                return True

        # Check if column is datetime type and sorted
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            if self._is_column_sorted(df[col]):
                return True

        return False

    def is_ordered(self, df: pd.DataFrame, col: str) -> bool:
        """
        Check if a numeric column is ordered (sorted).

        Args:
            df: DataFrame
            col: Column name

        Returns:
            bool: True if column is ordered
        """
        if not pd.api.types.is_numeric_dtype(df[col]):
            return False

        return self._is_column_sorted(df[col])

    def count_observations_per_group(self, df: pd.DataFrame, cat_col: str, num_col: str) -> str:
        """
        Count observations per category group.

        Args:
            df: DataFrame
            cat_col: Categorical column name
            num_col: Numeric column name (used for filtering only)

        Returns:
            str: "single" if groups have ~1 observation, "multiple" otherwise
        """
        # Count observations per group
        counts = df.groupby(cat_col).size()
        avg_count = counts.mean()

        # If average count is low, likely single observation per group
        return "single" if avg_count <= 1.5 else "multiple"

    def _is_dataframe_time_series(self, df: pd.DataFrame, date_cols: List[str]) -> bool:
        """
        Check if DataFrame represents time series data.

        Args:
            df: DataFrame
            date_cols: List of detected date columns

        Returns:
            bool: True if DataFrame is time series
        """
        if not date_cols:
            return False

        # Check if any date column is sorted
        for col in date_cols:
            if col in df.columns:
                if self.is_time_series(df, col):
                    return True

        return False

    def _has_ordered_numeric_cols(self, df: pd.DataFrame, numeric_cols: List[str]) -> bool:
        """
        Check if any numeric columns are ordered.

        Args:
            df: DataFrame
            numeric_cols: List of numeric column names

        Returns:
            bool: True if at least one numeric column is ordered
        """
        for col in numeric_cols:
            if self.is_ordered(df, col):
                return True
        return False

    def _is_column_sorted(self, series: pd.Series, ascending_threshold: float = 0.8) -> bool:
        """
        Check if a column is sorted (mostly ascending or descending).

        Args:
            series: Pandas Series
            ascending_threshold: Threshold for considering series as sorted

        Returns:
            bool: True if series is sorted
        """
        # Remove NaN values
        clean_series = series.dropna()

        if len(clean_series) < 2:
            return False

        # Check ascending
        ascending = (clean_series.diff().dropna() >= 0).mean()
        if ascending >= ascending_threshold:
            return True

        # Check descending
        descending = (clean_series.diff().dropna() <= 0).mean()
        if descending >= ascending_threshold:
            return True

        return False

    def _is_parseable_as_date(self, series: pd.Series, sample_size: int = 100) -> bool:
        """
        Check if a string column can be parsed as dates.

        Args:
            series: Pandas Series
            sample_size: Number of values to sample for testing

        Returns:
            bool: True if values can be parsed as dates
        """
        # Sample non-null values
        sample = series.dropna().head(sample_size)

        if len(sample) == 0:
            return False

        # Try to parse as datetime
        try:
            parsed = pd.to_datetime(sample, errors='coerce')
            # If most values are successfully parsed, it's a date column
            success_rate = parsed.notna().mean()
            return success_rate > 0.7
        except Exception:
            return False
