"""
Two Numeric Variables Templates - Scatterplot, Hexbin, 2D Density
"""

from r_templates.base_template import BASE_R_CODE


def get_scatterplot_code(x_col: str, y_col: str, title: str = "Scatterplot") -> str:
    """Generate R code for Scatterplot"""
    return BASE_R_CODE + f'''
# ============================================
# SCATTERPLOT
# ============================================

ggplot(data, aes(x = {x_col}, y = {y_col})) +
    geom_point(color = MAIN_COLOR, alpha = 0.8, size = 2) +
    geom_smooth(method = 'lm', color = "black", size = 0.5, se = FALSE) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal()
'''


def get_hexbin_code(x_col: str, y_col: str, title: str = "Hexbin Plot") -> str:
    """Generate R code for Hexbin"""
    return BASE_R_CODE + f'''
# ============================================
# HEXBIN PLOT
# ============================================

ggplot(data, aes(x = {x_col}, y = {y_col})) +
    geom_hex(bins = 30) +
    scale_fill_viridis() +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal() +
    theme(legend.position = "right")
'''


TEMPLATES = {
    "scatterplot": get_scatterplot_code,
    "hexbin": get_hexbin_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
