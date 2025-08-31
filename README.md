# Análise de Crimes na Alemanha: Refugiados e Segurança Pública (2015-2024)

## Descrição do Projeto

Este projeto realiza uma análise rigorosa dos dados de criminalidade na Alemanha desde 2015, quando a então chanceler Angela Merkel abriu as fronteiras para refugiados. O objetivo é verificar se existe correlação estatística entre o aumento de crimes e a entrada de refugiados, ou se trata-se de um discurso midiático sem base empírica.

## Objetivos

- **Análise Comparativa**: Cruzamento entre dados oficiais de criminalidade e cobertura midiática
- **Verificação de Fatos**: Comparação entre o que é noticiado versus dados reais
- **Análise Política**: Influência de partidos de extrema direita (AfD) no cenário político e midiático
- **Rigor Metodológico**: Uso exclusivo de fontes oficiais alemãs e de alta credibilidade

## Fontes de Dados

### Fontes Oficiais Alemãs
- Bundeskriminalamt (BKA) - Polícia Criminal Federal
- Statistisches Bundesamt (Destatis) - Escritório Federal de Estatística
- Bundesamt für Migration und Flüchtlinge (BAMF) - Escritório Federal para Migração e Refugiados
- Ministérios estaduais de segurança pública

### Mídia e Análise
- Principais veículos de comunicação alemães
- Relatórios de organizações de direitos humanos
- Estudos acadêmicos revisados por pares

## Metodologia

1. **Coleta de Dados**: Extração de dados oficiais de criminalidade (2015-2024)
2. **Análise Temporal**: Identificação de tendências antes e após 2015
3. **Correlação Estatística**: Análise da relação entre imigração e criminalidade
4. **Análise de Mídia**: Monitoramento da cobertura jornalística
5. **Verificação Cruzada**: Comparação entre dados reais e narrativas midiáticas

## Estrutura do Projeto

```
crisis/
├── data/                 # Dados coletados
│   ├── official/        # Dados oficiais do governo alemão
│   ├── media/           # Análise de cobertura midiática
│   └── processed/       # Dados processados e limpos
├── analysis/            # Scripts de análise
├── results/             # Resultados e visualizações
├── docs/                # Documentação e relatórios
└── requirements.txt     # Dependências do projeto
```

## Tecnologias Utilizadas

- **Python 3.11+**: Linguagem principal
- **Pandas**: Manipulação de dados
- **NumPy**: Computação numérica
- **Matplotlib/Seaborn**: Visualização de dados
- **Scipy**: Análise estatística
- **Requests/BeautifulSoup**: Web scraping
- **Jupyter Notebooks**: Análise exploratória

## Instalação e Uso

1. Clone o repositório:
```bash
git clone https://github.com/[username]/crisis-analysis-germany.git
cd crisis-analysis-germany
```

2. Ative o ambiente virtual:
```bash
source .venvCrisis/bin/activate  # Linux/Mac
# ou
.venvCrisis\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Execute a análise:
```bash
python main.py
```

## Resultados Esperados

- Relatório estatístico detalhado sobre criminalidade na Alemanha
- Análise da correlação (ou ausência dela) entre imigração e crimes
- Comparativo entre narrativas midiáticas e dados empíricos
- Avaliação do impacto político da AfD no discurso público

## Considerações Éticas

Este projeto mantém rigor científico e evita vieses, utilizando apenas:
- Dados oficiais verificáveis
- Metodologia estatística robusta
- Fontes de alta credibilidade
- Análise imparcial dos resultados

## Licença

MIT License - Veja o arquivo LICENSE para detalhes.

## Contribuições

Contribuições são bem-vindas! Por favor, abra uma issue ou envie um pull request.

---

**Nota**: Este projeto tem fins acadêmicos e de pesquisa, buscando contribuir para o debate público baseado em evidências empíricas.