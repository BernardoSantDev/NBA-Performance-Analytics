# NBA Performance Analytics

Plataforma de **Sports Analytics e Data Science** para explorar o desempenho individual de atletas da NBA a partir de históricos de partidas.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/) [![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-red)](https://streamlit.io/) [![Pandas](https://img.shields.io/badge/Pandas-data%20analysis-150458)](https://pandas.pydata.org/)

## Objetivo

Transformar dados esportivos em indicadores interpretáveis, comparações contextualizadas e visualizações interativas, com atenção à qualidade e à cobertura dos dados.

## Funcionalidades

- Consulta por atleta, temporada e fase; seleção por nome.
- Coleta ESPN e NBA API com cache local separado por fonte e temporada.
- Filtros por adversário, mando, minutos e jogos recentes.
- Média, mediana, desvio padrão amostral, variância, quartis e coeficiente de variação.
- Evolução temporal, média móvel, histograma e extremos observados.
- Explorador de frequência: valor exato, mínimo, máximo ou intervalo; distribuição acumulada, gráfico e exportação dos jogos correspondentes.
- Comparações por adversário, mando, resultado e tempo em quadra.
- Produção por 36 minutos, PRA e eficiência de arremessos (FG%, 3P%, FT%, eFG%, TS%).
- Correlação de Pearson e comparação entre dois atletas.
- Exportação do histórico filtrado em CSV.

## Arquitetura

```text
app.py                    Interface Streamlit e filtros
src/
  data_loader.py          Orquestração das fontes e cache
  espn_loader.py          Adaptador de histórico ESPN
  cleaning.py             Validação, normalização e métricas derivadas
  analytics.py            Estatística descritiva independente da interface
  views.py                Gráficos e componentes do dashboard
  frequencia.py           Consultas e distribuição de frequência
  frequencia_view.py      Interface do explorador de frequência
  main.py                 Consulta básica no terminal
tests/                    Testes unitários
.streamlit/config.toml    Tema visual
```

Fluxo: **Coleta → Padronização → Feature Engineering → Análise → Visualização**.

## Instalação e execução

```bash
git clone https://github.com/BernardoSantDev/AnaliseEsportivaNBA.git
cd AnaliseEsportivaNBA
python -m venv venv
```

Windows (PowerShell): `venv\Scripts\Activate.ps1`. Linux/macOS: `source venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Terminal: `python -m src.main`.

Testes: `python -m pip install pytest` e `python -m pytest -q`.

## Metodologia e limitações

As análises descrevem os jogos observados, não previsões. A frequência histórica usa apenas registros válidos do recorte filtrado, compara valores arredondados a duas casas e inclui os limites da consulta. Valores ausentes são mantidos como ausentes. Taxas agregadas de eficiência usam os totais dos jogos com dados completos para cada métrica. Percentuais por jogo não são equivalentes aos percentuais agregados. O TS% usa o fator aproximado de 0,44 para lances livres. O coeficiente de variação não é exibido para plus/minus ou médias não positivas. Por 36 minutos usa a razão entre produção e minutos totais nos jogos válidos. Correlações usam pelo menos cinco pares válidos e não implicam causalidade.

A ESPN é consultada primeiro, com NBA API como alternativa. Os endpoints externos podem mudar, falhar ou fornecer cobertura incompleta; cache pode estar desatualizado. A seleção de temporada não garante disponibilidade histórica. Estatísticas não disponíveis em determinada fonte não são inferidas. O cache local não é armazenamento persistente garantido em hospedagem na nuvem.

## Roadmap

1. Validar cobertura e disponibilidade das fontes em produção.
2. Automatizar coleta histórica e armazenamento em banco de dados.
3. Adicionar métricas de equipe, ritmo de jogo e descanso.
4. Desenvolver modelos de previsão de desempenho com validação temporal.
5. Ampliar testes, integração contínua, API própria e documentação.

## Autor

Bernardo Silva Sant Ana de Oliveira — projeto de portfólio em Ciência da Computação, Engenharia de Dados e Sports Analytics.
