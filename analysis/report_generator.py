#!/usr/bin/env python3
"""
Sistema de Geração de Relatórios Automatizados

Este módulo gera relatórios abrangentes em PDF e HTML sobre a análise
de criminalidade, imigração e fatores socioeconômicos na Alemanha.

Autor: Análise de Dados
Data: 2024
"""

import pandas as pd
import numpy as np
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union, Any
import warnings
import base64
import io

# Bibliotecas para geração de relatórios
from jinja2 import Template, Environment, FileSystemLoader
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.io as pio

# Para geração de PDF
# WeasyPrint será importado apenas quando necessário
WEASYPRINT_AVAILABLE = False

# Configurações
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
warnings.filterwarnings('ignore')
pio.templates.default = "plotly_white"

logger = logging.getLogger(__name__)


class GermanCrimeReportGenerator:
    """
    Gerador de relatórios automatizados para análise de criminalidade alemã.
    
    Esta classe cria:
    - Relatórios executivos em HTML e PDF
    - Relatórios técnicos detalhados
    - Relatórios de tendências temporais
    - Relatórios comparativos por estado
    - Dashboards interativos
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.processed_dir = data_dir / "processed"
        self.analysis_dir = data_dir / "analysis_results"
        self.viz_dir = data_dir / "visualizations"
        self.reports_dir = data_dir / "reports"
        self.templates_dir = self.reports_dir / "templates"
        
        # Criar diretórios
        self.reports_dir.mkdir(exist_ok=True)
        self.templates_dir.mkdir(exist_ok=True)
        
        # Configurar Jinja2
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=False
        )
        
        # Configurações de estilo
        self.color_palette = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e', 
            'accent': '#2ca02c',
            'warning': '#d62728',
            'info': '#9467bd',
            'success': '#8c564b'
        }
        
        # Mapeamento de estados alemães
        self.state_names = {
            'BW': 'Baden-Württemberg',
            'BY': 'Bayern',
            'BE': 'Berlin',
            'BB': 'Brandenburg',
            'HB': 'Bremen',
            'HH': 'Hamburg',
            'HE': 'Hessen',
            'MV': 'Mecklenburg-Vorpommern',
            'NI': 'Niedersachsen',
            'NW': 'Nordrhein-Westfalen',
            'RP': 'Rheinland-Pfalz',
            'SL': 'Saarland',
            'SN': 'Sachsen',
            'ST': 'Sachsen-Anhalt',
            'SH': 'Schleswig-Holstein',
            'TH': 'Thüringen'
        }
        
        # Criar templates padrão
        self._create_default_templates()
    
    def _create_default_templates(self) -> None:
        """
        Cria templates HTML padrão para os relatórios.
        """
        try:
            # Template base
            base_template = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            border-bottom: 3px solid #1f77b4;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #1f77b4;
            margin: 0;
            font-size: 2.5em;
        }
        .header .subtitle {
            color: #666;
            font-size: 1.2em;
            margin-top: 10px;
        }
        .section {
            margin: 30px 0;
        }
        .section h2 {
            color: #333;
            border-left: 4px solid #1f77b4;
            padding-left: 15px;
            margin-bottom: 20px;
        }
        .section h3 {
            color: #555;
            margin-top: 25px;
        }
        .highlight-box {
            background-color: #e8f4fd;
            border: 1px solid #1f77b4;
            border-radius: 5px;
            padding: 15px;
            margin: 15px 0;
        }
        .warning-box {
            background-color: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 5px;
            padding: 15px;
            margin: 15px 0;
        }
        .success-box {
            background-color: #d4edda;
            border: 1px solid #28a745;
            border-radius: 5px;
            padding: 15px;
            margin: 15px 0;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .stat-card {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }
        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #1f77b4;
        }
        .stat-label {
            color: #666;
            margin-top: 5px;
        }
        .chart-container {
            margin: 20px 0;
            text-align: center;
        }
        .table-container {
            overflow-x: auto;
            margin: 20px 0;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        th {
            background-color: #1f77b4;
            color: white;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
            font-size: 0.9em;
        }
        .methodology {
            background-color: #f8f9fa;
            border-radius: 5px;
            padding: 20px;
            margin: 20px 0;
        }
        @media print {
            body { background-color: white; }
            .container { box-shadow: none; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <div class="subtitle">{{ subtitle }}</div>
            <div class="subtitle">Gerado em: {{ generation_date }}</div>
        </div>
        
        {{ content }}
        
        <div class="footer">
            <p>Relatório gerado automaticamente pelo Sistema de Análise de Criminalidade Alemã</p>
            <p>Dados baseados em fontes oficiais: BKA, Destatis, BAMF</p>
        </div>
    </div>
</body>
</html>
            """
            
            base_file = self.templates_dir / "base.html"
            with open(base_file, 'w', encoding='utf-8') as f:
                f.write(base_template)
            
            # Template para relatório executivo
            executive_template = """
{% extends "base.html" %}

{% block content %}
<div class="section">
    <h2>Resumo Executivo</h2>
    <div class="highlight-box">
        <p><strong>Período Analisado:</strong> {{ period }}</p>
        <p><strong>Estados Cobertos:</strong> {{ states_count }} estados alemães</p>
        <p><strong>Total de Registros:</strong> {{ total_records:,}} registros</p>
    </div>
    
    <div class="stats-grid">
        {% for stat in key_statistics %}
        <div class="stat-card">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.label }}</div>
        </div>
        {% endfor %}
    </div>
</div>

<div class="section">
    <h2>Principais Descobertas</h2>
    {% for finding in key_findings %}
    <div class="{% if finding.type == 'warning' %}warning-box{% elif finding.type == 'success' %}success-box{% else %}highlight-box{% endif %}">
        <h3>{{ finding.title }}</h3>
        <p>{{ finding.description }}</p>
        {% if finding.impact %}
        <p><strong>Impacto:</strong> {{ finding.impact }}</p>
        {% endif %}
    </div>
    {% endfor %}
</div>

<div class="section">
    <h2>Tendências Identificadas</h2>
    {% for trend in trends %}
    <h3>{{ trend.title }}</h3>
    <p>{{ trend.description }}</p>
    {% if trend.chart %}
    <div class="chart-container">
        {{ trend.chart|safe }}
    </div>
    {% endif %}
    {% endfor %}
</div>

<div class="section">
    <h2>Recomendações</h2>
    <ol>
    {% for recommendation in recommendations %}
        <li><strong>{{ recommendation.title }}:</strong> {{ recommendation.description }}</li>
    {% endfor %}
    </ol>
</div>
{% endblock %}
            """
            
            exec_file = self.templates_dir / "executive_report.html"
            with open(exec_file, 'w', encoding='utf-8') as f:
                f.write(executive_template)
            
            logger.info("Templates padrão criados")
            
        except Exception as e:
            logger.error(f"Erro ao criar templates: {str(e)}")
    
    def load_data(self) -> Tuple[pd.DataFrame, Dict[str, Any], Dict[str, List[str]]]:
        """
        Carrega todos os dados necessários para o relatório.
        
        Returns:
            Tupla com DataFrame, resultados de análise e visualizações.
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
            
            # Carregar índice de visualizações
            viz_index_file = self.viz_dir / "visualization_index.json"
            visualizations = {}
            if viz_index_file.exists():
                with open(viz_index_file, 'r', encoding='utf-8') as f:
                    viz_data = json.load(f)
                    visualizations = viz_data.get('categories', {})
                logger.info("Índice de visualizações carregado")
            
            return df, analysis_results, visualizations
            
        except Exception as e:
            logger.error(f"Erro ao carregar dados: {str(e)}")
            return pd.DataFrame(), {}, {}
    
    def _generate_key_statistics(self, df: pd.DataFrame) -> List[Dict[str, str]]:
        """
        Gera estatísticas-chave para o relatório.
        """
        try:
            stats = []
            
            if not df.empty:
                # Total de crimes
                if 'Straftaten_Gesamt' in df.columns:
                    total_crimes = df['Straftaten_Gesamt'].sum()
                    stats.append({
                        'value': f"{total_crimes:,.0f}",
                        'label': 'Total de Crimes'
                    })
                
                # Taxa média de criminalidade
                if 'Taxa_Crime_per_100k' in df.columns:
                    avg_rate = df['Taxa_Crime_per_100k'].mean()
                    stats.append({
                        'value': f"{avg_rate:.1f}",
                        'label': 'Taxa Média (por 100k hab.)'
                    })
                
                # Total de imigrantes
                if 'Zuwanderung_Gesamt' in df.columns:
                    total_immigration = df['Zuwanderung_Gesamt'].sum()
                    stats.append({
                        'value': f"{total_immigration:,.0f}",
                        'label': 'Total de Imigrantes'
                    })
                
                # Estados analisados
                if 'Bundesland_Code' in df.columns:
                    states_count = df['Bundesland_Code'].nunique()
                    stats.append({
                        'value': str(states_count),
                        'label': 'Estados Analisados'
                    })
                
                # Período de análise
                if 'Jahr' in df.columns:
                    years = df['Jahr'].nunique()
                    min_year = df['Jahr'].min()
                    max_year = df['Jahr'].max()
                    stats.append({
                        'value': f"{min_year}-{max_year}",
                        'label': 'Período Analisado'
                    })
            
            return stats
            
        except Exception as e:
            logger.error(f"Erro ao gerar estatísticas: {str(e)}")
            return []
    
    def _generate_key_findings(self, df: pd.DataFrame, analysis_results: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Gera principais descobertas baseadas na análise.
        """
        try:
            findings = []
            
            # Análise de tendências temporais
            if 'Straftaten_Gesamt' in df.columns and 'Jahr' in df.columns:
                yearly_crimes = df.groupby('Jahr')['Straftaten_Gesamt'].sum()
                if len(yearly_crimes) >= 2:
                    trend = yearly_crimes.iloc[-1] - yearly_crimes.iloc[0]
                    trend_pct = (trend / yearly_crimes.iloc[0]) * 100
                    
                    if abs(trend_pct) > 5:
                        findings.append({
                            'title': 'Tendência de Criminalidade',
                            'description': f"A criminalidade {'aumentou' if trend > 0 else 'diminuiu'} {abs(trend_pct):.1f}% no período analisado.",
                            'type': 'warning' if trend > 0 else 'success',
                            'impact': 'Alto' if abs(trend_pct) > 20 else 'Médio'
                        })
            
            # Análise de correlações
            if 'correlation_analysis' in analysis_results:
                corr_data = analysis_results['correlation_analysis']
                if 'significant_correlations' in corr_data:
                    sig_corr = corr_data['significant_correlations'][:3]  # Top 3
                    
                    for corr in sig_corr:
                        if abs(corr['pearson_correlation']) > 0.5:
                            findings.append({
                                'title': f"Correlação: {corr['variable_1']} vs {corr['variable_2']}",
                                'description': f"Correlação {'forte' if abs(corr['pearson_correlation']) > 0.7 else 'moderada'} ({corr['pearson_correlation']:.3f}) identificada.",
                                'type': 'highlight',
                                'impact': 'Médio'
                            })
            
            # Análise de clustering
            if 'clustering_analysis' in analysis_results:
                cluster_data = analysis_results['clustering_analysis']
                if 'best_clustering' in cluster_data:
                    best_k = cluster_data['best_clustering']
                    findings.append({
                        'title': 'Padrões Regionais',
                        'description': f"Identificados {best_k} grupos distintos de estados com características similares de criminalidade e fatores socioeconômicos.",
                        'type': 'highlight',
                        'impact': 'Alto'
                    })
            
            # Análise de estados com maior criminalidade
            if 'Taxa_Crime_per_100k' in df.columns and 'Bundesland_Code' in df.columns:
                state_rates = df.groupby('Bundesland_Code')['Taxa_Crime_per_100k'].mean().sort_values(ascending=False)
                if len(state_rates) > 0:
                    highest_state = state_rates.index[0]
                    highest_rate = state_rates.iloc[0]
                    state_name = self.state_names.get(highest_state, highest_state)
                    
                    findings.append({
                        'title': 'Estado com Maior Taxa de Criminalidade',
                        'description': f"{state_name} apresenta a maior taxa média de criminalidade ({highest_rate:.1f} por 100k habitantes).",
                        'type': 'warning',
                        'impact': 'Alto'
                    })
            
            return findings
            
        except Exception as e:
            logger.error(f"Erro ao gerar descobertas: {str(e)}")
            return []
    
    def _generate_trends_analysis(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Gera análise de tendências.
        """
        try:
            trends = []
            
            # Tendência temporal de crimes
            if 'Straftaten_Gesamt' in df.columns and 'Jahr' in df.columns:
                yearly_data = df.groupby('Jahr')['Straftaten_Gesamt'].sum()
                
                # Criar gráfico simples
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=yearly_data.index,
                    y=yearly_data.values,
                    mode='lines+markers',
                    name='Crimes Totais',
                    line=dict(color=self.color_palette['primary'], width=3)
                ))
                
                fig.update_layout(
                    title="Evolução Temporal dos Crimes",
                    xaxis_title="Ano",
                    yaxis_title="Total de Crimes",
                    height=400,
                    template="plotly_white"
                )
                
                chart_html = fig.to_html(include_plotlyjs='inline', div_id="crimes_trend", config={'displayModeBar': True, 'responsive': True})
                
                trends.append({
                    'title': 'Evolução Temporal da Criminalidade',
                    'description': 'Análise da evolução do total de crimes ao longo dos anos analisados.',
                    'chart': chart_html
                })
            
            # Tendência por tipo de crime
            crime_types = ['Gewaltkriminalität', 'Diebstahl', 'Betrug']
            available_types = [ct for ct in crime_types if ct in df.columns]
            
            if available_types and 'Jahr' in df.columns:
                fig = go.Figure()
                
                for crime_type in available_types:
                    yearly_data = df.groupby('Jahr')[crime_type].sum()
                    fig.add_trace(go.Scatter(
                        x=yearly_data.index,
                        y=yearly_data.values,
                        mode='lines+markers',
                        name=crime_type
                    ))
                
                fig.update_layout(
                    title="Evolução por Tipo de Crime",
                    xaxis_title="Ano",
                    yaxis_title="Número de Crimes",
                    height=400,
                    template="plotly_white"
                )
                
                chart_html = fig.to_html(include_plotlyjs='inline', div_id="crime_types_trend", config={'displayModeBar': True, 'responsive': True})
                
                trends.append({
                    'title': 'Tendências por Tipo de Crime',
                    'description': 'Comparação da evolução de diferentes tipos de crimes.',
                    'chart': chart_html
                })
            
            return trends
            
        except Exception as e:
            logger.error(f"Erro ao gerar análise de tendências: {str(e)}")
            return []
    
    def _generate_recommendations(self, df: pd.DataFrame, analysis_results: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Gera recomendações baseadas na análise.
        """
        try:
            recommendations = []
            
            # Recomendação baseada em tendências
            if 'Straftaten_Gesamt' in df.columns and 'Jahr' in df.columns:
                yearly_crimes = df.groupby('Jahr')['Straftaten_Gesamt'].sum()
                if len(yearly_crimes) >= 2:
                    trend = yearly_crimes.iloc[-1] - yearly_crimes.iloc[0]
                    if trend > 0:
                        recommendations.append({
                            'title': 'Intensificar Políticas de Segurança',
                            'description': 'Dado o aumento na criminalidade, recomenda-se revisar e intensificar as políticas de segurança pública.'
                        })
            
            # Recomendação baseada em correlações
            if 'correlation_analysis' in analysis_results:
                corr_data = analysis_results['correlation_analysis']
                if 'significant_correlations' in corr_data:
                    recommendations.append({
                        'title': 'Abordagem Multifatorial',
                        'description': 'As correlações identificadas sugerem que a criminalidade é influenciada por múltiplos fatores socioeconômicos, requerendo abordagem integrada.'
                    })
            
            # Recomendação baseada em clustering
            if 'clustering_analysis' in analysis_results:
                recommendations.append({
                    'title': 'Políticas Regionalizadas',
                    'description': 'Os padrões regionais identificados sugerem a necessidade de políticas diferenciadas por grupos de estados com características similares.'
                })
            
            # Recomendações gerais
            recommendations.extend([
                {
                    'title': 'Monitoramento Contínuo',
                    'description': 'Implementar sistema de monitoramento contínuo dos indicadores de criminalidade e fatores associados.'
                },
                {
                    'title': 'Integração de Dados',
                    'description': 'Melhorar a integração entre diferentes fontes de dados para análises mais abrangentes.'
                },
                {
                    'title': 'Análise Preditiva',
                    'description': 'Desenvolver modelos preditivos para antecipação de tendências e alocação preventiva de recursos.'
                }
            ])
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Erro ao gerar recomendações: {str(e)}")
            return []
    
    def generate_executive_report(self) -> str:
        """
        Gera relatório executivo em HTML.
        
        Returns:
            Caminho do arquivo gerado.
        """
        logger.info("Gerando relatório executivo...")
        
        try:
            # Carregar dados
            df, analysis_results, visualizations = self.load_data()
            
            if df.empty:
                logger.error("Nenhum dado disponível para o relatório")
                return ""
            
            # Gerar componentes do relatório
            key_statistics = self._generate_key_statistics(df)
            key_findings = self._generate_key_findings(df, analysis_results)
            trends = self._generate_trends_analysis(df)
            recommendations = self._generate_recommendations(df, analysis_results)
            
            # Preparar dados para o template
            template_data = {
                'title': 'Relatório Executivo - Análise de Criminalidade Alemã',
                'subtitle': 'Análise Abrangente de Criminalidade, Imigração e Fatores Socioeconômicos',
                'generation_date': datetime.now().strftime('%d/%m/%Y %H:%M'),
                'period': f"{df['Jahr'].min()}-{df['Jahr'].max()}" if 'Jahr' in df.columns else 'N/A',
                'states_count': df['Bundesland_Code'].nunique() if 'Bundesland_Code' in df.columns else 0,
                'total_records': len(df),
                'key_statistics': key_statistics,
                'key_findings': key_findings,
                'trends': trends,
                'recommendations': recommendations
            }
            
            # Renderizar template
            template = self.jinja_env.get_template('base.html')
            
            # Criar conteúdo do relatório
            content = f"""
<div class="section">
    <h2>Resumo Executivo</h2>
    <div class="highlight-box">
        <p><strong>Período Analisado:</strong> {template_data['period']}</p>
        <p><strong>Estados Cobertos:</strong> {template_data['states_count']} estados alemães</p>
        <p><strong>Total de Registros:</strong> {template_data['total_records']:,} registros</p>
    </div>
    
    <div class="stats-grid">
        {''.join([f'<div class="stat-card"><div class="stat-value">{stat["value"]}</div><div class="stat-label">{stat["label"]}</div></div>' for stat in key_statistics])}
    </div>
</div>

<div class="section">
    <h2>Principais Descobertas</h2>
    {''.join([f'<div class="{"warning-box" if finding.get("type") == "warning" else "success-box" if finding.get("type") == "success" else "highlight-box"}"><h3>{finding["title"]}</h3><p>{finding["description"]}</p>{f"<p><strong>Impacto:</strong> {finding["impact"]}</p>" if finding.get("impact") else ""}</div>' for finding in key_findings])}
</div>

<div class="section">
    <h2>Tendências Identificadas</h2>
    {''.join([f'<h3>{trend["title"]}</h3><p>{trend["description"]}</p><div class="chart-container">{trend.get("chart", "")}</div>' for trend in trends])}
</div>

<div class="section">
    <h2>Recomendações</h2>
    <ol>
    {''.join([f'<li><strong>{rec["title"]}:</strong> {rec["description"]}</li>' for rec in recommendations])}
    </ol>
</div>
            """
            
            # Renderizar HTML final
            html_content = template.render(
                title=template_data['title'],
                subtitle=template_data['subtitle'],
                generation_date=template_data['generation_date'],
                content=content
            )
            
            # Salvar relatório
            report_file = self.reports_dir / f"executive_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"Relatório executivo gerado: {report_file}")
            return str(report_file)
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório executivo: {str(e)}")
            return ""
    
    def generate_technical_report(self) -> str:
        """
        Gera relatório técnico detalhado em HTML.
        
        Returns:
            Caminho do arquivo gerado.
        """
        logger.info("Gerando relatório técnico...")
        
        try:
            # Carregar dados
            df, analysis_results, visualizations = self.load_data()
            
            if df.empty:
                logger.error("Nenhum dado disponível para o relatório")
                return ""
            
            # Preparar conteúdo técnico
            content = f"""
<div class="section">
    <h2>Metodologia</h2>
    <div class="methodology">
        <h3>Fontes de Dados</h3>
        <ul>
            <li><strong>BKA (Bundeskriminalamt):</strong> Estatísticas oficiais de criminalidade</li>
            <li><strong>Destatis:</strong> Dados demográficos e socioeconômicos</li>
            <li><strong>BAMF:</strong> Dados de imigração e asilo</li>
        </ul>
        
        <h3>Métodos Analíticos</h3>
        <ul>
            <li>Análise estatística descritiva</li>
            <li>Análise de correlação (Pearson e Spearman)</li>
            <li>Análise de regressão múltipla</li>
            <li>Análise de séries temporais</li>
            <li>Clustering hierárquico e K-means</li>
            <li>Análise de componentes principais (PCA)</li>
        </ul>
    </div>
</div>

<div class="section">
    <h2>Estatísticas Descritivas</h2>
    <div class="table-container">
        {self._generate_descriptive_stats_table(df)}
    </div>
</div>

<div class="section">
    <h2>Análise de Correlação</h2>
    {self._generate_correlation_section(analysis_results)}
</div>

<div class="section">
    <h2>Análise de Regressão</h2>
    {self._generate_regression_section(analysis_results)}
</div>

<div class="section">
    <h2>Análise de Clustering</h2>
    {self._generate_clustering_section(analysis_results)}
</div>

<div class="section">
    <h2>Limitações e Considerações</h2>
    <div class="warning-box">
        <h3>Limitações do Estudo</h3>
        <ul>
            <li>Dados baseados em registros oficiais, podendo haver subnotificação</li>
            <li>Correlações não implicam causalidade</li>
            <li>Fatores externos não controlados podem influenciar os resultados</li>
            <li>Período de análise limitado pode não capturar tendências de longo prazo</li>
        </ul>
    </div>
</div>
            """
            
            # Renderizar template
            template = self.jinja_env.get_template('base.html')
            html_content = template.render(
                title="Relatório Técnico - Análise de Criminalidade Alemã",
                subtitle="Análise Estatística Detalhada e Metodologia",
                generation_date=datetime.now().strftime('%d/%m/%Y %H:%M'),
                content=content
            )
            
            # Salvar relatório
            report_file = self.reports_dir / f"technical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"Relatório técnico gerado: {report_file}")
            return str(report_file)
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório técnico: {str(e)}")
            return ""
    
    def _generate_descriptive_stats_table(self, df: pd.DataFrame) -> str:
        """
        Gera tabela de estatísticas descritivas.
        """
        try:
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) == 0:
                return "<p>Nenhuma variável numérica disponível.</p>"
            
            stats = df[numeric_cols].describe()
            
            html = "<table><thead><tr><th>Variável</th><th>Média</th><th>Desvio Padrão</th><th>Mínimo</th><th>Máximo</th><th>Q1</th><th>Mediana</th><th>Q3</th></tr></thead><tbody>"
            
            for col in stats.columns:
                html += f"""
                <tr>
                    <td>{col}</td>
                    <td>{stats.loc['mean', col]:.2f}</td>
                    <td>{stats.loc['std', col]:.2f}</td>
                    <td>{stats.loc['min', col]:.2f}</td>
                    <td>{stats.loc['max', col]:.2f}</td>
                    <td>{stats.loc['25%', col]:.2f}</td>
                    <td>{stats.loc['50%', col]:.2f}</td>
                    <td>{stats.loc['75%', col]:.2f}</td>
                </tr>
                """
            
            html += "</tbody></table>"
            return html
            
        except Exception as e:
            logger.error(f"Erro ao gerar tabela de estatísticas: {str(e)}")
            return "<p>Erro ao gerar estatísticas descritivas.</p>"
    
    def _generate_correlation_section(self, analysis_results: Dict[str, Any]) -> str:
        """
        Gera seção de análise de correlação.
        """
        try:
            if 'correlation_analysis' not in analysis_results:
                return "<p>Análise de correlação não disponível.</p>"
            
            corr_data = analysis_results['correlation_analysis']
            html = ""
            
            if 'significant_correlations' in corr_data:
                html += "<h3>Correlações Significativas</h3>"
                html += "<table><thead><tr><th>Variável 1</th><th>Variável 2</th><th>Correlação Pearson</th><th>P-valor</th><th>Significância</th></tr></thead><tbody>"
                
                for corr in corr_data['significant_correlations'][:10]:  # Top 10
                    significance = "***" if corr['p_value'] < 0.001 else "**" if corr['p_value'] < 0.01 else "*"
                    html += f"""
                    <tr>
                        <td>{corr['variable_1']}</td>
                        <td>{corr['variable_2']}</td>
                        <td>{corr['pearson_correlation']:.3f}</td>
                        <td>{corr['p_value']:.4f}</td>
                        <td>{significance}</td>
                    </tr>
                    """
                
                html += "</tbody></table>"
                html += "<p><small>* p < 0.05, ** p < 0.01, *** p < 0.001</small></p>"
            
            return html
            
        except Exception as e:
            logger.error(f"Erro ao gerar seção de correlação: {str(e)}")
            return "<p>Erro ao gerar análise de correlação.</p>"
    
    def _generate_regression_section(self, analysis_results: Dict[str, Any]) -> str:
        """
        Gera seção de análise de regressão.
        """
        try:
            if 'regression_analysis' not in analysis_results:
                return "<p>Análise de regressão não disponível.</p>"
            
            reg_data = analysis_results['regression_analysis']
            html = ""
            
            for target, analysis in reg_data.items():
                html += f"<h3>Modelos para {target}</h3>"
                
                if 'models' in analysis:
                    html += "<table><thead><tr><th>Modelo</th><th>R² Treino</th><th>R² Teste</th><th>RMSE Teste</th><th>CV Média R²</th></tr></thead><tbody>"
                    
                    for model_name, metrics in analysis['models'].items():
                        html += f"""
                        <tr>
                            <td>{model_name}</td>
                            <td>{metrics.get('train_r2', 0):.3f}</td>
                            <td>{metrics.get('test_r2', 0):.3f}</td>
                            <td>{metrics.get('test_rmse', 0):.3f}</td>
                            <td>{metrics.get('cv_mean_r2', 0):.3f}</td>
                        </tr>
                        """
                    
                    html += "</tbody></table>"
            
            return html
            
        except Exception as e:
            logger.error(f"Erro ao gerar seção de regressão: {str(e)}")
            return "<p>Erro ao gerar análise de regressão.</p>"
    
    def _generate_clustering_section(self, analysis_results: Dict[str, Any]) -> str:
        """
        Gera seção de análise de clustering.
        """
        try:
            if 'clustering_analysis' not in analysis_results:
                return "<p>Análise de clustering não disponível.</p>"
            
            cluster_data = analysis_results['clustering_analysis']
            html = ""
            
            if 'best_clustering' in cluster_data:
                best_k = cluster_data['best_clustering']
                html += f"<p><strong>Número ótimo de clusters:</strong> {best_k}</p>"
                
                if 'clustering_results' in cluster_data and best_k in cluster_data['clustering_results']:
                    best_result = cluster_data['clustering_results'][best_k]
                    
                    if 'cluster_characteristics' in best_result:
                        html += "<h3>Características dos Clusters</h3>"
                        
                        for cluster_name, cluster_info in best_result['cluster_characteristics'].items():
                            html += f"<h4>{cluster_name}</h4>"
                            html += f"<p><strong>Estados:</strong> {', '.join([self.state_names.get(s, s) for s in cluster_info['states']])}</p>"
                            html += f"<p><strong>Tamanho:</strong> {cluster_info['size']} estados</p>"
                            
                            if 'characteristics' in cluster_info:
                                html += "<ul>"
                                for char, value in cluster_info['characteristics'].items():
                                    html += f"<li><strong>{char}:</strong> {value:.2f}</li>"
                                html += "</ul>"
            
            return html
            
        except Exception as e:
            logger.error(f"Erro ao gerar seção de clustering: {str(e)}")
            return "<p>Erro ao gerar análise de clustering.</p>"
    
    def generate_pdf_report(self, html_file: str) -> str:
        """
        Converte relatório HTML para PDF.
        
        Args:
            html_file: Caminho do arquivo HTML.
            
        Returns:
            Caminho do arquivo PDF gerado.
        """
        try:
            import weasyprint
        except ImportError:
            logger.warning("WeasyPrint não disponível. PDF não será gerado.")
            return ""
        
        try:
            pdf_file = html_file.replace('.html', '.pdf')
            
            # Gerar PDF
            weasyprint.HTML(filename=html_file).write_pdf(pdf_file)
            
            logger.info(f"Relatório PDF gerado: {pdf_file}")
            return pdf_file
            
        except Exception as e:
            logger.error(f"Erro ao gerar PDF: {str(e)}")
            return ""
    
    def generate_all_reports(self) -> Dict[str, str]:
        """
        Gera todos os tipos de relatórios.
        
        Returns:
            Dicionário com tipos de relatório e caminhos dos arquivos.
        """
        logger.info("Gerando todos os relatórios...")
        
        try:
            reports = {}
            
            # Relatório executivo
            logger.info("Gerando relatório executivo...")
            exec_html = self.generate_executive_report()
            if exec_html:
                reports['executive_html'] = exec_html
                
                # PDF do executivo
                exec_pdf = self.generate_pdf_report(exec_html)
                if exec_pdf:
                    reports['executive_pdf'] = exec_pdf
            
            # Relatório técnico
            logger.info("Gerando relatório técnico...")
            tech_html = self.generate_technical_report()
            if tech_html:
                reports['technical_html'] = tech_html
                
                # PDF do técnico
                tech_pdf = self.generate_pdf_report(tech_html)
                if tech_pdf:
                    reports['technical_pdf'] = tech_pdf
            
            # Salvar índice de relatórios
            self._save_reports_index(reports)
            
            logger.info(f"Relatórios gerados: {len(reports)} arquivos")
            return reports
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatórios: {str(e)}")
            return {}
    
    def _save_reports_index(self, reports: Dict[str, str]) -> None:
        """
        Salva índice dos relatórios gerados.
        """
        try:
            index_data = {
                'generation_date': datetime.now().isoformat(),
                'total_reports': len(reports),
                'reports': {}
            }
            
            for report_type, file_path in reports.items():
                index_data['reports'][report_type] = {
                    'file_path': file_path,
                    'file_name': Path(file_path).name,
                    'file_size': Path(file_path).stat().st_size if Path(file_path).exists() else 0
                }
            
            index_file = self.reports_dir / "reports_index.json"
            with open(index_file, 'w', encoding='utf-8') as f:
                json.dump(index_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Índice de relatórios salvo: {index_file}")
            
        except Exception as e:
            logger.error(f"Erro ao salvar índice de relatórios: {str(e)}")


if __name__ == "__main__":
    # Exemplo de uso
    from pathlib import Path
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    
    # Criar gerador de relatórios
    data_dir = Path("../data")
    report_generator = GermanCrimeReportGenerator(data_dir)
    
    # Gerar todos os relatórios
    reports = report_generator.generate_all_reports()
    
    if reports:
        print("Relatórios gerados com sucesso!")
        for report_type, file_path in reports.items():
            print(f"{report_type}: {file_path}")
        print(f"Relatórios salvos em: {report_generator.reports_dir}")
    else:
        print("Falha na geração dos relatórios")