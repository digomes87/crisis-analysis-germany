#!/usr/bin/env python3
"""
Módulo de Visualização de Dados

Este módulo cria visualizações avançadas para análise de criminalidade,
imigração e fatores socioeconômicos na Alemanha.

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

# Bibliotecas de visualização
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.figure_factory as ff
from plotly.offline import plot

# Configurações de estilo
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class GermanCrimeDataVisualizer:
    """
    Visualizador de dados de criminalidade alemães.
    
    Esta classe cria:
    - Gráficos estatísticos (barras, linhas, dispersão)
    - Mapas coropléticos da Alemanha
    - Heatmaps de correlação
    - Dashboards interativos
    - Análises temporais
    - Visualizações de clustering
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.processed_dir = data_dir / "processed"
        self.analysis_dir = data_dir / "analysis_results"
        self.viz_dir = data_dir / "visualizations"
        self.viz_dir.mkdir(exist_ok=True)
        
        # Configurações de visualização
        self.color_palette = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e', 
            'accent': '#2ca02c',
            'warning': '#d62728',
            'info': '#9467bd',
            'success': '#8c564b'
        }
        
        # Mapeamento de coordenadas dos estados alemães (centroides aproximados)
        self.state_coordinates = {
            'BW': {'lat': 48.6616, 'lon': 9.3501, 'name': 'Baden-Württemberg'},
            'BY': {'lat': 48.7904, 'lon': 11.4979, 'name': 'Bayern'},
            'BE': {'lat': 52.5200, 'lon': 13.4050, 'name': 'Berlin'},
            'BB': {'lat': 52.4125, 'lon': 12.5316, 'name': 'Brandenburg'},
            'HB': {'lat': 53.0793, 'lon': 8.8017, 'name': 'Bremen'},
            'HH': {'lat': 53.5511, 'lon': 9.9937, 'name': 'Hamburg'},
            'HE': {'lat': 50.6520, 'lon': 9.1624, 'name': 'Hessen'},
            'MV': {'lat': 53.6127, 'lon': 12.4296, 'name': 'Mecklenburg-Vorpommern'},
            'NI': {'lat': 52.6367, 'lon': 9.8451, 'name': 'Niedersachsen'},
            'NW': {'lat': 51.4332, 'lon': 7.6616, 'name': 'Nordrhein-Westfalen'},
            'RP': {'lat': 49.9129, 'lon': 7.4530, 'name': 'Rheinland-Pfalz'},
            'SL': {'lat': 49.3964, 'lon': 6.8693, 'name': 'Saarland'},
            'SN': {'lat': 51.1045, 'lon': 13.2017, 'name': 'Sachsen'},
            'ST': {'lat': 52.1205, 'lon': 11.6276, 'name': 'Sachsen-Anhalt'},
            'SH': {'lat': 54.2194, 'lon': 9.6961, 'name': 'Schleswig-Holstein'},
            'TH': {'lat': 50.9848, 'lon': 11.0299, 'name': 'Thüringen'}
        }
        
    def load_data(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Carrega dados processados e resultados de análise.
        
        Returns:
            Tupla com DataFrame e resultados de análise.
        """
        try:
            # Carregar dataset mestre
            master_file = self.processed_dir / "master_dataset.csv"
            df = pd.DataFrame()
            if master_file.exists():
                df = pd.read_csv(master_file, encoding='utf-8')
                logger.info(f"Dataset carregado: {len(df)} registros")
            
            # Carregar resultados de análise
            analysis_file = self.analysis_dir / "statistical_analysis_results.json"
            analysis_results = {}
            if analysis_file.exists():
                with open(analysis_file, 'r', encoding='utf-8') as f:
                    analysis_results = json.load(f)
                logger.info("Resultados de análise carregados")
            
            return df, analysis_results
            
        except Exception as e:
            logger.error(f"Erro ao carregar dados: {str(e)}")
            return pd.DataFrame(), {}
    
    def create_temporal_analysis_charts(self, df: pd.DataFrame) -> List[str]:
        """
        Cria gráficos de análise temporal.
        
        Args:
            df: DataFrame com dados.
            
        Returns:
            Lista de caminhos dos arquivos criados.
        """
        logger.info("Criando gráficos de análise temporal...")
        
        created_files = []
        
        try:
            # Variáveis para análise temporal
            temporal_vars = {
                'Straftaten_Gesamt': 'Total de Crimes',
                'Gewaltkriminalität': 'Crimes Violentos',
                'Zuwanderung_Gesamt': 'Imigração Total',
                'Asylanträge': 'Pedidos de Asilo'
            }
            
            # 1. Evolução temporal nacional
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=list(temporal_vars.values()),
                specs=[[{"secondary_y": False}, {"secondary_y": False}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            row_col_positions = [(1,1), (1,2), (2,1), (2,2)]
            
            for i, (var, title) in enumerate(temporal_vars.items()):
                if var not in df.columns:
                    continue
                    
                # Agregar por ano
                yearly_data = df.groupby('Jahr')[var].sum().reset_index()
                
                row, col = row_col_positions[i]
                
                fig.add_trace(
                    go.Scatter(
                        x=yearly_data['Jahr'],
                        y=yearly_data[var],
                        mode='lines+markers',
                        name=title,
                        line=dict(width=3),
                        marker=dict(size=8)
                    ),
                    row=row, col=col
                )
            
            fig.update_layout(
                title_text="Evolução Temporal - Alemanha (2015-2023)",
                height=800,
                showlegend=False
            )
            
            # Salvar gráfico
            temporal_file = self.viz_dir / "temporal_analysis_national.html"
            fig.write_html(
                str(temporal_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
            created_files.append(str(temporal_file))
            
            # 2. Heatmap temporal por estado
            if 'Taxa_Crime_per_100k' in df.columns:
                pivot_data = df.pivot_table(
                    values='Taxa_Crime_per_100k',
                    index='Bundesland_Code',
                    columns='Jahr',
                    aggfunc='mean'
                )
                
                fig_heatmap = go.Figure(data=go.Heatmap(
                    z=pivot_data.values,
                    x=pivot_data.columns,
                    y=[self.state_coordinates.get(state, {}).get('name', state) 
                       for state in pivot_data.index],
                    colorscale='RdYlBu_r',
                    colorbar=dict(title="Taxa de Crime por 100k hab.")
                ))
                
                fig_heatmap.update_layout(
                    title="Taxa de Criminalidade por Estado e Ano",
                    xaxis_title="Ano",
                    yaxis_title="Estado",
                    height=600
                )
                
                heatmap_file = self.viz_dir / "crime_rate_heatmap.html"
                fig_heatmap.write_html(
                    str(heatmap_file),
                    include_plotlyjs='inline',
                    config={'displayModeBar': True, 'responsive': True}
                )
                created_files.append(str(heatmap_file))
            
            # 3. Análise de tendências por estado
            if 'Straftaten_Gesamt' in df.columns:
                fig_trends = go.Figure()
                
                for state in df['Bundesland_Code'].unique():
                    if pd.isna(state):
                        continue
                        
                    state_data = df[df['Bundesland_Code'] == state].groupby('Jahr')['Straftaten_Gesamt'].sum()
                    
                    if len(state_data) >= 2:
                        state_name = self.state_coordinates.get(state, {}).get('name', state)
                        
                        fig_trends.add_trace(go.Scatter(
                            x=state_data.index,
                            y=state_data.values,
                            mode='lines',
                            name=state_name,
                            line=dict(width=2)
                        ))
                
                fig_trends.update_layout(
                    title="Evolução do Total de Crimes por Estado",
                    xaxis_title="Ano",
                    yaxis_title="Total de Crimes",
                    height=600,
                    hovermode='x unified'
                )
                
                trends_file = self.viz_dir / "crime_trends_by_state.html"
                fig_trends.write_html(
                str(trends_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(trends_file))
            
            logger.info(f"Gráficos temporais criados: {len(created_files)} arquivos")
            
        except Exception as e:
            logger.error(f"Erro ao criar gráficos temporais: {str(e)}")
        
        return created_files
    
    def create_correlation_visualizations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """
        Cria visualizações de correlação.
        
        Args:
            analysis_results: Resultados da análise estatística.
            
        Returns:
            Lista de caminhos dos arquivos criados.
        """
        logger.info("Criando visualizações de correlação...")
        
        created_files = []
        
        try:
            if 'correlation_analysis' not in analysis_results:
                logger.warning("Dados de correlação não encontrados")
                return created_files
            
            corr_data = analysis_results['correlation_analysis']
            
            # 1. Heatmap de correlação de Pearson
            if 'pearson_correlation_matrix' in corr_data:
                corr_matrix = pd.DataFrame(corr_data['pearson_correlation_matrix'])
                
                fig_corr = go.Figure(data=go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.index,
                    colorscale='RdBu',
                    zmid=0,
                    colorbar=dict(title="Correlação de Pearson")
                ))
                
                fig_corr.update_layout(
                    title="Matriz de Correlação de Pearson",
                    height=800,
                    width=800
                )
                
                corr_file = self.viz_dir / "correlation_matrix_pearson.html"
                fig_corr.write_html(
                str(corr_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(corr_file))
            
            # 2. Gráfico de correlações significativas
            if 'significant_correlations' in corr_data:
                sig_corr = corr_data['significant_correlations'][:15]  # Top 15
                
                if sig_corr:
                    correlations = [item['pearson_correlation'] for item in sig_corr]
                    labels = [f"{item['variable_1']} vs {item['variable_2']}" for item in sig_corr]
                    colors = ['red' if corr < 0 else 'blue' for corr in correlations]
                    
                    fig_sig = go.Figure(data=go.Bar(
                        x=correlations,
                        y=labels,
                        orientation='h',
                        marker_color=colors
                    ))
                    
                    fig_sig.update_layout(
                        title="Correlações Mais Significativas",
                        xaxis_title="Coeficiente de Correlação",
                        height=600,
                        margin=dict(l=200)
                    )
                    
                    sig_corr_file = self.viz_dir / "significant_correlations.html"
                    fig_sig.write_html(
                str(sig_corr_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                    created_files.append(str(sig_corr_file))
            
            logger.info(f"Visualizações de correlação criadas: {len(created_files)} arquivos")
            
        except Exception as e:
            logger.error(f"Erro ao criar visualizações de correlação: {str(e)}")
        
        return created_files
    
    def create_geographic_visualizations(self, df: pd.DataFrame) -> List[str]:
        """
        Cria visualizações geográficas (mapas).
        
        Args:
            df: DataFrame com dados.
            
        Returns:
            Lista de caminhos dos arquivos criados.
        """
        logger.info("Criando visualizações geográficas...")
        
        created_files = []
        
        try:
            # Preparar dados geográficos
            geo_data = []
            for state_code, coords in self.state_coordinates.items():
                state_stats = df[df['Bundesland_Code'] == state_code].agg({
                    'Straftaten_Gesamt': 'mean',
                    'Taxa_Crime_per_100k': 'mean',
                    'Zuwanderung_Gesamt': 'mean',
                    'Arbeitslosenquote': 'mean',
                    'BIP_pro_Kopf': 'mean'
                }).to_dict()
                
                geo_data.append({
                    'state_code': state_code,
                    'state_name': coords['name'],
                    'lat': coords['lat'],
                    'lon': coords['lon'],
                    **state_stats
                })
            
            geo_df = pd.DataFrame(geo_data)
            
            # 1. Mapa de taxa de criminalidade
            if 'Taxa_Crime_per_100k' in geo_df.columns:
                fig_map1 = go.Figure(data=go.Scattergeo(
                    lon=geo_df['lon'],
                    lat=geo_df['lat'],
                    text=geo_df['state_name'],
                    mode='markers',
                    marker=dict(
                        size=geo_df['Taxa_Crime_per_100k'] / 10,
                        color=geo_df['Taxa_Crime_per_100k'],
                        colorscale='Reds',
                        colorbar=dict(title="Taxa de Crime por 100k hab."),
                        sizemode='diameter',
                        sizemin=10
                    ),
                    hovertemplate='<b>%{text}</b><br>' +
                                'Taxa de Crime: %{marker.color:.1f}<br>' +
                                '<extra></extra>'
                ))
                
                fig_map1.update_layout(
                    title="Taxa de Criminalidade por Estado Alemão",
                    geo=dict(
                        scope='europe',
                        projection_type='natural earth',
                        center=dict(lat=51.5, lon=10.5),
                        lonaxis_range=[5, 16],
                        lataxis_range=[47, 56]
                    ),
                    height=600
                )
                
                map1_file = self.viz_dir / "crime_rate_map.html"
                fig_map1.write_html(
                str(map1_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(map1_file))
            
            # 2. Mapa de imigração
            if 'Zuwanderung_Gesamt' in geo_df.columns:
                fig_map2 = go.Figure(data=go.Scattergeo(
                    lon=geo_df['lon'],
                    lat=geo_df['lat'],
                    text=geo_df['state_name'],
                    mode='markers',
                    marker=dict(
                        size=geo_df['Zuwanderung_Gesamt'] / 1000,
                        color=geo_df['Zuwanderung_Gesamt'],
                        colorscale='Blues',
                        colorbar=dict(title="Imigração Total"),
                        sizemode='diameter',
                        sizemin=10
                    ),
                    hovertemplate='<b>%{text}</b><br>' +
                                'Imigração: %{marker.color:.0f}<br>' +
                                '<extra></extra>'
                ))
                
                fig_map2.update_layout(
                    title="Imigração por Estado Alemão",
                    geo=dict(
                        scope='europe',
                        projection_type='natural earth',
                        center=dict(lat=51.5, lon=10.5),
                        lonaxis_range=[5, 16],
                        lataxis_range=[47, 56]
                    ),
                    height=600
                )
                
                map2_file = self.viz_dir / "immigration_map.html"
                fig_map2.write_html(
                str(map2_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(map2_file))
            
            # 3. Mapa combinado (crime vs imigração)
            if 'Taxa_Crime_per_100k' in geo_df.columns and 'Zuwanderung_Gesamt' in geo_df.columns:
                fig_combined = make_subplots(
                    rows=1, cols=2,
                    specs=[[{"type": "geo"}, {"type": "geo"}]],
                    subplot_titles=["Taxa de Criminalidade", "Imigração"]
                )
                
                # Crime
                fig_combined.add_trace(
                    go.Scattergeo(
                        lon=geo_df['lon'],
                        lat=geo_df['lat'],
                        text=geo_df['state_name'],
                        mode='markers',
                        marker=dict(
                            size=geo_df['Taxa_Crime_per_100k'] / 10,
                            color=geo_df['Taxa_Crime_per_100k'],
                            colorscale='Reds',
                            sizemode='diameter',
                            sizemin=8
                        ),
                        name="Crime"
                    ),
                    row=1, col=1
                )
                
                # Imigração
                fig_combined.add_trace(
                    go.Scattergeo(
                        lon=geo_df['lon'],
                        lat=geo_df['lat'],
                        text=geo_df['state_name'],
                        mode='markers',
                        marker=dict(
                            size=geo_df['Zuwanderung_Gesamt'] / 1000,
                            color=geo_df['Zuwanderung_Gesamt'],
                            colorscale='Blues',
                            sizemode='diameter',
                            sizemin=8
                        ),
                        name="Imigração"
                    ),
                    row=1, col=2
                )
                
                fig_combined.update_geos(
                    scope='europe',
                    projection_type='natural earth',
                    center=dict(lat=51.5, lon=10.5),
                    lonaxis_range=[5, 16],
                    lataxis_range=[47, 56]
                )
                
                fig_combined.update_layout(
                    title="Comparação: Criminalidade vs Imigração",
                    height=500
                )
                
                combined_file = self.viz_dir / "crime_immigration_comparison_map.html"
                fig_combined.write_html(
                str(combined_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(combined_file))
            
            logger.info(f"Visualizações geográficas criadas: {len(created_files)} arquivos")
            
        except Exception as e:
            logger.error(f"Erro ao criar visualizações geográficas: {str(e)}")
        
        return created_files
    
    def create_clustering_visualizations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """
        Cria visualizações de clustering.
        
        Args:
            analysis_results: Resultados da análise estatística.
            
        Returns:
            Lista de caminhos dos arquivos criados.
        """
        logger.info("Criando visualizações de clustering...")
        
        created_files = []
        
        try:
            if 'clustering_analysis' not in analysis_results:
                logger.warning("Dados de clustering não encontrados")
                return created_files
            
            cluster_data = analysis_results['clustering_analysis']
            
            # 1. Análise PCA
            if 'pca_analysis' in cluster_data:
                pca_data = cluster_data['pca_analysis']
                
                # Gráfico de variância explicada
                explained_var = pca_data['explained_variance_ratio']
                cumulative_var = pca_data['cumulative_variance_ratio']
                
                fig_pca = make_subplots(
                    rows=1, cols=2,
                    subplot_titles=["Variância Explicada por Componente", "Variância Cumulativa"]
                )
                
                # Variância por componente
                fig_pca.add_trace(
                    go.Bar(
                        x=[f'PC{i+1}' for i in range(len(explained_var))],
                        y=explained_var,
                        name="Variância Explicada"
                    ),
                    row=1, col=1
                )
                
                # Variância cumulativa
                fig_pca.add_trace(
                    go.Scatter(
                        x=[f'PC{i+1}' for i in range(len(cumulative_var))],
                        y=cumulative_var,
                        mode='lines+markers',
                        name="Variância Cumulativa"
                    ),
                    row=1, col=2
                )
                
                fig_pca.update_layout(
                    title="Análise de Componentes Principais (PCA)",
                    height=500
                )
                
                pca_file = self.viz_dir / "pca_analysis.html"
                fig_pca.write_html(
                str(pca_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(pca_file))
            
            # 2. Visualização dos clusters
            if 'best_clustering' in cluster_data and 'clustering_results' in cluster_data:
                best_k = cluster_data['best_clustering']
                best_result = cluster_data['clustering_results'][best_k]
                
                # Preparar dados para visualização
                cluster_assignments = best_result['cluster_assignments']
                cluster_chars = best_result['cluster_characteristics']
                
                # Criar dados para scatter plot
                states = list(cluster_assignments.keys())
                clusters = list(cluster_assignments.values())
                
                # Usar coordenadas geográficas para posicionamento
                lats = [self.state_coordinates.get(state, {}).get('lat', 0) for state in states]
                lons = [self.state_coordinates.get(state, {}).get('lon', 0) for state in states]
                names = [self.state_coordinates.get(state, {}).get('name', state) for state in states]
                
                fig_clusters = go.Figure()
                
                # Cores para clusters
                colors = px.colors.qualitative.Set1[:len(set(clusters))]
                
                for cluster_id in set(clusters):
                    cluster_states = [i for i, c in enumerate(clusters) if c == cluster_id]
                    
                    fig_clusters.add_trace(go.Scatter(
                        x=[lons[i] for i in cluster_states],
                        y=[lats[i] for i in cluster_states],
                        mode='markers+text',
                        text=[names[i] for i in cluster_states],
                        textposition='top center',
                        marker=dict(
                            size=15,
                            color=colors[cluster_id],
                            symbol='circle'
                        ),
                        name=f'Cluster {cluster_id}'
                    ))
                
                fig_clusters.update_layout(
                    title=f"Clustering de Estados Alemães ({best_k})",
                    xaxis_title="Longitude",
                    yaxis_title="Latitude",
                    height=600
                )
                
                clusters_file = self.viz_dir / "state_clustering.html"
                fig_clusters.write_html(
                str(clusters_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(clusters_file))
                
                # 3. Características dos clusters
                cluster_summary = []
                for cluster_name, cluster_info in cluster_chars.items():
                    characteristics = cluster_info['characteristics']
                    cluster_summary.append({
                        'Cluster': cluster_name,
                        'Estados': ', '.join(cluster_info['states']),
                        'Tamanho': cluster_info['size'],
                        **characteristics
                    })
                
                if cluster_summary:
                    cluster_df = pd.DataFrame(cluster_summary)
                    
                    # Criar tabela interativa
                    fig_table = go.Figure(data=[go.Table(
                        header=dict(
                            values=list(cluster_df.columns),
                            fill_color='paleturquoise',
                            align='left'
                        ),
                        cells=dict(
                            values=[cluster_df[col] for col in cluster_df.columns],
                            fill_color='lavender',
                            align='left',
                            format=[".0f" if cluster_df[col].dtype in ['int64', 'float64'] else "" 
                                   for col in cluster_df.columns]
                        )
                    )])
                    
                    fig_table.update_layout(
                        title="Características dos Clusters",
                        height=400
                    )
                    
                    table_file = self.viz_dir / "cluster_characteristics.html"
                    fig_table.write_html(
                str(table_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                    created_files.append(str(table_file))
            
            logger.info(f"Visualizações de clustering criadas: {len(created_files)} arquivos")
            
        except Exception as e:
            logger.error(f"Erro ao criar visualizações de clustering: {str(e)}")
        
        return created_files
    
    def create_regression_visualizations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """
        Cria visualizações de análise de regressão.
        
        Args:
            analysis_results: Resultados da análise estatística.
            
        Returns:
            Lista de caminhos dos arquivos criados.
        """
        logger.info("Criando visualizações de regressão...")
        
        created_files = []
        
        try:
            if 'regression_analysis' not in analysis_results:
                logger.warning("Dados de regressão não encontrados")
                return created_files
            
            reg_data = analysis_results['regression_analysis']
            
            # 1. Comparação de performance dos modelos
            model_performance = []
            
            for target, analysis in reg_data.items():
                if 'models' in analysis:
                    for model_name, metrics in analysis['models'].items():
                        model_performance.append({
                            'Target': target,
                            'Model': model_name,
                            'R2_Test': metrics.get('test_r2', 0),
                            'R2_Train': metrics.get('train_r2', 0),
                            'RMSE_Test': metrics.get('test_rmse', 0),
                            'CV_Mean_R2': metrics.get('cv_mean_r2', 0)
                        })
            
            if model_performance:
                perf_df = pd.DataFrame(model_performance)
                
                # Gráfico de R² por modelo e target
                fig_perf = px.bar(
                    perf_df,
                    x='Model',
                    y='R2_Test',
                    color='Target',
                    title="Performance dos Modelos de Regressão (R² Test)",
                    labels={'R2_Test': 'R² (Teste)', 'Model': 'Modelo'}
                )
                
                fig_perf.update_layout(height=500)
                
                perf_file = self.viz_dir / "regression_model_performance.html"
                fig_perf.write_html(
                str(perf_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(perf_file))
                
                # Gráfico de overfitting
                perf_df['Overfitting'] = perf_df['R2_Train'] - perf_df['R2_Test']
                
                fig_overfit = px.scatter(
                    perf_df,
                    x='R2_Test',
                    y='Overfitting',
                    color='Model',
                    size='CV_Mean_R2',
                    hover_data=['Target'],
                    title="Análise de Overfitting dos Modelos",
                    labels={
                        'R2_Test': 'R² (Teste)',
                        'Overfitting': 'Overfitting (R² Train - R² Test)'
                    }
                )
                
                fig_overfit.add_hline(y=0, line_dash="dash", line_color="red")
                fig_overfit.update_layout(height=500)
                
                overfit_file = self.viz_dir / "overfitting_analysis.html"
                fig_overfit.write_html(
                str(overfit_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
                created_files.append(str(overfit_file))
            
            logger.info(f"Visualizações de regressão criadas: {len(created_files)} arquivos")
            
        except Exception as e:
            logger.error(f"Erro ao criar visualizações de regressão: {str(e)}")
        
        return created_files
    
    def create_comprehensive_dashboard(self, df: pd.DataFrame, analysis_results: Dict[str, Any]) -> str:
        """
        Cria dashboard abrangente com múltiplas visualizações.
        
        Args:
            df: DataFrame com dados.
            analysis_results: Resultados da análise estatística.
            
        Returns:
            Caminho do arquivo do dashboard.
        """
        logger.info("Criando dashboard abrangente...")
        
        try:
            # Criar subplots para dashboard
            fig = make_subplots(
                rows=3, cols=2,
                subplot_titles=[
                    "Evolução Temporal - Crimes Totais",
                    "Taxa de Criminalidade por Estado",
                    "Correlação: Crime vs Imigração",
                    "Distribuição de Crimes por Tipo",
                    "Análise Socioeconômica",
                    "Resumo Estatístico"
                ],
                specs=[
                    [{"type": "scatter"}, {"type": "bar"}],
                    [{"type": "scatter"}, {"type": "pie"}],
                    [{"type": "scatter"}, {"type": "table"}]
                ]
            )
            
            # 1. Evolução temporal
            if 'Straftaten_Gesamt' in df.columns:
                yearly_crimes = df.groupby('Jahr')['Straftaten_Gesamt'].sum()
                fig.add_trace(
                    go.Scatter(
                        x=yearly_crimes.index,
                        y=yearly_crimes.values,
                        mode='lines+markers',
                        name="Crimes Totais",
                        line=dict(color=self.color_palette['primary'], width=3)
                    ),
                    row=1, col=1
                )
            
            # 2. Taxa por estado
            if 'Taxa_Crime_per_100k' in df.columns:
                state_rates = df.groupby('Bundesland_Code')['Taxa_Crime_per_100k'].mean().sort_values(ascending=False)
                state_names = [self.state_coordinates.get(code, {}).get('name', code) for code in state_rates.index]
                
                fig.add_trace(
                    go.Bar(
                        x=state_names[:10],  # Top 10
                        y=state_rates.values[:10],
                        name="Taxa de Crime",
                        marker_color=self.color_palette['secondary']
                    ),
                    row=1, col=2
                )
            
            # 3. Correlação crime vs imigração
            if 'Straftaten_Gesamt' in df.columns and 'Zuwanderung_Gesamt' in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=df['Zuwanderung_Gesamt'],
                        y=df['Straftaten_Gesamt'],
                        mode='markers',
                        name="Crime vs Imigração",
                        marker=dict(color=self.color_palette['accent'], size=8, opacity=0.6)
                    ),
                    row=2, col=1
                )
            
            # 4. Distribuição por tipo de crime
            crime_types = ['Gewaltkriminalität', 'Diebstahl', 'Betrug', 'Rauschgiftkriminalität']
            available_types = [ct for ct in crime_types if ct in df.columns]
            
            if available_types:
                type_totals = [df[ct].sum() for ct in available_types]
                
                fig.add_trace(
                    go.Pie(
                        labels=available_types,
                        values=type_totals,
                        name="Tipos de Crime"
                    ),
                    row=2, col=2
                )
            
            # 5. Análise socioeconômica
            if 'BIP_pro_Kopf' in df.columns and 'Arbeitslosenquote' in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=df['BIP_pro_Kopf'],
                        y=df['Arbeitslosenquote'],
                        mode='markers',
                        name="PIB vs Desemprego",
                        marker=dict(color=self.color_palette['info'], size=8, opacity=0.6)
                    ),
                    row=3, col=1
                )
            
            # 6. Tabela resumo
            summary_data = {
                'Métrica': ['Total de Registros', 'Estados Analisados', 'Anos Cobertos', 'Crimes Totais'],
                'Valor': [
                    len(df),
                    df['Bundesland_Code'].nunique() if 'Bundesland_Code' in df.columns else 0,
                    df['Jahr'].nunique() if 'Jahr' in df.columns else 0,
                    df['Straftaten_Gesamt'].sum() if 'Straftaten_Gesamt' in df.columns else 0
                ]
            }
            
            fig.add_trace(
                go.Table(
                    header=dict(values=list(summary_data.keys())),
                    cells=dict(values=list(summary_data.values()))
                ),
                row=3, col=2
            )
            
            # Atualizar layout
            fig.update_layout(
                title_text="Dashboard de Análise de Criminalidade - Alemanha",
                height=1200,
                showlegend=False
            )
            
            # Salvar dashboard
            dashboard_file = self.viz_dir / "comprehensive_dashboard.html"
            fig.write_html(
                str(dashboard_file),
                include_plotlyjs='inline',
                config={'displayModeBar': True, 'responsive': True}
            )
            
            logger.info(f"Dashboard criado: {dashboard_file}")
            return str(dashboard_file)
            
        except Exception as e:
            logger.error(f"Erro ao criar dashboard: {str(e)}")
            return ""
    
    def generate_all_visualizations(self) -> Dict[str, List[str]]:
        """
        Gera todas as visualizações disponíveis.
        
        Returns:
            Dicionário com categorias e arquivos criados.
        """
        logger.info("Gerando todas as visualizações...")
        
        try:
            # Carregar dados
            df, analysis_results = self.load_data()
            
            if df.empty:
                logger.error("Nenhum dado disponível para visualização")
                return {}
            
            all_files = {
                'temporal_analysis': [],
                'correlation_analysis': [],
                'geographic_analysis': [],
                'clustering_analysis': [],
                'regression_analysis': [],
                'dashboard': []
            }
            
            # Gerar visualizações por categoria
            logger.info("Criando análises temporais...")
            all_files['temporal_analysis'] = self.create_temporal_analysis_charts(df)
            
            logger.info("Criando análises de correlação...")
            all_files['correlation_analysis'] = self.create_correlation_visualizations(analysis_results)
            
            logger.info("Criando análises geográficas...")
            all_files['geographic_analysis'] = self.create_geographic_visualizations(df)
            
            logger.info("Criando análises de clustering...")
            all_files['clustering_analysis'] = self.create_clustering_visualizations(analysis_results)
            
            logger.info("Criando análises de regressão...")
            all_files['regression_analysis'] = self.create_regression_visualizations(analysis_results)
            
            logger.info("Criando dashboard abrangente...")
            dashboard_file = self.create_comprehensive_dashboard(df, analysis_results)
            if dashboard_file:
                all_files['dashboard'] = [dashboard_file]
            
            # Salvar índice de visualizações
            self._save_visualization_index(all_files)
            
            total_files = sum(len(files) for files in all_files.values())
            logger.info(f"Visualizações geradas: {total_files} arquivos em {len(all_files)} categorias")
            
            return all_files
            
        except Exception as e:
            logger.error(f"Erro ao gerar visualizações: {str(e)}")
            return {}
    
    def _save_visualization_index(self, all_files: Dict[str, List[str]]) -> None:
        """
        Salva índice de todas as visualizações criadas.
        """
        try:
            index_data = {
                'creation_date': datetime.now().isoformat(),
                'total_visualizations': sum(len(files) for files in all_files.values()),
                'categories': {}
            }
            
            for category, files in all_files.items():
                index_data['categories'][category] = {
                    'count': len(files),
                    'files': [Path(f).name for f in files]
                }
            
            index_file = self.viz_dir / "visualization_index.json"
            with open(index_file, 'w', encoding='utf-8') as f:
                json.dump(index_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Índice de visualizações salvo: {index_file}")
            
        except Exception as e:
            logger.error(f"Erro ao salvar índice: {str(e)}")


if __name__ == "__main__":
    # Exemplo de uso
    from pathlib import Path
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    
    # Criar visualizador
    data_dir = Path("../data")
    visualizer = GermanCrimeDataVisualizer(data_dir)
    
    # Gerar todas as visualizações
    results = visualizer.generate_all_visualizations()
    
    if results:
        print("Visualizações criadas com sucesso!")
        for category, files in results.items():
            print(f"{category}: {len(files)} arquivos")
        print(f"Arquivos salvos em: {visualizer.viz_dir}")
    else:
        print("Falha na criação das visualizações")