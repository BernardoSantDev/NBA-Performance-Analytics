"""Entrada da aplicação Streamlit: coleta, filtros e navegação."""
import streamlit as st
from nba_api.stats.static import players
from src.data_loader import carregar_dados_jogador, DadosIndisponiveis, temporada_atual
from src.cleaning import limpar_dados, MAPA_ESTATISTICAS
from src.analytics import ESTATISTICAS
from src.views import mostrar_analise, mostrar_comparacao, mostrar_fonte

st.set_page_config(page_title='NBA Performance Analytics', page_icon='🏀', layout='wide')
st.title('NBA Performance Analytics')

@st.cache_data(ttl=86400)
def lista_jogadores():
    return sorted(p['full_name'] for p in players.get_players())

ano = int(temporada_atual().split('-')[0])
temporadas = [f'{a}-{(a+1)%100:02d}' for a in range(ano, 1999, -1)]
with st.sidebar:
    st.header('Consulta de dados')
    modo = st.radio('Modo', ['Análise individual', 'Comparar jogadores'])
    nomes = lista_jogadores()
    with st.form('consulta'):
        jogador = st.selectbox('Jogador', nomes, index=None, placeholder='Pesquise pelo nome')
        outro = st.selectbox('Segundo jogador', nomes, index=None, placeholder='Pesquise pelo nome') if modo == 'Comparar jogadores' else None
        temporada = st.selectbox('Temporada', temporadas)
        fase = st.selectbox('Fase', ['Temporada regular', 'Playoffs', 'Ambos'])
        estatistica_fonte = st.selectbox('Indicador prioritário na coleta', list(ESTATISTICAS), format_func=ESTATISTICAS.get)
        consultar = st.form_submit_button('Carregar dados', use_container_width=True)
    st.caption('Fontes: ESPN e NBA API. A cobertura depende da temporada e do provedor. Após carregar, altere o indicador analisado sem nova consulta, quando houver dados.')

if consultar:
    st.session_state.pop('consulta_resultado', None)
    if not jogador or (modo == 'Comparar jogadores' and (not outro or jogador == outro)):
        st.warning('Selecione os jogadores corretamente.')
    else:
        try:
            with st.spinner('Consultando fontes de dados...'):
                fase_id = {'Temporada regular': '1', 'Playoffs': '2', 'Ambos': '3'}[fase]
                original = next((k for k, v in MAPA_ESTATISTICAS.items() if v == estatistica_fonte), None)
                quadros = []
                for nome in [jogador] + ([outro] if outro else []):
                    bruto = carregar_dados_jogador(nome, fase_id, original, temporada=temporada)
                    if bruto is None or bruto.empty:
                        raise DadosIndisponiveis(f'Nenhum histórico encontrado para {nome} nessa consulta.')
                    limpo = limpar_dados(bruto)
                    limpo.attrs.update(bruto.attrs)
                    if limpo.empty:
                        raise DadosIndisponiveis(f'Sem partidas válidas para {nome}.')
                    quadros.append(limpo)
                st.session_state['consulta_resultado'] = (quadros, modo, fase, estatistica_fonte)
        except DadosIndisponiveis as erro:
            st.error('Não foi possível obter o histórico solicitado.')
            with st.expander('Detalhes da consulta'):
                st.write(str(erro))

resultado = st.session_state.get('consulta_resultado')
if not resultado:
    st.info('Selecione um jogador e uma temporada no menu lateral para iniciar.')
    st.stop()
quadros, modo_carregado, fase_carregada, priorizada = resultado
# Mantém a procedência dos dados fora do cabeçalho principal.
if any(df.attrs.get('cache') for df in quadros):
    st.warning('Exibindo dados em cache: o histórico pode estar desatualizado.')
with st.sidebar.expander('Informações da consulta', expanded=False):
    st.write(f'{modo_carregado} | {fase_carregada}')
    for df in quadros:
        mostrar_fonte(df)

with st.expander('Filtros do histórico', expanded=True):
    cols = st.columns(4)
    n = cols[0].selectbox('Jogos mais recentes', ['Todos', 5, 10, 15, 20, 30])
    mando = cols[1].selectbox('Mando', ['Todos', 'Casa', 'Fora', 'Desconhecido'])
    adversarios = sorted(set().union(*(set(df['ADVERSARIO'].dropna()) for df in quadros)))
    adversario = cols[2].selectbox('Adversário', ['Todos'] + adversarios)
    intervalo = cols[3].checkbox('Filtrar minutos')
    faixa = st.slider('Faixa de minutos', 0, max(60, int(max(df['MINUTOS'].max() if df['MINUTOS'].notna().any() else 0 for df in quadros))+1), (0, 60)) if intervalo else None


def filtrar(df):
    if mando != 'Todos':
        df = df[df['MANDO'] == mando]
    if adversario != 'Todos':
        df = df[df['ADVERSARIO'] == adversario]
    if faixa is not None:
        df = df[df['MINUTOS'].between(*faixa)]
    return df.head(n) if n != 'Todos' else df

filtrados = [filtrar(df) for df in quadros]
if any(df.empty for df in filtrados):
    st.warning('Não há partidas para um ou mais jogadores no recorte selecionado.')
    st.stop()
if len(filtrados) == 1:
    st.subheader('Escolha a estatística do jogador')
    c1, c2 = st.columns(2)
    estatistica = c1.selectbox('Estatística', list(ESTATISTICAS), index=list(ESTATISTICAS).index(priorizada), format_func=ESTATISTICAS.get, key=f'indicador_{priorizada}')
    janela = c2.slider('Janela da média móvel', 3, 15, 5)
    mostrar_analise(filtrados[0], estatistica, janela)
else:
    mostrar_comparacao(*filtrados, [df.attrs.get('jogador', f'Atleta {i+1}') for i, df in enumerate(quadros)])
