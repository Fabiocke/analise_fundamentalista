"""Análise fundamentalista de empresas listadas na B3 com dados abertos da CVM."""

from .fundamental_analysis.fundamental_analysis import FundamentalAnalysis
from .fundamental_analysis.ratios import RATIOS

__all__ = ["FundamentalAnalysis", "RATIOS"]
__version__ = "0.1.0"
