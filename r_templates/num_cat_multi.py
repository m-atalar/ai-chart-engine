"""
Numeric + Categorical (Multiple Observations) Templates - Boxplot, Violin, Ridgeline
"""

from r_templates.base_template import BASE_R_CODE


def get_boxplot_code(x_col: str, y_col: str, title: str = "Box Plot") -> str:
    """Generate R code for Boxplot"""
    return BASE_R_CODE + f'''
# ============================================
# BOXPLOT
# ============================================

ggplot(data, aes(x = {x_col}, y = {y_col}, fill = {x_col})) +
    geom_boxplot() +
    scale_fill_viridis(discrete = TRUE) +
    geom_jitter(color = "grey", size = 0.7, alpha = 0.3) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal() +
    theme(
        legend.position = "none",
        axis.text.x = element_text(angle = 45, hjust = 1)
    )
'''


def get_violin_code(x_col: str, y_col: str, title: str = "Violin Plot") -> str:
    """Generate R code for Violin Plot"""
    return BASE_R_CODE + f'''
# ============================================
# VIOLIN PLOT
# ============================================

ggplot(data, aes(x = {x_col}, y = {y_col}, fill = {x_col})) +
    geom_violin(width = 1.0) +
    geom_boxplot(width = 0.1, color = "grey", alpha = 0.2) +
    scale_fill_viridis(discrete = TRUE) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal() +
    theme(
        legend.position = "none",
        axis.text.x = element_text(angle = 45, hjust = 1)
    )
'''


TEMPLATES = {
    "boxplot": get_boxplot_code,
    "violin": get_violin_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
