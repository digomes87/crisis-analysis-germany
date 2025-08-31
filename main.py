#!/usr/bin/env python3
"""
Análise de Crimes na Alemanha: Refugiados e Segurança Pública (2015-2024)

Este script principal coordena a análise rigorosa dos dados de criminalidade
na Alemanha desde 2015, verificando correlações entre imigração e criminalidade.

Autor: Análise de Dados
Data: 2024
"""

import os
import sys
from pathlib import Path
import logging
from datetime import datetime

# Importar módulos do projeto
from analysis.data_collector import GermanCrimeDataCollector
from analysis.data_processor import GermanCrimeDataProcessor
from analysis.statistical_analyzer import GermanCrimeStatisticalAnalyzer
from analysis.data_visualizer import GermanCrimeDataVisualizer
from analysis.report_generator import GermanCrimeReportGenerator

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('analysis.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class CrimeAnalysisGermany:
    """
    Classe principal para análise de crimes na Alemanha.
    
    Esta classe coordena todo o processo de análise, desde a coleta
    de dados até a geração de relatórios finais.
    """
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.data_dir = self.project_root / "data"
        self.results_dir = self.project_root / "results"
        self.docs_dir = self.project_root / "docs"
        
        # Criar diretórios se não existirem
        for directory in [self.data_dir, self.results_dir, self.docs_dir]:
            directory.mkdir(exist_ok=True)
        
        # Inicializar módulos
        self.data_collector = GermanCrimeDataCollector(self.data_dir)
        self.data_processor = GermanCrimeDataProcessor(self.data_dir)
        self.statistical_analyzer = GermanCrimeStatisticalAnalyzer(self.data_dir)
        self.data_visualizer = GermanCrimeDataVisualizer(self.data_dir)
        self.report_generator = GermanCrimeReportGenerator(self.data_dir)
    
    def setup_environment(self):
        """
        Configura o ambiente de análise e verifica dependências.
        """
        logger.info("Configurando ambiente de análise...")
        
        # Verificar se as dependências estão instaladas
        required_packages = [
            'pandas', 'numpy', 'matplotlib', 'seaborn', 
            'scipy', 'requests', 'bs4'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Pacotes faltando: {', '.join(missing_packages)}")
            logger.error("Execute: pip install -r requirements.txt")
            return False
        
        logger.info("Todas as dependências estão instaladas.")
        return True
    
    def collect_official_data(self):
        """
        Coleta dados oficiais de fontes alemãs.
        
        Fontes principais:
        - Bundeskriminalamt (BKA)
        - Statistisches Bundesamt (Destatis)
        - BAMF
        """
        logger.info("Iniciando coleta de dados oficiais...")
        
        try:
            # Definir anos para coleta
            years = list(range(2015, 2025))
            
            # Coletar dados de criminalidade do BKA
            logger.info("Coletando dados de criminalidade do BKA...")
            crime_data = self.data_collector.collect_bka_statistics(years)
            
            # Coletar dados de imigração
            logger.info("Coletando dados de imigração...")
            immigration_data = self.data_collector.collect_immigration_data(years)
            
            # Coletar dados demográficos
            logger.info("Coletando dados demográficos...")
            demographic_data = self.data_collector.collect_demographic_data(years)
            
            logger.info("Coleta de dados oficiais concluída com sucesso.")
            logger.info(f"Dados coletados: {len(crime_data)} anos de criminalidade, {len(immigration_data)} anos de imigração, {len(demographic_data)} anos demográficos")
            return True
            
        except Exception as e:
            logger.error(f"Erro na coleta de dados: {str(e)}")
            return False
    
    def process_collected_data(self):
        """
        Processa e limpa os dados coletados.
        """
        logger.info("Iniciando processamento de dados...")
        
        try:
            # Processar todos os dados e criar dataset mestre
            logger.info("Processando e limpando todos os dados...")
            master_dataset = self.data_processor.process_all_data()
            
            if not master_dataset.empty:
                logger.info(f"Dataset mestre criado com {len(master_dataset)} registros")
                logger.info(f"Período coberto: {master_dataset['Jahr'].min()} - {master_dataset['Jahr'].max()}")
                logger.info(f"Colunas disponíveis: {len(master_dataset.columns)}")
                logger.info("Processamento de dados concluído com sucesso.")
                return True
            else:
                logger.error("Dataset mestre está vazio")
                return False
            
        except Exception as e:
            logger.error(f"Erro no processamento de dados: {str(e)}")
            return False
    
    def statistical_analysis(self):
        """
        Realiza análise estatística dos dados coletados.
        """
        logger.info("Iniciando análise estatística...")
        
        try:
            # Executar análise estatística completa
            logger.info("Executando análise estatística completa...")
            analysis_results = self.statistical_analyzer.run_complete_analysis()
            
            if analysis_results:
                logger.info("Análise estatística concluída com sucesso.")
                logger.info(f"Resultados salvos em: {self.statistical_analyzer.analysis_dir}")
                
                # Log de resumo dos resultados
                if 'executive_summary' in analysis_results:
                    summary = analysis_results['executive_summary']
                    logger.info(f"Correlações significativas encontradas: {summary.get('significant_correlations', 0)}")
                    logger.info(f"Modelos de regressão testados: {summary.get('regression_models', 0)}")
                
                return True
            else:
                logger.error("Análise estatística falhou")
                return False
            
        except Exception as e:
            logger.error(f"Erro na análise estatística: {str(e)}")
            return False
    
    def generate_visualizations(self):
        """
        Gera visualizações dos dados e análises.
        """
        logger.info("Gerando visualizações...")
        
        try:
            # Gerar todas as visualizações
            logger.info("Gerando todas as visualizações...")
            visualization_results = self.data_visualizer.generate_all_visualizations()
            
            if visualization_results:
                logger.info("Visualizações geradas com sucesso.")
                
                # Log de resumo das visualizações criadas
                total_files = 0
                for category, files in visualization_results.items():
                    logger.info(f"{category}: {len(files)} arquivos")
                    total_files += len(files)
                
                logger.info(f"Total de {total_files} visualizações criadas")
                logger.info(f"Arquivos salvos em: {self.data_visualizer.viz_dir}")
                return True
            else:
                logger.error("Falha na geração de visualizações")
                return False
            
        except Exception as e:
            logger.error(f"Erro na geração de visualizações: {str(e)}")
            return False
    
    def generate_report(self):
        """
        Gera relatório final com conclusões.
        """
        logger.info("Gerando relatório final...")
        
        try:
            # Gerar todos os relatórios
            logger.info("Gerando todos os relatórios...")
            reports = self.report_generator.generate_all_reports()
            
            if reports:
                logger.info("Relatórios gerados com sucesso.")
                
                # Log de resumo dos relatórios criados
                for report_type, file_path in reports.items():
                    logger.info(f"{report_type}: {file_path}")
                
                logger.info(f"Relatórios salvos em: {self.report_generator.reports_dir}")
                return True
            else:
                logger.error("Falha na geração de relatórios")
                return False
            
        except Exception as e:
            logger.error(f"Erro na geração de relatórios: {str(e)}")
            return False
    
    def run_full_analysis(self):
        """
        Executa a análise completa do projeto.
        """
        logger.info("=" * 60)
        logger.info("INICIANDO ANÁLISE DE CRIMES NA ALEMANHA (2015-2024)")
        logger.info("=" * 60)
        
        try:
            # 1. Configurar ambiente
            logger.info("Etapa 1/6: Configuração do ambiente")
            if not self.setup_environment():
                return False
            
            # 2. Coletar dados oficiais
            logger.info("Etapa 2/6: Coleta de dados oficiais")
            if not self.collect_official_data():
                return False
            
            # 3. Processar dados coletados
            logger.info("Etapa 3/6: Processamento de dados")
            if not self.process_collected_data():
                return False
            
            # 4. Realizar análise estatística
            logger.info("Etapa 4/6: Análise estatística")
            if not self.statistical_analysis():
                return False
            
            # 5. Gerar visualizações
            logger.info("Etapa 5/6: Geração de visualizações")
            if not self.generate_visualizations():
                return False
            
            # 6. Gerar relatório final
            logger.info("Etapa 6/6: Geração de relatórios")
            if not self.generate_report():
                return False
            
            logger.info("=" * 60)
            logger.info("ANÁLISE CONCLUÍDA COM SUCESSO")
            logger.info("=" * 60)
            logger.info("Resultados disponíveis em:")
            logger.info(f"- Dados processados: {self.data_dir}")
            logger.info(f"- Visualizações: {self.results_dir}")
            logger.info(f"- Relatórios: {self.docs_dir}")
            
            return True
            
        except Exception as e:
            logger.error(f"Erro durante a análise: {str(e)}")
            return False


def main():
    """
    Função principal do programa.
    """
    print("\nAnálise de Crimes na Alemanha: Refugiados e Segurança Pública")
    print("Projeto de análise rigorosa baseada em dados oficiais")
    print("Período: 2015-2024\n")
    
    # Inicializar análise
    analysis = CrimeAnalysisGermany()
    
    # Executar análise completa
    success = analysis.run_full_analysis()
    
    if success:
        print("\nAnálise concluída com sucesso!")
        print("Verifique os resultados na pasta 'results/'")
        print("Relatório detalhado disponível na pasta 'docs/'")
    else:
        print("\nErro durante a análise.")
        print("Verifique o arquivo 'analysis.log' para detalhes.")
        sys.exit(1)


if __name__ == "__main__":
    main()
