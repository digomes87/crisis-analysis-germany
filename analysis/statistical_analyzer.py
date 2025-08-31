#!/usr/bin/env python3
"""
Módulo de Análise Estatística e Correlações

Este módulo implementa análises estatísticas avançadas para investigar
relações entre criminalidade, imigração e fatores socioeconômicos na Alemanha.

Autor: Análise de Dados
Data: 2024
"""

import pandas as pd
import numpy as np
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Union, Any
import warnings
from scipy import stats
from scipy.stats import pearsonr, spearmanr, kendalltau, chi2_contingency
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.model_selection import train_test_split, cross_val_score
import statsmodels.api as sm
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.stats.outliers_influence import variance_inflation_factor

logger = logging.getLogger(__name__)


class GermanCrimeStatisticalAnalyzer:
    """
    Analisador estatístico para dados de criminalidade alemães.
    
    Esta classe implementa:
    - Análises de correlação e regressão
    - Testes de hipóteses
    - Análise de séries temporais
    - Clustering e segmentação
    - Modelagem preditiva
    - Análise de componentes principais
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.processed_dir = data_dir / "processed"
        self.analysis_dir = data_dir / "analysis_results"
        self.analysis_dir.mkdir(exist_ok=True)
        
        # Configurações de análise
        self.significance_level = 0.05
        self.correlation_threshold = 0.3
        self.vif_threshold = 10.0
        
        # Resultados das análises
        self.analysis_results = {}
        
    def load_processed_data(self) -> pd.DataFrame:
        """
        Carrega o dataset mestre processado.
        
        Returns:
            DataFrame com dados processados.
        """
        try:
            master_file = self.processed_dir / "master_dataset.csv"
            if master_file.exists():
                df = pd.read_csv(master_file, encoding='utf-8')
                logger.info(f"Dataset carregado: {len(df)} registros, {len(df.columns)} colunas")
                return df
            else:
                logger.error(f"Arquivo não encontrado: {master_file}")
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Erro ao carregar dados: {str(e)}")
            return pd.DataFrame()
    
    def descriptive_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calcula estatísticas descritivas completas.
        
        Args:
            df: DataFrame para análise.
            
        Returns:
            Dicionário com estatísticas descritivas.
        """
        logger.info("Calculando estatísticas descritivas...")
        
        try:
            # Selecionar apenas colunas numéricas
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
            # Estatísticas básicas
            basic_stats = df[numeric_cols].describe()
            
            # Estatísticas adicionais
            additional_stats = {}
            for col in numeric_cols:
                series = df[col].dropna()
                if len(series) > 0:
                    additional_stats[col] = {
                        'skewness': stats.skew(series),
                        'kurtosis': stats.kurtosis(series),
                        'cv': series.std() / series.mean() if series.mean() != 0 else np.nan,
                        'missing_count': df[col].isnull().sum(),
                        'missing_percentage': (df[col].isnull().sum() / len(df)) * 100
                    }
            
            # Estatísticas por estado
            state_stats = df.groupby('Bundesland_Code')[numeric_cols].agg(['mean', 'std', 'min', 'max'])
            
            # Estatísticas por ano
            year_stats = df.groupby('Jahr')[numeric_cols].agg(['mean', 'std', 'count'])
            
            results = {
                'basic_statistics': basic_stats.to_dict(),
                'additional_statistics': additional_stats,
                'state_statistics': state_stats.to_dict(),
                'year_statistics': year_stats.to_dict(),
                'data_quality': {
                    'total_records': len(df),
                    'complete_records': len(df.dropna()),
                    'completeness_rate': len(df.dropna()) / len(df) * 100
                }
            }
            
            self.analysis_results['descriptive_statistics'] = results
            logger.info("Estatísticas descritivas calculadas")
            
            return results
            
        except Exception as e:
            logger.error(f"Erro ao calcular estatísticas descritivas: {str(e)}")
            return {}
    
    def correlation_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Realiza análise de correlação completa.
        
        Args:
            df: DataFrame para análise.
            
        Returns:
            Resultados da análise de correlação.
        """
        logger.info("Realizando análise de correlação...")
        
        try:
            # Selecionar colunas numéricas
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
            # Remover colunas com muitos valores faltantes
            valid_cols = []
            for col in numeric_cols:
                missing_rate = df[col].isnull().sum() / len(df)
                if missing_rate < 0.5:  # Menos de 50% de dados faltantes
                    valid_cols.append(col)
            
            df_corr = df[valid_cols].dropna()
            
            if len(df_corr) == 0:
                logger.warning("Nenhum dado válido para análise de correlação")
                return {}
            
            # Correlação de Pearson
            pearson_corr = df_corr.corr(method='pearson')
            
            # Correlação de Spearman
            spearman_corr = df_corr.corr(method='spearman')
            
            # Correlação de Kendall
            kendall_corr = df_corr.corr(method='kendall')
            
            # Identificar correlações significativas
            significant_correlations = []
            
            for i, col1 in enumerate(valid_cols):
                for j, col2 in enumerate(valid_cols):
                    if i < j:  # Evitar duplicatas
                        # Teste de significância para Pearson
                        try:
                            corr_coef, p_value = pearsonr(df_corr[col1], df_corr[col2])
                            
                            if abs(corr_coef) >= self.correlation_threshold and p_value < self.significance_level:
                                significant_correlations.append({
                                    'variable_1': col1,
                                    'variable_2': col2,
                                    'pearson_correlation': corr_coef,
                                    'p_value': p_value,
                                    'spearman_correlation': spearman_corr.loc[col1, col2],
                                    'kendall_correlation': kendall_corr.loc[col1, col2],
                                    'strength': self._interpret_correlation_strength(abs(corr_coef))
                                })
                        except Exception:
                            continue
            
            # Ordenar por força da correlação
            significant_correlations.sort(key=lambda x: abs(x['pearson_correlation']), reverse=True)
            
            results = {
                'pearson_correlation_matrix': pearson_corr.to_dict(),
                'spearman_correlation_matrix': spearman_corr.to_dict(),
                'kendall_correlation_matrix': kendall_corr.to_dict(),
                'significant_correlations': significant_correlations,
                'correlation_summary': {
                    'total_pairs_tested': len(valid_cols) * (len(valid_cols) - 1) // 2,
                    'significant_pairs': len(significant_correlations),
                    'significance_rate': len(significant_correlations) / (len(valid_cols) * (len(valid_cols) - 1) // 2) * 100
                }
            }
            
            self.analysis_results['correlation_analysis'] = results
            logger.info(f"Análise de correlação concluída: {len(significant_correlations)} correlações significativas")
            
            return results
            
        except Exception as e:
            logger.error(f"Erro na análise de correlação: {str(e)}")
            return {}
    
    def regression_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Realiza análises de regressão múltipla.
        
        Args:
            df: DataFrame para análise.
            
        Returns:
            Resultados das análises de regressão.
        """
        logger.info("Realizando análise de regressão...")
        
        try:
            # Definir variáveis dependentes de interesse
            target_variables = [
                'Straftaten_Gesamt',
                'Gewaltkriminalität', 
                'Taxa_Crime_per_100k',
                'Aufklärungsquote'
            ]
            
            # Variáveis independentes potenciais
            predictor_candidates = [
                'Zuwanderung_Gesamt',
                'Asylanträge',
                'Taxa_Imigração_per_1000',
                'Arbeitslosenquote',
                'BIP_pro_Kopf',
                'Bevölkerungsdichte',
                'Índice_Desenvolvimento'
            ]
            
            regression_results = {}
            
            for target in target_variables:
                if target not in df.columns:
                    continue
                    
                logger.info(f"Analisando regressão para: {target}")
                
                # Preparar dados
                available_predictors = [col for col in predictor_candidates if col in df.columns]
                
                if not available_predictors:
                    continue
                
                # Criar dataset para regressão
                regression_data = df[available_predictors + [target]].dropna()
                
                if len(regression_data) < 10:  # Mínimo de observações
                    continue
                
                X = regression_data[available_predictors]
                y = regression_data[target]
                
                # Verificar multicolinearidade (VIF)
                vif_data = self._calculate_vif(X)
                
                # Remover variáveis com VIF alto
                low_vif_predictors = [var for var, vif in vif_data.items() if vif < self.vif_threshold]
                
                if not low_vif_predictors:
                    continue
                
                X_filtered = X[low_vif_predictors]
                
                # Dividir dados
                X_train, X_test, y_train, y_test = train_test_split(
                    X_filtered, y, test_size=0.2, random_state=42
                )
                
                # Modelos de regressão
                models = {
                    'linear': LinearRegression(),
                    'ridge': Ridge(alpha=1.0),
                    'lasso': Lasso(alpha=1.0),
                    'random_forest': RandomForestRegressor(n_estimators=100, random_state=42)
                }
                
                model_results = {}
                
                for model_name, model in models.items():
                    try:
                        # Treinar modelo
                        model.fit(X_train, y_train)
                        
                        # Predições
                        y_pred_train = model.predict(X_train)
                        y_pred_test = model.predict(X_test)
                        
                        # Métricas
                        train_r2 = r2_score(y_train, y_pred_train)
                        test_r2 = r2_score(y_test, y_pred_test)
                        train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
                        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
                        
                        # Cross-validation
                        cv_scores = cross_val_score(model, X_filtered, y, cv=5, scoring='r2')
                        
                        model_results[model_name] = {
                            'train_r2': train_r2,
                            'test_r2': test_r2,
                            'train_rmse': train_rmse,
                            'test_rmse': test_rmse,
                            'cv_mean_r2': cv_scores.mean(),
                            'cv_std_r2': cv_scores.std(),
                            'overfitting': train_r2 - test_r2
                        }
                        
                        # Importância das features (para modelos que suportam)
                        if hasattr(model, 'feature_importances_'):
                            model_results[model_name]['feature_importance'] = dict(
                                zip(low_vif_predictors, model.feature_importances_)
                            )
                        elif hasattr(model, 'coef_'):
                            model_results[model_name]['coefficients'] = dict(
                                zip(low_vif_predictors, model.coef_)
                            )
                            
                    except Exception as e:
                        logger.warning(f"Erro no modelo {model_name} para {target}: {str(e)}")
                        continue
                
                # Análise de regressão linear com statsmodels para mais detalhes
                try:
                    X_sm = sm.add_constant(X_filtered)
                    ols_model = sm.OLS(y, X_sm).fit()
                    
                    statsmodels_results = {
                        'r_squared': ols_model.rsquared,
                        'adj_r_squared': ols_model.rsquared_adj,
                        'f_statistic': ols_model.fvalue,
                        'f_pvalue': ols_model.f_pvalue,
                        'aic': ols_model.aic,
                        'bic': ols_model.bic,
                        'coefficients': ols_model.params.to_dict(),
                        'p_values': ols_model.pvalues.to_dict(),
                        'confidence_intervals': ols_model.conf_int().to_dict()
                    }
                    
                    model_results['statsmodels_ols'] = statsmodels_results
                    
                except Exception as e:
                    logger.warning(f"Erro na análise OLS para {target}: {str(e)}")
                
                regression_results[target] = {
                    'predictors_used': low_vif_predictors,
                    'vif_analysis': vif_data,
                    'sample_size': len(regression_data),
                    'models': model_results
                }
            
            self.analysis_results['regression_analysis'] = regression_results
            logger.info(f"Análise de regressão concluída para {len(regression_results)} variáveis")
            
            return regression_results
            
        except Exception as e:
            logger.error(f"Erro na análise de regressão: {str(e)}")
            return {}
    
    def time_series_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Realiza análise de séries temporais.
        
        Args:
            df: DataFrame para análise.
            
        Returns:
            Resultados da análise de séries temporais.
        """
        logger.info("Realizando análise de séries temporais...")
        
        try:
            # Variáveis para análise temporal
            time_variables = [
                'Straftaten_Gesamt',
                'Gewaltkriminalität',
                'Zuwanderung_Gesamt',
                'Asylanträge'
            ]
            
            time_series_results = {}
            
            for variable in time_variables:
                if variable not in df.columns:
                    continue
                
                logger.info(f"Analisando série temporal: {variable}")
                
                # Agregar por ano (média nacional)
                ts_data = df.groupby('Jahr')[variable].sum().reset_index()
                ts_data = ts_data.sort_values('Jahr')
                
                if len(ts_data) < 3:
                    continue
                
                # Criar série temporal
                ts = ts_data.set_index('Jahr')[variable]
                
                # Estatísticas básicas da série
                basic_stats = {
                    'mean': ts.mean(),
                    'std': ts.std(),
                    'min': ts.min(),
                    'max': ts.max(),
                    'trend': self._calculate_trend(ts)
                }
                
                # Decomposição sazonal (se houver dados suficientes)
                decomposition_results = {}
                if len(ts) >= 4:
                    try:
                        decomposition = seasonal_decompose(ts, model='additive', period=1)
                        decomposition_results = {
                            'trend_component': decomposition.trend.dropna().to_dict(),
                            'seasonal_component': decomposition.seasonal.dropna().to_dict(),
                            'residual_component': decomposition.resid.dropna().to_dict()
                        }
                    except Exception:
                        pass
                
                # Análise de mudanças ano a ano
                year_changes = {
                    'absolute_changes': ts.diff().dropna().to_dict(),
                    'percentage_changes': ts.pct_change().dropna().to_dict(),
                    'cumulative_change': ((ts.iloc[-1] - ts.iloc[0]) / ts.iloc[0] * 100) if ts.iloc[0] != 0 else 0
                }
                
                # Análise por estado
                state_analysis = {}
                for state in df['Bundesland_Code'].unique():
                    if pd.isna(state):
                        continue
                    
                    state_data = df[df['Bundesland_Code'] == state].groupby('Jahr')[variable].sum()
                    if len(state_data) >= 2:
                        state_analysis[state] = {
                            'trend': self._calculate_trend(state_data),
                            'total_change': ((state_data.iloc[-1] - state_data.iloc[0]) / state_data.iloc[0] * 100) if state_data.iloc[0] != 0 else 0,
                            'volatility': state_data.std()
                        }
                
                time_series_results[variable] = {
                    'basic_statistics': basic_stats,
                    'decomposition': decomposition_results,
                    'year_over_year_changes': year_changes,
                    'state_analysis': state_analysis,
                    'data_points': len(ts)
                }
            
            self.analysis_results['time_series_analysis'] = time_series_results
            logger.info(f"Análise de séries temporais concluída para {len(time_series_results)} variáveis")
            
            return time_series_results
            
        except Exception as e:
            logger.error(f"Erro na análise de séries temporais: {str(e)}")
            return {}
    
    def clustering_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Realiza análise de clustering dos estados alemães.
        
        Args:
            df: DataFrame para análise.
            
        Returns:
            Resultados da análise de clustering.
        """
        logger.info("Realizando análise de clustering...")
        
        try:
            # Variáveis para clustering
            clustering_variables = [
                'Taxa_Crime_per_100k',
                'Taxa_Imigração_per_1000',
                'Arbeitslosenquote',
                'BIP_pro_Kopf',
                'Bevölkerungsdichte'
            ]
            
            # Filtrar variáveis disponíveis
            available_vars = [var for var in clustering_variables if var in df.columns]
            
            if len(available_vars) < 2:
                logger.warning("Variáveis insuficientes para clustering")
                return {}
            
            # Agregar por estado (média dos anos)
            state_data = df.groupby('Bundesland_Code')[available_vars].mean().dropna()
            
            if len(state_data) < 3:
                logger.warning("Estados insuficientes para clustering")
                return {}
            
            # Padronizar dados
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(state_data)
            
            # Análise de componentes principais
            pca = PCA()
            pca_data = pca.fit_transform(scaled_data)
            
            pca_results = {
                'explained_variance_ratio': pca.explained_variance_ratio_.tolist(),
                'cumulative_variance_ratio': np.cumsum(pca.explained_variance_ratio_).tolist(),
                'components': pca.components_.tolist(),
                'feature_names': available_vars
            }
            
            # K-means clustering
            clustering_results = {}
            
            for n_clusters in range(2, min(6, len(state_data))):
                kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                cluster_labels = kmeans.fit_predict(scaled_data)
                
                # Calcular silhouette score
                from sklearn.metrics import silhouette_score
                silhouette_avg = silhouette_score(scaled_data, cluster_labels)
                
                # Caracterizar clusters
                cluster_characteristics = {}
                for cluster_id in range(n_clusters):
                    cluster_mask = cluster_labels == cluster_id
                    cluster_states = state_data.index[cluster_mask].tolist()
                    cluster_means = state_data[cluster_mask].mean()
                    
                    cluster_characteristics[f'cluster_{cluster_id}'] = {
                        'states': cluster_states,
                        'size': len(cluster_states),
                        'characteristics': cluster_means.to_dict()
                    }
                
                clustering_results[f'{n_clusters}_clusters'] = {
                    'silhouette_score': silhouette_avg,
                    'cluster_centers': kmeans.cluster_centers_.tolist(),
                    'cluster_assignments': dict(zip(state_data.index, cluster_labels.tolist())),
                    'cluster_characteristics': cluster_characteristics,
                    'inertia': kmeans.inertia_
                }
            
            # Encontrar número ótimo de clusters
            best_clusters = max(clustering_results.keys(), 
                              key=lambda k: clustering_results[k]['silhouette_score'])
            
            results = {
                'pca_analysis': pca_results,
                'clustering_results': clustering_results,
                'best_clustering': best_clusters,
                'variables_used': available_vars,
                'states_analyzed': state_data.index.tolist()
            }
            
            self.analysis_results['clustering_analysis'] = results
            logger.info(f"Análise de clustering concluída: {len(state_data)} estados analisados")
            
            return results
            
        except Exception as e:
            logger.error(f"Erro na análise de clustering: {str(e)}")
            return {}
    
    def _interpret_correlation_strength(self, correlation: float) -> str:
        """
        Interpreta a força da correlação.
        """
        if correlation >= 0.7:
            return "Forte"
        elif correlation >= 0.5:
            return "Moderada"
        elif correlation >= 0.3:
            return "Fraca"
        else:
            return "Muito fraca"
    
    def _calculate_vif(self, X: pd.DataFrame) -> Dict[str, float]:
        """
        Calcula o Variance Inflation Factor para detectar multicolinearidade.
        """
        vif_data = {}
        try:
            for i, col in enumerate(X.columns):
                vif_data[col] = variance_inflation_factor(X.values, i)
        except Exception:
            # Se houver erro, retornar VIF baixo para todas as variáveis
            vif_data = {col: 1.0 for col in X.columns}
        
        return vif_data
    
    def _calculate_trend(self, series: pd.Series) -> str:
        """
        Calcula a tendência de uma série temporal.
        """
        if len(series) < 2:
            return "Indeterminada"
        
        # Regressão linear simples
        x = np.arange(len(series))
        slope, _, _, p_value, _ = stats.linregress(x, series.values)
        
        if p_value > 0.05:
            return "Estável"
        elif slope > 0:
            return "Crescente"
        else:
            return "Decrescente"
    
    def run_complete_analysis(self) -> Dict[str, Any]:
        """
        Executa análise estatística completa.
        
        Returns:
            Resultados de todas as análises.
        """
        logger.info("Iniciando análise estatística completa...")
        
        try:
            # Carregar dados
            df = self.load_processed_data()
            
            if df.empty:
                logger.error("Nenhum dado disponível para análise")
                return {}
            
            # Executar todas as análises
            logger.info("Executando estatísticas descritivas...")
            descriptive_results = self.descriptive_statistics(df)
            
            logger.info("Executando análise de correlação...")
            correlation_results = self.correlation_analysis(df)
            
            logger.info("Executando análise de regressão...")
            regression_results = self.regression_analysis(df)
            
            logger.info("Executando análise de séries temporais...")
            time_series_results = self.time_series_analysis(df)
            
            logger.info("Executando análise de clustering...")
            clustering_results = self.clustering_analysis(df)
            
            # Consolidar resultados
            complete_results = {
                'analysis_metadata': {
                    'analysis_date': datetime.now().isoformat(),
                    'dataset_info': {
                        'total_records': len(df),
                        'total_columns': len(df.columns),
                        'years_covered': sorted(df['Jahr'].unique().tolist()) if 'Jahr' in df.columns else [],
                        'states_covered': sorted(df['Bundesland_Code'].unique().tolist()) if 'Bundesland_Code' in df.columns else []
                    },
                    'analysis_parameters': {
                        'significance_level': self.significance_level,
                        'correlation_threshold': self.correlation_threshold,
                        'vif_threshold': self.vif_threshold
                    }
                },
                'descriptive_statistics': descriptive_results,
                'correlation_analysis': correlation_results,
                'regression_analysis': regression_results,
                'time_series_analysis': time_series_results,
                'clustering_analysis': clustering_results
            }
            
            # Salvar resultados
            self._save_analysis_results(complete_results)
            
            logger.info("Análise estatística completa concluída")
            return complete_results
            
        except Exception as e:
            logger.error(f"Erro na análise estatística completa: {str(e)}")
            return {}
    
    def _json_serializer(self, obj):
        """
        Serializa objetos para JSON, convertendo NaN e inf para None.
        """
        if isinstance(obj, (np.integer, np.floating)):
            if np.isnan(obj) or np.isinf(obj):
                return None
            return obj.item()
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, tuple):
            return list(obj)
        elif pd.isna(obj):
            return None
        return str(obj)
    
    def _clean_results_for_json(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Limpa os resultados para serialização JSON.
        """
        import copy
        cleaned = copy.deepcopy(results)
        
        def clean_dict(d):
            if isinstance(d, dict):
                cleaned_dict = {}
                for k, v in d.items():
                    # Converter chaves tuple para string
                    if isinstance(k, tuple):
                        k = str(k)
                    cleaned_dict[str(k)] = clean_dict(v)
                return cleaned_dict
            elif isinstance(d, list):
                return [clean_dict(item) for item in d]
            elif isinstance(d, (np.integer, np.floating)):
                if np.isnan(d) or np.isinf(d):
                    return None
                return d.item()
            elif isinstance(d, np.ndarray):
                return d.tolist()
            elif isinstance(d, tuple):
                return list(d)
            elif pd.isna(d):
                return None
            else:
                return d
        
        return clean_dict(cleaned)
    
    def _save_analysis_results(self, results: Dict[str, Any]) -> None:
        """
        Salva os resultados das análises.
        """
        try:
            # Limpar resultados para JSON
            cleaned_results = self._clean_results_for_json(results)
            
            # Salvar resultados completos
            results_file = self.analysis_dir / "statistical_analysis_results.json"
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(cleaned_results, f, indent=2, ensure_ascii=False, default=self._json_serializer)
            
            # Salvar resumo executivo
            summary = self._create_executive_summary(results)
            cleaned_summary = self._clean_results_for_json(summary)
            summary_file = self.analysis_dir / "analysis_summary.json"
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(cleaned_summary, f, indent=2, ensure_ascii=False, default=self._json_serializer)
            
            logger.info("Resultados da análise salvos")
            
        except Exception as e:
            logger.error(f"Erro ao salvar resultados: {str(e)}")
    
    def _create_executive_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Cria resumo executivo dos resultados.
        """
        summary = {
            'analysis_overview': results.get('analysis_metadata', {}),
            'key_findings': {},
            'recommendations': []
        }
        
        try:
            # Correlações mais significativas
            if 'correlation_analysis' in results:
                corr_data = results['correlation_analysis']
                if 'significant_correlations' in corr_data:
                    top_correlations = corr_data['significant_correlations'][:5]
                    summary['key_findings']['top_correlations'] = top_correlations
            
            # Melhores modelos de regressão
            if 'regression_analysis' in results:
                reg_data = results['regression_analysis']
                best_models = {}
                for target, analysis in reg_data.items():
                    if 'models' in analysis:
                        best_model = max(analysis['models'].items(), 
                                       key=lambda x: x[1].get('test_r2', 0))
                        best_models[target] = {
                            'model_type': best_model[0],
                            'r2_score': best_model[1].get('test_r2', 0)
                        }
                summary['key_findings']['best_regression_models'] = best_models
            
            # Tendências temporais
            if 'time_series_analysis' in results:
                ts_data = results['time_series_analysis']
                trends = {}
                for variable, analysis in ts_data.items():
                    if 'basic_statistics' in analysis:
                        trends[variable] = analysis['basic_statistics'].get('trend', 'Indeterminada')
                summary['key_findings']['temporal_trends'] = trends
            
            # Clustering ótimo
            if 'clustering_analysis' in results:
                cluster_data = results['clustering_analysis']
                if 'best_clustering' in cluster_data:
                    summary['key_findings']['optimal_clustering'] = {
                        'number_of_clusters': cluster_data['best_clustering'],
                        'silhouette_score': cluster_data['clustering_results'][cluster_data['best_clustering']]['silhouette_score']
                    }
            
        except Exception as e:
            logger.warning(f"Erro ao criar resumo executivo: {str(e)}")
        
        return summary


if __name__ == "__main__":
    # Exemplo de uso
    from pathlib import Path
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    
    # Criar analisador
    data_dir = Path("../data")
    analyzer = GermanCrimeStatisticalAnalyzer(data_dir)
    
    # Executar análise completa
    results = analyzer.run_complete_analysis()
    
    if results:
        print("Análise estatística concluída com sucesso!")
        print(f"Resultados salvos em: {analyzer.analysis_dir}")
    else:
        print("Falha na análise estatística")