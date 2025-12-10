"""
Categorical + Multiple Numeric Templates - Parallel Coordinates, Radar
"""

from r_templates.base_template import BASE_R_CODE
from typing import List


def get_parallel_coordinates_code(cat_col: str, numeric_cols: List[str], title: str = "Parallel Coordinates") -> str:
    """Generate R code for Parallel Coordinates"""
    cols_r = ', '.join([f'"{col}"' for col in numeric_cols])

    return BASE_R_CODE + f'''
# ============================================
# PARALLEL COORDINATES
# ============================================

suppressPackageStartupMessages(library(GGally))

# Select columns
numeric_cols <- c({cols_r})
plot_data <- data[, c("{cat_col}", numeric_cols)]

# Create parallel coordinates plot
ggparcoord(plot_data,
    columns = 2:ncol(plot_data),
    groupColumn = "{cat_col}",
    showPoints = TRUE,
    alphaLines = 0.3
) +
    scale_color_viridis(discrete = TRUE) +
    ggtitle("{title}") +
    theme_minimal() +
    theme(legend.position = "bottom")
'''


TEMPLATES = {
    "parallel_coordinates": get_parallel_coordinates_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
