"""
Numeric + Categorical (Single Observation) Templates - Bar, Lollipop, Treemap
"""

from r_templates.base_template import BASE_R_CODE


def get_barplot_code(x_col: str, y_col: str, title: str = "Bar Plot") -> str:
    """Generate R code for Barplot"""
    return BASE_R_CODE + f'''
# ============================================
# BARPLOT (Sorted)
# ============================================

# Filter and sort data
plot_data <- data %>%
    filter(!is.na({y_col})) %>%
    arrange(desc({y_col})) %>%
    head(20) %>%
    mutate({x_col} = factor({x_col}, levels = {x_col}))

ggplot(plot_data, aes(x = {x_col}, y = {y_col})) +
    geom_bar(stat = "identity", fill = MAIN_COLOR) +
    coord_flip() +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal()
'''


def get_lollipop_code(x_col: str, y_col: str, title: str = "Lollipop Chart") -> str:
    """Generate R code for Lollipop"""
    return BASE_R_CODE + f'''
# ============================================
# LOLLIPOP CHART
# ============================================

# Filter and sort data
plot_data <- data %>%
    filter(!is.na({y_col})) %>%
    arrange(desc({y_col})) %>%
    head(20) %>%
    mutate({x_col} = factor({x_col}, levels = {x_col}))

ggplot(plot_data, aes(x = {x_col}, y = {y_col})) +
    geom_segment(aes(x = {x_col}, xend = {x_col}, y = 0, yend = {y_col}), color = "grey") +
    geom_point(size = 3, color = MAIN_COLOR) +
    coord_flip() +
    ggtitle("{title}") +
    xlab("{x_col}") +
    ylab("{y_col}") +
    theme_minimal()
'''


TEMPLATES = {
    "barplot": get_barplot_code,
    "lollipop": get_lollipop_code,
}


def get_template(chart_type: str, **kwargs) -> str:
    """Get R code for specified chart type"""
    template_func = TEMPLATES.get(chart_type)
    if template_func:
        return template_func(**kwargs)
    raise ValueError(f"Unknown chart type: {chart_type}")
