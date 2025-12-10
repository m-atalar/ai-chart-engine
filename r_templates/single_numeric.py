"""
Single Numeric Variable Templates - Histogram, Density Plot
"""

from r_templates.base_template import BASE_R_CODE


def get_histogram_code(x_col: str, title: str = "Histogram") -> str:
    """
    Generate R code for Histogram.

    Args:
        x_col: Column name for x-axis
        title: Chart title

    Returns:
        str: Complete R code
    """
    return BASE_R_CODE + f'''
# ============================================
# HISTOGRAM
# ============================================

# Calculate optimal binwidth (Freedman-Diaconis rule)
binwidth_val <- 2 * IQR(data${x_col}, na.rm = TRUE) / (length(data${x_col})^(1/3))
if (is.na(binwidth_val) || binwidth_val == 0) {{
    binwidth_val <- diff(range(data${x_col}, na.rm = TRUE)) / 30
}}

# Create histogram
ggplot(data, aes(x = {x_col})) +
    geom_histogram(
        binwidth = binwidth_val,
        fill = MAIN_COLOR,
        color = "#e9ecef",
        alpha = 0.9
    ) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("Frekans") +
    theme_minimal()
'''


def get_density_code(x_col: str, title: str = "Density Plot") -> str:
    """
    Generate R code for Density Plot.

    Args:
        x_col: Column name for x-axis
        title: Chart title

    Returns:
        str: Complete R code
    """
    return BASE_R_CODE + f'''
# ============================================
# DENSITY PLOT
# ============================================

# Create density plot
ggplot(data, aes(x = {x_col})) +
    geom_density(
        fill = MAIN_COLOR,
        color = "#e9ecef",
        alpha = 0.8
    ) +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("Yoğunluk") +
    theme_minimal()
'''


# Template dispatcher
TEMPLATES = {
    "histogram": get_histogram_code,
    "density": get_density_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
