"""
Chart Decision Engine - Determines appropriate charts based on "From Data to Viz" methodology
"""

import pandas as pd
from typing import List, Dict
from dataclasses import dataclass
from itertools import combinations

from core.data_analyzer import DataProfile
from config.settings import MAX_CHARTS_TO_GENERATE


@dataclass
class ChartRecommendation:
    """Recommendation for a chart"""
    chart_type: str          # "histogram", "scatterplot", etc.
    category: str            # "Tek Sayısal Değişken", etc.
    columns: Dict[str, str]  # {"x": "col1", "y": "col2"}
    description: str         # Turkish description
    priority: int            # 1-5 (1 = highest priority)
    template_name: str       # Template module name (e.g., "single_numeric")


class ChartDecisionEngine:
    """
    Decides which charts to generate based on data characteristics.

    Implements "From Data to Viz" decision tree with priority ordering.
    """

    def decide_charts(self, profile: DataProfile, df: pd.DataFrame) -> List[ChartRecommendation]:
        """
        Decide which charts to generate based on data profile.

        Args:
            profile: Data profile from DataAnalyzer
            df: Original DataFrame (for additional checks)

        Returns:
            List[ChartRecommendation]: List of recommended charts (max MAX_CHARTS_TO_GENERATE)
        """
        recommendations = []

        # 1. Single Numeric Variable
        recommendations.extend(self._decide_single_numeric(profile))

        # 2. Two Numeric Variables
        recommendations.extend(self._decide_two_numeric(profile))

        # 3. Three Numeric Variables
        recommendations.extend(self._decide_three_numeric(profile))

        # 4. Multiple Numeric Variables (4+)
        recommendations.extend(self._decide_multi_numeric(profile))

        # 5. One Numeric + One Categorical
        recommendations.extend(self._decide_num_cat(profile, df))

        # 6. One Categorical + Multiple Numeric
        recommendations.extend(self._decide_cat_multi_num(profile))

        # Sort by priority and limit to MAX_CHARTS_TO_GENERATE
        recommendations.sort(key=lambda x: x.priority)
        return recommendations[:MAX_CHARTS_TO_GENERATE]

    def _decide_single_numeric(self, profile: DataProfile) -> List[ChartRecommendation]:
        """Single numeric variable: Histogram, Density"""
        recommendations = []

        if len(profile.numeric_cols) >= 1:
            for col in profile.numeric_cols:
                # Histogram (priority 1)
                recommendations.append(ChartRecommendation(
                    chart_type="histogram",
                    category="Tek Sayısal Değişken Analizi",
                    columns={"x": col},
                    description=f"{col} değişkeninin frekans dağılımı (Histogram)",
                    priority=1,
                    template_name="single_numeric"
                ))

                # Density Plot (priority 2)
                recommendations.append(ChartRecommendation(
                    chart_type="density",
                    category="Tek Sayısal Değişken Analizi",
                    columns={"x": col},
                    description=f"{col} değişkeninin yoğunluk dağılımı (Density Plot)",
                    priority=2,
                    template_name="single_numeric"
                ))

        return recommendations

    def _decide_two_numeric(self, profile: DataProfile) -> List[ChartRecommendation]:
        """Two numeric variables: Scatter, Line, Area, etc."""
        recommendations = []

        if len(profile.numeric_cols) >= 2:
            # Get first two numeric columns (or use combinations)
            pairs = list(combinations(profile.numeric_cols, 2))[:3]  # Max 3 pairs

            for col1, col2 in pairs:
                if profile.is_time_series or profile.has_ordered_data:
                    # Time Series / Ordered Data
                    # Line Plot (priority 1)
                    recommendations.append(ChartRecommendation(
                        chart_type="line_plot",
                        category="Zaman Serisi / Sıralı Veri Analizi",
                        columns={"x": col1, "y": col2},
                        description=f"{col2} değişkeninin {col1}'e göre değişimi (Çizgi Grafiği)",
                        priority=1,
                        template_name="time_series"
                    ))

                    # Area Plot (priority 2)
                    recommendations.append(ChartRecommendation(
                        chart_type="area_plot",
                        category="Zaman Serisi / Sıralı Veri Analizi",
                        columns={"x": col1, "y": col2},
                        description=f"{col2} değişkeninin hacimli gösterimi (Alan Grafiği)",
                        priority=2,
                        template_name="time_series"
                    ))
                else:
                    # Not Ordered - Scatter, Hexbin, 2D Density
                    # Scatterplot (priority 1)
                    recommendations.append(ChartRecommendation(
                        chart_type="scatterplot",
                        category="İki Sayısal Değişken İlişkisi",
                        columns={"x": col1, "y": col2},
                        description=f"{col1} ve {col2} arasındaki ilişki (Dağılım Grafiği)",
                        priority=1,
                        template_name="two_numeric"
                    ))

                    # Hexbin (priority 2, for large datasets)
                    if profile.row_count > 1000:
                        recommendations.append(ChartRecommendation(
                            chart_type="hexbin",
                            category="İki Sayısal Değişken İlişkisi",
                            columns={"x": col1, "y": col2},
                            description=f"{col1} ve {col2} yoğunluk analizi (Hexbin)",
                            priority=2,
                            template_name="two_numeric"
                        ))

        return recommendations

    def _decide_three_numeric(self, profile: DataProfile) -> List[ChartRecommendation]:
        """Three numeric variables: Bubble Plot"""
        recommendations = []

        if len(profile.numeric_cols) >= 3:
            # Use first three numeric columns
            col1, col2, col3 = profile.numeric_cols[:3]

            recommendations.append(ChartRecommendation(
                chart_type="bubble_plot",
                category="Üç Sayısal Değişken Analizi",
                columns={"x": col1, "y": col2, "size": col3},
                description=f"{col1}, {col2} ve {col3} ilişkisi (Baloncuk Grafiği)",
                priority=1,
                template_name="three_numeric"
            ))

        return recommendations

    def _decide_multi_numeric(self, profile: DataProfile) -> List[ChartRecommendation]:
        """Multiple numeric variables (4+): Correlogram, Heatmap, Parallel"""
        recommendations = []

        if len(profile.numeric_cols) >= 4:
            numeric_cols_str = ", ".join(profile.numeric_cols[:6])  # Max 6 for display

            # Correlogram (priority 1)
            recommendations.append(ChartRecommendation(
                chart_type="correlogram",
                category="Çoklu Sayısal Değişken Analizi",
                columns={"numeric_cols": profile.numeric_cols},
                description=f"Tüm sayısal değişkenler arası ilişkiler (Korelogram)",
                priority=1,
                template_name="multi_numeric"
            ))

            # Heatmap (priority 2)
            recommendations.append(ChartRecommendation(
                chart_type="heatmap",
                category="Çoklu Sayısal Değişken Analizi",
                columns={"numeric_cols": profile.numeric_cols},
                description=f"Korelasyon matrisi ısı haritası (Heatmap)",
                priority=2,
                template_name="multi_numeric"
            ))

        return recommendations

    def _decide_num_cat(self, profile: DataProfile, df: pd.DataFrame) -> List[ChartRecommendation]:
        """One Numeric + One Categorical: Bar, Lollipop, Boxplot, Violin, etc."""
        recommendations = []

        if profile.numeric_cols and profile.categorical_cols:
            # Take first pairs
            for num_col in profile.numeric_cols[:2]:
                for cat_col in profile.categorical_cols[:2]:
                    # Determine observation type
                    key = f"{cat_col}_{num_col}"
                    obs_type = profile.group_observation_types.get(key, "multiple")

                    if obs_type == "single":
                        # Single observation per group: Bar, Lollipop, Treemap
                        # Barplot (priority 1)
                        recommendations.append(ChartRecommendation(
                            chart_type="barplot",
                            category="Sayısal + Kategorik (Tek Gözlem)",
                            columns={"x": cat_col, "y": num_col},
                            description=f"{cat_col} kategorilerine göre {num_col} (Çubuk Grafik)",
                            priority=1,
                            template_name="num_cat_single"
                        ))

                        # Lollipop (priority 2)
                        recommendations.append(ChartRecommendation(
                            chart_type="lollipop",
                            category="Sayısal + Kategorik (Tek Gözlem)",
                            columns={"x": cat_col, "y": num_col},
                            description=f"{cat_col} kategorilerine göre {num_col} (Lollipop)",
                            priority=2,
                            template_name="num_cat_single"
                        ))

                    else:
                        # Multiple observations per group: Boxplot, Violin, Ridgeline
                        # Boxplot (priority 1)
                        recommendations.append(ChartRecommendation(
                            chart_type="boxplot",
                            category="Sayısal + Kategorik (Çoklu Gözlem)",
                            columns={"x": cat_col, "y": num_col},
                            description=f"{cat_col} gruplarına göre {num_col} dağılımı (Kutu Grafiği)",
                            priority=1,
                            template_name="num_cat_multi"
                        ))

                        # Violin Plot (priority 2)
                        recommendations.append(ChartRecommendation(
                            chart_type="violin",
                            category="Sayısal + Kategorik (Çoklu Gözlem)",
                            columns={"x": cat_col, "y": num_col},
                            description=f"{cat_col} gruplarına göre {num_col} yoğunluğu (Keman Grafiği)",
                            priority=2,
                            template_name="num_cat_multi"
                        ))

        return recommendations

    def _decide_cat_multi_num(self, profile: DataProfile) -> List[ChartRecommendation]:
        """One Categorical + Multiple Numeric: Parallel Coordinates, Radar"""
        recommendations = []

        if profile.categorical_cols and len(profile.numeric_cols) >= 3:
            cat_col = profile.categorical_cols[0]

            # Parallel Coordinates (priority 1)
            recommendations.append(ChartRecommendation(
                chart_type="parallel_coordinates",
                category="Kategorik + Çoklu Sayısal",
                columns={"cat": cat_col, "numeric_cols": profile.numeric_cols[:5]},
                description=f"{cat_col} gruplarının çok boyutlu analizi (Paralel Koordinatlar)",
                priority=3,  # Lower priority
                template_name="cat_multi_num"
            ))

        return recommendations
