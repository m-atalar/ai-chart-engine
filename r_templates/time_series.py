"""
Time Series Templates - Line Plot, Area Plot, Connected Scatter
"""

from r_templates.base_template import BASE_R_CODE


def get_line_plot_code(x_col: str, y_col: str, title: str = "Line Plot") -> str:
    """Generate R code for Line Plot"""
    return BASE_R_CODE + f'''
# ============================================
# LINE PLOT
# ============================================

# Sort data by x column
data <- data[order(data${x_col}), ]

ggplot(data, aes(x = {x_col}, y = {y_col})) +
    geom_line(color = MAIN_COLOR, size = 1) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal()
'''


def get_area_plot_code(x_col: str, y_col: str, title: str = "Area Plot") -> str:
    """Generate R code for Area Plot"""
    return BASE_R_CODE + f'''
# ============================================
# AREA PLOT
# ============================================

# Sort data by x column
data <- data[order(data${x_col}), ]

ggplot(data, aes(x = {x_col}, y = {y_col})) +
    geom_area(fill = MAIN_COLOR, alpha = 0.5) +
    geom_line(color = MAIN_COLOR, size = 0.8) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal()
'''


TEMPLATES = {
    "line_plot": get_line_plot_code,
    "area_plot": get_area_plot_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
