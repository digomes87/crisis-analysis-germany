#!/usr/bin/env python3
"""
Pacote de análise de crimes na Alemanha.

Este pacote contém módulos para coleta, processamento, análise estatística,
visualização e geração de relatórios sobre dados de criminalidade alemães.
"""

__version__ = "1.0.0"
__author__ = "Análise de Dados"

# Importações principais
from .data_collector import GermanCrimeDataCollector
from .data_processor import GermanCrimeDataProcessor
from .statistical_analyzer import GermanCrimeStatisticalAnalyzer
from .data_visualizer import GermanCrimeDataVisualizer
from .report_generator import GermanCrimeReportGenerator

__all__ = [
    'GermanCrimeDataCollector',
    'GermanCrimeDataProcessor',
    'GermanCrimeStatisticalAnalyzer',
    'GermanCrimeDataVisualizer',
    'GermanCrimeReportGenerator'
]