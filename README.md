# 🏀 NBA Performance Analytics

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Altair](https://img.shields.io/badge/Altair-Data%20Visualization-2563EB)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-0E7490)

Plataforma interativa de **Sports Analytics e Data Science** para análise de desempenho individual de jogadores da NBA. O projeto transforma históricos de partidas em indicadores estatísticos, comparações contextualizadas e visualizações interativas, utilizando Python e Streamlit.

## 🌐 Dashboard online

[Acessar NBA Performance Analytics no Streamlit](https://nba-performance-analytics2.streamlit.app/)

## 🎯 Objetivo

Explorar padrões, evolução e consistência do desempenho de atletas a partir de dados esportivos, aplicando conceitos de integração de APIs, tratamento de dados, feature engineering, estatística descritiva e visualização de dados.

O sistema permite responder perguntas como:

- Em quantas partidas um atleta registrou pelo menos 25 pontos?
- Quantos jogos terminou com exatamente 10 assistências?
- Como seu desempenho evoluiu ao longo da temporada?
- Há diferenças entre partidas em casa e fora ou contra determinados adversários?
- Como dois atletas se comparam considerando a produção por jogo e por 36 minutos?

## 📊 Funcionalidades

| Módulo | Recursos |
| --- | --- |
| Consulta de dados | Seleção por jogador, temporada e fase (regular, playoffs ou ambas). |
| Filtros | Jogos recentes, adversário, mando de quadra e faixa de minutos. |
| Consultar quantidades | Contagem de jogos por valor exato, mínimo, máximo ou intervalo, frequência histórica, gráfico e tabela de partidas correspondentes. |
| Visão geral | Média, mediana, desvio padrão, variância, quartis, coeficiente de variação, extremos, histograma e média móvel. |
| Contexto de jogo | Comparações por mando, resultado, adversário e faixa de minutos; relação entre minutos e desempenho. |
| Métricas avançadas | Eficiência de arremessos, produção por 36 minutos e matriz de correlação de Pearson. |
| Comparação de jogadores | Comparação de dois atletas com indicadores selecionáveis. |
| Histórico e exportação | Consulta ao histórico filtrado e exportação CSV do histórico ou das partidas correspondentes. |

### Indicadores disponíveis

| Categoria | Estatísticas |
| --- | --- |
| Produção ofensiva | Pontos, assistências, cestas convertidas e tentadas, cestas de três e tentativas, lances livres convertidos e tentados. |
| Rebotes e defesa | Rebotes totais, ofensivos e defensivos, roubos de bola e tocos. |
| Participação | Minutos, turnovers e plus/minus. |
| Indicadores derivados | PRA (pontos + rebotes + assistências), FG%, 3P%, FT%, eFG% e TS%. |

A disponibilidade de cada indicador depende da fonte e da temporada consultadas.

## 🔎 Exemplo de utilização

1. Selecione um jogador no menu lateral.
2. Escolha a temporada e a fase, e clique em **Carregar dados**.
3. Ajuste os filtros do histórico, se necessário.
4. Escolha **Pontos** no seletor de estatísticas.
5. Na aba **Consultar quantidades**, selecione **Pelo menos** e informe `25`.
6. Confira os jogos correspondentes, a frequência histórica, o gráfico e a tabela de partidas.

Exemplo hipotético de uma consulta (dados ilustrativos):

| Indicador | Resultado |
| --- | ---: |
| Jogos válidos | 10 |
| Partidas com 25 ou mais pontos | 7 |
| Frequência histórica | 70% |

Também é possível consultar valores exatos, máximos e intervalos, além de escolher outras estatísticas sem fazer nova coleta quando os dados já estiverem disponíveis.

## 🧩 Pipeline de dados

```mermaid
flowchart TD
    A[Consulta de jogador e temporada] --> B[Camada de coleta]
    B --> C[ESPN]
    C -->|Falha ou indicador indisponível| D[NBA API]
    C -->|Dados disponíveis| E[Validação e cache]
    D -->|Dados disponíveis| E
    D -->|Falha ou dados insuficientes| F[Cache local disponível]
    F --> G[Limpeza e padronização]
    E --> G
    G --> H[Feature Engineering]
    H --> I[Análise estatística]
    I --> J[Dashboard Streamlit]
    J --> K[Exportação CSV]
```

A arquitetura separa a coleta, a transformação, os cálculos estatísticos e a interface. Essa divisão facilita manutenção, testes e futuras extensões.

## 🛠️ Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| Python | Linguagem principal e organização modular. |
| Pandas | Tratamento, agregação e análise de dados. |
| Requests | Comunicação HTTP com serviços externos. |
| nba_api | Consulta ao serviço de estatísticas da NBA. |
| ESPN | Fonte alternativa de históricos de partidas, priorizada na coleta atual. |
| Streamlit | Dashboard interativo. |
| Altair | Gráficos e visualizações estatísticas. |
| Pytest | Testes unitários dos cálculos. |
| Git e GitHub | Controle de versão e documentação. |

## 📁 Estrutura do projeto

```text
NBA-Performance-Analytics/
├── .streamlit/
│   └── config.toml           # Tema visual
├── src/
│   ├── __init__.py
│   ├── analytics.py          # Estatística descritiva e métricas avançadas
│   ├── cleaning.py           # Limpeza, normalização e indicadores derivados
│   ├── data_loader.py        # Orquestração de fontes e cache
│   ├── espn_loader.py        # Adaptador de dados ESPN
│   ├── frequencia.py         # Consultas e distribuição de frequência
│   ├── frequencia_view.py    # Interface de consulta de quantidades
│   ├── main.py               # Consulta básica via terminal
│   └── views.py              # Componentes de análise e visualização
├── tests/
│   ├── test_analytics.py
│   └── test_frequencia.py
├── .gitignore
├── app.py                    # Entrada do dashboard
├── requirements.txt
└── README.md
```

A pasta `data/cache/` é criada durante a coleta e não precisa ser versionada.

## ⚙️ Instalação

Requisitos: Python 3.10 ou superior e Git. Recomenda-se Python 3.11 ou 3.12 em um ambiente virtual.

### 1. Clone o repositório

```bash
git clone https://github.com/BernardoSantDev/NBA-Performance-Analytics.git
cd NBA-Performance-Analytics
python -m venv venv
```

### 2. Ative o ambiente virtual

**Windows (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 3. Instale as dependências

```bash
python -m pip install -r requirements.txt
```

### 4. Execute o dashboard

```bash
python -m streamlit run app.py
```

Acesse o endereço local informado no terminal (normalmente `http://localhost:8501`).

Para utilizar o modo terminal:

```bash
python -m src.main
```

## 🧪 Testes

```bash
python -m pip install pytest
python -m pytest -q
```

Os testes verificam cálculos estatísticos, eficiência, evolução temporal, comparação de atletas e consultas de frequência usando amostras controladas. Não substituem a validação da coleta externa ou da interface em produção.

## 📐 Metodologia e qualidade dos dados

- Valores ausentes são mantidos como ausentes, não substituídos por zero.
- A frequência histórica divide o número de partidas correspondentes pelo número de partidas com valor válido no recorte. As comparações usam duas casas decimais e limites inclusivos.
- O desvio padrão e a variância são amostrais. O coeficiente de variação não é usado para plus/minus, médias não positivas ou séries com valores negativos.
- As taxas agregadas de eficiência utilizam totais de partidas completas para cada métrica. TS% utiliza o fator aproximado de 0,44 para lances livres.
- A produção por 36 minutos utiliza a razão entre a produção total e os minutos totais válidos.
- A correlação de Pearson exige pelo menos cinco pares válidos; correlação não implica causalidade.

### Limitações

A ESPN é priorizada na coleta atual, com NBA API como alternativa e cache local como contingência. Os serviços externos podem apresentar indisponibilidade, alterações de formato ou cobertura incompleta. O cache pode conter dados desatualizados e não constitui armazenamento persistente garantido em serviços de hospedagem. Os resultados são descritivos do histórico observado, não previsões de desempenho futuro.

## 🚀 Roadmap

### Implementado

- [x] Integração com ESPN e NBA API, com fallback e cache.
- [x] Limpeza, padronização e indicadores derivados.
- [x] Estatística descritiva e análise contextual.
- [x] Comparação entre dois jogadores.
- [x] Dashboard interativo e consulta de quantidades.
- [x] Exportação CSV e testes unitários iniciais.

### Próximas melhorias — análise esportiva

- [ ] Indicadores combinados PR, PA e RA (PRA já disponível).
- [ ] Double-double, triple-double e sequências de desempenho.
- [ ] Comparação entre temporadas e evolução mensal.
- [ ] Rankings, seleção por equipe e identidade visual dos atletas e times.
- [ ] Aprimoramento da comparação por adversário e validação geral da interface.

### Evolução futura

- [ ] Banco de dados PostgreSQL e pipeline ETL automatizado.
- [ ] Armazenamento histórico e análise coletiva das equipes.
- [ ] Métricas de ritmo, descanso e calendário.
- [ ] Modelos de Machine Learning para desempenho com validação temporal.
- [ ] API REST, relatórios automatizados, Docker e CI/CD.

## 💼 Aplicações e competências demonstradas

Projeto de portfólio voltado à Ciência de Dados, Data Analytics e Sports Analytics, demonstrando integração de APIs, tratamento de dados, análise exploratória, construção de indicadores, visualização, testes e organização modular de aplicações Python.

## 👨‍💻 Autor

**Bernardo Silva Sant Ana de Oliveira** — estudante de Ciência da Computação.

[GitHub](https://github.com/BernardoSantDev) · [LinkedIn](https://www.linkedin.com/in/bernardossantana/)

---

Projeto independente, desenvolvido para fins educacionais e de portfólio, sem afiliação oficial à NBA ou à ESPN.
