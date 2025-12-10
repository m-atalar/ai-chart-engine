"""
Base R Template - Common setup for all R scripts
"""

BASE_R_CODE = '''
# ============================================
# BASE TEMPLATE - Common Setup
# ============================================

# Load libraries (suppressed messages)
suppressPackageStartupMessages({
    library(tidyverse)
    library(ggplot2)
    library(viridis)
})

# Set theme (using minimal theme instead of hrbrthemes)
theme_set(theme_minimal())

# Color palette
MAIN_COLOR <- "#69b3a2"
SECONDARY_COLOR <- "#404080"
'''
