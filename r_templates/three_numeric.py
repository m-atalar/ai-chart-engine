"""
Three Numeric Variables Templates - Bubble Plot
"""

from r_templates.base_template import BASE_R_CODE


def get_bubble_plot_code(x_col: str, y_col: str, size_col: str, title: str = "Bubble Plot") -> str:
    """Generate R code for Bubble Plot"""
    return BASE_R_CODE + f'''
# ============================================
# BUBBLE PLOT
# ============================================

ggplot(data, aes(x = {x_col}, y = {y_col}, size = {size_col})) +
    geom_point(color = MAIN_COLOR, alpha = 0.7) +
    scale_size(range = c(2, 15), name = "{size_col}") +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal() +
    theme(legend.position = "bottom")
'''


TEMPLATES = {
    "bubble_plot": get_bubble_plot_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
