"""
FSSG - FACET Static Site Generator

Build static HTML from legacy FACET v1.1 site documents.
"""

__version__ = "1.1.1a1"
__author__ = "Emil Rokossovskiy"
__email__ = "ecsiar@gmail.com"

from .core import FSSSGCore
from .config import FSSSGConfig
from .renderer import HTMLRenderer

__all__ = ["FSSSGCore", "FSSSGConfig", "HTMLRenderer"]
