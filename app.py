import streamlit as st
from src.data_loader import carregar_dados_jogador, DadosIndisponiveis
from src.cleaning import limpar_dados, MAPA_ESTATISTICAS
from src.tendencia_recente import tendencia_recente
from src.tendencia_vs_time import tendencia_vs_time
from src.tendencia_por_minutos import tendencia_por_minutos
from src.medias_estatisticas import calcular_medias
from src.grafico_tendencia import grafico_tendencia
from src.probabilidade import calcular_probabilidade

st.set_page_config(page_title="NBA Props Analizador", layout="centered")

st.title("Analizador de Estatistica da NBA")
st.write("Analise tendências estatísticas de jogadores da NBA")

nome = st.text_input("Nome do jogador")

estatistica = st.selectbox( "Estatística", [ 
    "PONTOS", 
    "ASSISTENCIAS", 
    "REBOTES", 
    "REBOTES_OFENSIVOS", 
    "REBOTES_DEFENSIVOS", 
    "ROUBOS", 
    "TOCOS", 
    "TURNOVERS", 
    "C3_CONVERTIDOS", 
    "C3_TENTADOS", 
    "LL_CONVERTIDOS", 
    "LL_TENTADOS", 
    "MINUTOS", 
    "PLUS_MINUS" 
    ])

linha = st.number_input("Linha da aposta", value=10.0, step=0.5)
adversario = st.text_input("Adversário (ex: BOS, LAL, MIN)")

tipo_temporada = st.selectbox( 
    "Tipo de temporada", 
    [ 
        "Regular Season",
        "Playoffs", 
        "Ambos" 
    ] )

mapa_temporada = {
    "Regular Season": "1",
    "Playoffs": "2",
    "Ambos": "3"
}

ultimos = st.slider("Últimos jogos analisados", 5, 20, 10)
usar_minutos = st.checkbox("Filtrar por minutos jogados")

if usar_minutos:
    min_min = st.number_input("Min minutos", value=20)
    max_min = st.number_input("Max minutos", value=40)


if st.button("Analisar jogador"):
    if not nome.strip() or not adversario.strip():
        st.warning("Preencha jogador e adversário")
    elif usar_minutos and min_min > max_min:
        st.warning("O mínimo de minutos não pode superar o máximo.")
    else:
        try:
            with st.spinner("Buscando dados do jogador..."):
                coluna_original = next(k for k, v in MAPA_ESTATISTICAS.items() if v == estatistica)
                df = carregar_dados_jogador(nome.strip(), mapa_temporada[tipo_temporada], coluna_original)
        except DadosIndisponiveis as erro:
            st.error("As fontes de dados estão indisponíveis. Tente novamente mais tarde.")
            with st.expander("Detalhes técnicos"):
                st.write(str(erro))
            st.stop()
        if df is None:
            st.error("Jogador não encontrado ou nome ambíguo. Informe o nome completo.")
            st.stop()
        if df.empty:
            st.info("Nenhum jogo disponível para a temporada e fase selecionadas.")
            st.stop()
        fonte = df.attrs.get("fonte", "Desconhecida")
        temporada = df.attrs.get("temporada", "")
        st.caption(f"Fonte: {fonte} | Temporada: {temporada}")
        if df.attrs.get("cache"):
            st.warning("Exibindo dados em cache; o histórico pode estar desatualizado.")
        if "COLETADO_EM" in df:
            st.caption(f"Coleta: {df['COLETADO_EM'].iloc[0]}")
        df = limpar_dados(df)
        if df.empty or df[estatistica].isna().all():
            st.warning("A fonte não possui dados válidos para esta estatística.")
            st.stop()
        if df[estatistica].isna().any():
            st.warning("Jogos sem a estatística selecionada foram excluídos da análise.")
            df = df.dropna(subset=[estatistica])
        adversario = adversario.strip().upper()
        if not df.empty:
            st.subheader("📊 Tendência recente")
            tendencia_recente(
                df,
                estatistica,
                linha,
                ultimos
            )
            st.subheader("📊 Gráfico de tendência")
            grafico_tendencia(
                df,
                estatistica,
                ultimos
            )

            st.subheader("🎯 Probabilidade da linha")
            calcular_probabilidade(
                df,
                estatistica,
                linha,
                ultimos
            )

            st.subheader("🏀 Tendência vs adversário")
            tendencia_vs_time(
                df,
                estatistica,
                linha,
                adversario.upper()
            )
            if usar_minutos:
                st.subheader("⏱️ Tendência por minutos")
                tendencia_por_minutos(
                    df,
                    estatistica,
                    linha,
                    min_min,
                    max_min
                )
            st.subheader("📈 Médias comparativas")
            calcular_medias(
                df,
                estatistica,
                adversario.upper(),
                ultimos
            )