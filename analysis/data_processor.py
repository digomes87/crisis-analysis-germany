#!/usr/bin/env python3
"""
Módulo de Processamento e Limpeza de Dados

Este módulo é responsável pelo processamento, limpeza e preparação
dos dados coletados para análise estatística.

Autor: Análise de Dados
Data: 2024
"""

import pandas as pd
import numpy as np
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Union
import warnings
from scipy import stats
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.impute import SimpleImputer

logger = logging.getLogger(__name__)


class GermanCrimeDataProcessor:
    """
    Processador de dados de criminalidade alemães.
    
    Esta classe implementa métodos para:
    - Limpeza e validação de dados
    - Normalização e padronização
    - Criação de variáveis derivadas
    - Detecção e tratamento de outliers
    - Agregação temporal e geográfica
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.official_dir = data_dir / "official"
        self.processed_dir = data_dir / "processed"
        self.processed_dir.mkdir(exist_ok=True)
        
        # Configurações de processamento
        self.outlier_threshold = 3  # Z-score threshold
        self.missing_threshold = 0.3  # Máximo de 30% de dados faltantes
        
        # Mapeamento de estados alemães
        self.state_mapping = {
            'Baden-Württemberg': 'BW',
            'Bayern': 'BY', 
            'Berlin': 'BE',
            'Brandenburg': 'BB',
            'Bremen': 'HB',
            'Hamburg': 'HH',
            'Hessen': 'HE',
            'Mecklenburg-Vorpommern': 'MV',
            'Niedersachsen': 'NI',
            'Nordrhein-Westfalen': 'NW',
            'Rheinland-Pfalz': 'RP',
            'Saarland': 'SL',
            'Sachsen': 'SN',
            'Sachsen-Anhalt': 'ST',
            'Schleswig-Holstein': 'SH',
            'Thüringen': 'TH'
        }
    
    def load_raw_data(self) -> Dict[str, Dict[str, pd.DataFrame]]:
        """
        Carrega todos os dados brutos disponíveis.
        
        Returns:
            Dicionário estruturado com todos os dados carregados.
        """
        logger.info("Carregando dados brutos...")
        
        raw_data = {
            'crime_statistics': {},
            'immigration_data': {},
            'demographic_data': {}
        }
        
        # Carregar estatísticas de criminalidade
        for file_path in self.official_dir.glob("bka_statistics_*.csv"):
            year = file_path.stem.split('_')[-1]
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
                raw_data['crime_statistics'][year] = df
                logger.info(f"Carregado: estatísticas de crime {year} ({len(df)} registros)")
            except Exception as e:
                logger.error(f"Erro ao carregar {file_path}: {str(e)}")
        
        # Carregar dados de imigração
        for file_path in self.official_dir.glob("immigration_data_*.csv"):
            year = file_path.stem.split('_')[-1]
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
                raw_data['immigration_data'][year] = df
                logger.info(f"Carregado: dados de imigração {year} ({len(df)} registros)")
            except Exception as e:
                logger.error(f"Erro ao carregar {file_path}: {str(e)}")
        
        # Carregar dados demográficos
        for file_path in self.official_dir.glob("demographic_data_*.csv"):
            year = file_path.stem.split('_')[-1]
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
                raw_data['demographic_data'][year] = df
                logger.info(f"Carregado: dados demográficos {year} ({len(df)} registros)")
            except Exception as e:
                logger.error(f"Erro ao carregar {file_path}: {str(e)}")
        
        return raw_data
    
    def clean_crime_data(self, crime_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Limpa e padroniza dados de criminalidade.
        
        Args:
            crime_data: Dicionário com DataFrames de criminalidade por ano.
            
        Returns:
            DataFrame consolidado e limpo.
        """
        logger.info("Limpando dados de criminalidade...")
        
        cleaned_dfs = []
        
        for year, df in crime_data.items():
            try:
                # Criar cópia para não modificar original
                df_clean = df.copy()
                
                # Padronizar nomes de colunas
                df_clean.columns = df_clean.columns.str.strip().str.replace(' ', '_')
                
                # Adicionar código do estado
                df_clean['Bundesland_Code'] = df_clean['Bundesland'].map(self.state_mapping)
                
                # Converter tipos de dados
                numeric_columns = ['Straftaten_Gesamt', 'Gewaltkriminalität', 'Diebstahl', 
                                 'Betrug', 'Rauschgiftkriminalität', 'Aufklärungsquote']
                
                for col in numeric_columns:
                    if col in df_clean.columns:
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                
                # Calcular taxas per capita (assumindo população conhecida)
                if 'Straftaten_Gesamt' in df_clean.columns:
                    # Dados populacionais aproximados por estado (em milhões)
                    population_data = {
                        'BW': 11.1, 'BY': 13.1, 'BE': 3.7, 'BB': 2.5, 'HB': 0.7,
                        'HH': 1.9, 'HE': 6.3, 'MV': 1.6, 'NI': 8.0, 'NW': 17.9,
                        'RP': 4.1, 'SL': 1.0, 'SN': 4.1, 'ST': 2.2, 'SH': 2.9, 'TH': 2.1
                    }
                    
                    df_clean['População_Milhões'] = df_clean['Bundesland_Code'].map(population_data)
                    df_clean['Taxa_Crime_per_100k'] = (df_clean['Straftaten_Gesamt'] / 
                                                      (df_clean['População_Milhões'] * 10)) * 100
                
                # Detectar e tratar outliers
                df_clean = self._handle_outliers(df_clean, numeric_columns)
                
                # Adicionar metadados
                df_clean['Data_Processamento'] = datetime.now().isoformat()
                df_clean['Fonte'] = 'BKA'
                
                cleaned_dfs.append(df_clean)
                
            except Exception as e:
                logger.error(f"Erro ao limpar dados de {year}: {str(e)}")
                continue
        
        if cleaned_dfs:
            # Consolidar todos os anos
            consolidated_df = pd.concat(cleaned_dfs, ignore_index=True)
            
            # Ordenar por ano e estado
            consolidated_df = consolidated_df.sort_values(['Jahr', 'Bundesland'])
            
            logger.info(f"Dados de criminalidade limpos: {len(consolidated_df)} registros")
            return consolidated_df
        else:
            logger.warning("Nenhum dado de criminalidade foi processado com sucesso")
            return pd.DataFrame()
    
    def clean_immigration_data(self, immigration_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Limpa e padroniza dados de imigração.
        
        Args:
            immigration_data: Dicionário com DataFrames de imigração por ano.
            
        Returns:
            DataFrame consolidado e limpo.
        """
        logger.info("Limpando dados de imigração...")
        
        cleaned_dfs = []
        
        for year, df in immigration_data.items():
            try:
                df_clean = df.copy()
                
                # Padronizar colunas
                df_clean.columns = df_clean.columns.str.strip().str.replace(' ', '_')
                
                # Adicionar código do estado
                df_clean['Bundesland_Code'] = df_clean['Bundesland'].map(self.state_mapping)
                
                # Converter tipos numéricos
                numeric_columns = ['Asylanträge', 'Anerkannte_Flüchtlinge', 'Zuwanderung_Gesamt']
                
                for col in numeric_columns:
                    if col in df_clean.columns:
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                
                # Calcular taxas e proporções
                if 'Asylanträge' in df_clean.columns and 'Anerkannte_Flüchtlinge' in df_clean.columns:
                    df_clean['Taxa_Reconhecimento'] = (df_clean['Anerkannte_Flüchtlinge'] / 
                                                       df_clean['Asylanträge'].replace(0, np.nan))
                
                # Tratar outliers
                df_clean = self._handle_outliers(df_clean, numeric_columns)
                
                # Metadados
                df_clean['Data_Processamento'] = datetime.now().isoformat()
                df_clean['Fonte'] = 'BAMF/Destatis'
                
                cleaned_dfs.append(df_clean)
                
            except Exception as e:
                logger.error(f"Erro ao limpar dados de imigração de {year}: {str(e)}")
                continue
        
        if cleaned_dfs:
            consolidated_df = pd.concat(cleaned_dfs, ignore_index=True)
            consolidated_df = consolidated_df.sort_values(['Jahr', 'Bundesland'])
            
            logger.info(f"Dados de imigração limpos: {len(consolidated_df)} registros")
            return consolidated_df
        else:
            logger.warning("Nenhum dado de imigração foi processado com sucesso")
            return pd.DataFrame()
    
    def clean_demographic_data(self, demographic_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Limpa e padroniza dados demográficos.
        
        Args:
            demographic_data: Dicionário com DataFrames demográficos por ano.
            
        Returns:
            DataFrame consolidado e limpo.
        """
        logger.info("Limpando dados demográficos...")
        
        cleaned_dfs = []
        
        for year, df in demographic_data.items():
            try:
                df_clean = df.copy()
                
                # Padronizar colunas
                df_clean.columns = df_clean.columns.str.strip().str.replace(' ', '_')
                
                # Adicionar código do estado
                df_clean['Bundesland_Code'] = df_clean['Bundesland'].map(self.state_mapping)
                
                # Converter tipos numéricos
                numeric_columns = ['Bevölkerung_Gesamt', 'Arbeitslosenquote', 
                                 'BIP_pro_Kopf', 'Bevölkerungsdichte']
                
                for col in numeric_columns:
                    if col in df_clean.columns:
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                
                # Tratar outliers
                df_clean = self._handle_outliers(df_clean, numeric_columns)
                
                # Metadados
                df_clean['Data_Processamento'] = datetime.now().isoformat()
                df_clean['Fonte'] = 'Destatis'
                
                cleaned_dfs.append(df_clean)
                
            except Exception as e:
                logger.error(f"Erro ao limpar dados demográficos de {year}: {str(e)}")
                continue
        
        if cleaned_dfs:
            consolidated_df = pd.concat(cleaned_dfs, ignore_index=True)
            consolidated_df = consolidated_df.sort_values(['Jahr', 'Bundesland'])
            
            logger.info(f"Dados demográficos limpos: {len(consolidated_df)} registros")
            return consolidated_df
        else:
            logger.warning("Nenhum dado demográfico foi processado com sucesso")
            return pd.DataFrame()
    
    def _handle_outliers(self, df: pd.DataFrame, numeric_columns: List[str]) -> pd.DataFrame:
        """
        Detecta e trata outliers usando Z-score.
        
        Args:
            df: DataFrame para processar.
            numeric_columns: Lista de colunas numéricas para verificar outliers.
            
        Returns:
            DataFrame com outliers tratados.
        """
        df_processed = df.copy()
        
        for col in numeric_columns:
            if col in df_processed.columns:
                # Calcular Z-score
                z_scores = np.abs(stats.zscore(df_processed[col].dropna()))
                
                # Identificar outliers
                outliers_mask = z_scores > self.outlier_threshold
                
                if outliers_mask.any():
                    n_outliers = outliers_mask.sum()
                    logger.info(f"Detectados {n_outliers} outliers em {col}")
                    
                    # Substituir outliers pela mediana
                    median_value = df_processed[col].median()
                    df_processed.loc[df_processed[col].dropna().index[outliers_mask], col] = median_value
        
        return df_processed
    
    def create_master_dataset(self, crime_df: pd.DataFrame, 
                            immigration_df: pd.DataFrame, 
                            demographic_df: pd.DataFrame) -> pd.DataFrame:
        """
        Cria dataset mestre combinando todos os tipos de dados.
        
        Args:
            crime_df: DataFrame de criminalidade limpo.
            immigration_df: DataFrame de imigração limpo.
            demographic_df: DataFrame demográfico limpo.
            
        Returns:
            Dataset mestre consolidado.
        """
        logger.info("Criando dataset mestre...")
        
        try:
            # Usar crime_df como base
            master_df = crime_df.copy()
            
            # Merge com dados de imigração
            if not immigration_df.empty:
                immigration_cols = ['Jahr', 'Bundesland_Code', 'Asylanträge', 
                                  'Anerkannte_Flüchtlinge', 'Zuwanderung_Gesamt', 'Taxa_Reconhecimento']
                immigration_subset = immigration_df[immigration_cols].copy()
                
                master_df = master_df.merge(
                    immigration_subset, 
                    on=['Jahr', 'Bundesland_Code'], 
                    how='left',
                    suffixes=('', '_imm')
                )
            
            # Merge com dados demográficos
            if not demographic_df.empty:
                demographic_cols = ['Jahr', 'Bundesland_Code', 'Bevölkerung_Gesamt', 
                                  'Arbeitslosenquote', 'BIP_pro_Kopf', 'Bevölkerungsdichte']
                demographic_subset = demographic_df[demographic_cols].copy()
                
                master_df = master_df.merge(
                    demographic_subset,
                    on=['Jahr', 'Bundesland_Code'],
                    how='left',
                    suffixes=('', '_demo')
                )
            
            # Criar variáveis derivadas
            master_df = self._create_derived_variables(master_df)
            
            # Ordenar e resetar índice
            master_df = master_df.sort_values(['Jahr', 'Bundesland_Code']).reset_index(drop=True)
            
            logger.info(f"Dataset mestre criado: {len(master_df)} registros, {len(master_df.columns)} colunas")
            
            return master_df
            
        except Exception as e:
            logger.error(f"Erro ao criar dataset mestre: {str(e)}")
            return pd.DataFrame()
    
    def _create_derived_variables(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cria variáveis derivadas para análise.
        
        Args:
            df: DataFrame base.
            
        Returns:
            DataFrame com variáveis derivadas.
        """
        df_derived = df.copy()
        
        try:
            # Taxa de imigração per capita
            if 'Zuwanderung_Gesamt' in df_derived.columns and 'Bevölkerung_Gesamt' in df_derived.columns:
                df_derived['Taxa_Imigração_per_1000'] = (df_derived['Zuwanderung_Gesamt'] / 
                                                        (df_derived['Bevölkerung_Gesamt'] / 1000))
            
            # Proporção de crimes violentos
            if 'Gewaltkriminalität' in df_derived.columns and 'Straftaten_Gesamt' in df_derived.columns:
                df_derived['Proporção_Crimes_Violentos'] = (df_derived['Gewaltkriminalität'] / 
                                                           df_derived['Straftaten_Gesamt'])
            
            # Índice de desenvolvimento (combinando PIB e desemprego)
            if 'BIP_pro_Kopf' in df_derived.columns and 'Arbeitslosenquote' in df_derived.columns:
                # Normalizar variáveis
                scaler = MinMaxScaler()
                pib_norm = scaler.fit_transform(df_derived[['BIP_pro_Kopf']].fillna(0))
                desemprego_norm = scaler.fit_transform(df_derived[['Arbeitslosenquote']].fillna(0))
                
                # Índice (PIB alto = bom, desemprego baixo = bom)
                df_derived['Índice_Desenvolvimento'] = pib_norm.flatten() - desemprego_norm.flatten()
            
            # Variação ano a ano
            for col in ['Straftaten_Gesamt', 'Zuwanderung_Gesamt']:
                if col in df_derived.columns:
                    df_derived[f'{col}_Variação_Anual'] = df_derived.groupby('Bundesland_Code')[col].pct_change()
            
            logger.info("Variáveis derivadas criadas com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao criar variáveis derivadas: {str(e)}")
        
        return df_derived
    
    def process_all_data(self) -> pd.DataFrame:
        """
        Executa todo o pipeline de processamento de dados.
        
        Returns:
            Dataset mestre processado e limpo.
        """
        logger.info("Iniciando processamento completo dos dados...")
        
        try:
            # Carregar dados brutos
            raw_data = self.load_raw_data()
            
            # Limpar cada tipo de dado
            crime_df = self.clean_crime_data(raw_data['crime_statistics'])
            immigration_df = self.clean_immigration_data(raw_data['immigration_data'])
            demographic_df = self.clean_demographic_data(raw_data['demographic_data'])
            
            # Criar dataset mestre
            master_df = self.create_master_dataset(crime_df, immigration_df, demographic_df)
            
            if not master_df.empty:
                # Salvar datasets processados
                self._save_processed_data(crime_df, immigration_df, demographic_df, master_df)
                
                logger.info("Processamento de dados concluído com sucesso")
                return master_df
            else:
                logger.error("Falha ao criar dataset mestre")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Erro no processamento de dados: {str(e)}")
            return pd.DataFrame()
    
    def _save_processed_data(self, crime_df: pd.DataFrame, 
                           immigration_df: pd.DataFrame,
                           demographic_df: pd.DataFrame, 
                           master_df: pd.DataFrame) -> None:
        """
        Salva todos os datasets processados.
        """
        try:
            # Salvar datasets individuais
            crime_df.to_csv(self.processed_dir / "crime_data_cleaned.csv", index=False, encoding='utf-8')
            immigration_df.to_csv(self.processed_dir / "immigration_data_cleaned.csv", index=False, encoding='utf-8')
            demographic_df.to_csv(self.processed_dir / "demographic_data_cleaned.csv", index=False, encoding='utf-8')
            
            # Salvar dataset mestre
            master_df.to_csv(self.processed_dir / "master_dataset.csv", index=False, encoding='utf-8')
            
            # Salvar metadados do processamento
            processing_metadata = {
                'processing_date': datetime.now().isoformat(),
                'datasets': {
                    'crime_data': {'records': len(crime_df), 'columns': len(crime_df.columns)},
                    'immigration_data': {'records': len(immigration_df), 'columns': len(immigration_df.columns)},
                    'demographic_data': {'records': len(demographic_df), 'columns': len(demographic_df.columns)},
                    'master_dataset': {'records': len(master_df), 'columns': len(master_df.columns)}
                },
                'processing_parameters': {
                    'outlier_threshold': self.outlier_threshold,
                    'missing_threshold': self.missing_threshold
                }
            }
            
            with open(self.processed_dir / "processing_metadata.json", 'w', encoding='utf-8') as f:
                json.dump(processing_metadata, f, indent=2, ensure_ascii=False)
            
            logger.info("Todos os datasets processados foram salvos")
            
        except Exception as e:
            logger.error(f"Erro ao salvar dados processados: {str(e)}")


if __name__ == "__main__":
    # Exemplo de uso
    from pathlib import Path
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    
    # Criar processador
    data_dir = Path("../data")
    processor = GermanCrimeDataProcessor(data_dir)
    
    # Processar todos os dados
    master_dataset = processor.process_all_data()
    
    if not master_dataset.empty:
        print(f"Dataset mestre criado com {len(master_dataset)} registros")
        print(f"Colunas disponíveis: {list(master_dataset.columns)}")
        print(f"Período coberto: {master_dataset['Jahr'].min()} - {master_dataset['Jahr'].max()}")
    else:
        print("Falha no processamento dos dados")