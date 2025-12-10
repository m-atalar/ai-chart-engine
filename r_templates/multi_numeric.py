"""
Multiple Numeric Variables Templates - Correlogram, Heatmap, Parallel Coordinates
"""

from r_templates.base_template import BASE_R_CODE
from typing import List


def get_correlogram_code(numeric_cols: List[str], title: str = "Correlogram") -> str:
    """Generate R code for Correlogram"""
    # Convert Python list to R vector
    cols_r = ', '.join([f'"{col}"' for col in numeric_cols])

    return BASE_R_CODE + f'''
# ============================================
# CORRELOGRAM
# ============================================

suppressPackageStartupMessages(library(GGally))

# Select numeric columns
numeric_cols <- c({cols_r})
numeric_data <- data[, numeric_cols]

# Create correlogram
ggpairs(numeric_data) +
    ggtitle("{title}") +
    theme_minimal()
'''


def get_heatmap_code(numeric_cols: List[str], title: str = "Heatmap") -> str:
    """Generate R code for Heatmap"""
    cols_r = ', '.join([f'"{col}"' for col in numeric_cols])

    return BASE_R_CODE + f'''
# ============================================
# HEATMAP (Correlation Matrix)
# ============================================

suppressPackageStartupMessages(library(reshape2))

# Select numeric columns
numeric_cols <- c({cols_r})
cor_matrix <- cor(data[, numeric_cols], use = "complete.obs")

# Melt correlation matrix
melted_cor <- melt(cor_matrix)

# Create heatmap
ggplot(melted_cor, aes(x = Var1, y = Var2, fill = value)) +
    geom_tile() +
    geom_text(aes(label = round(value, 2)), color = "white", size = 3) +
    scale_fill_gradient2(
        low = "#3B4CC0",
        mid = "white",
        high = "#B40426",
        midpoint = 0,
        limits = c(-1, 1)
    ) +
    ggtitle("{title}") +
    theme_minimal() +
    theme(axis.text.x = element_text(angle = 45, hjust = 1))
'''


TEMPLATES = {
    "correlogram": get_correlogram_code,
    "heatmap": get_heatmap_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
