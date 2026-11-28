"""Componentes de visualização do dashboard."""
import altair as alt
import pandas as pd
import streamlit as st
from src.frequencia_view import mostrar_frequencia
from src.analytics import (ESTATISTICAS, CONTAGENS, resumo, agrupar, por_36,
                           eficiencia, evolucao, correlacoes, minutos, comparar)


def formatar(valor):
    return '—' if pd.isna(valor) else f'{valor:.2f}'


def tabela(df):
    st.dataframe(df, use_container_width=True, hide_index=True)


def mostrar_fonte(df):
    meta = df.attrs
    st.caption(f"{meta.get('jogador', '')} | {meta.get('temporada', '')} | Fonte: {meta.get('fonte', 'Não informada')}")
    if 'COLETADO_EM' in df and not df.empty:
        st.caption(f"Coletado em (UTC): {df['COLETADO_EM'].iloc[0]}")


def mostrar_analise(df, estatistica, janela):
    nome = ESTATISTICAS[estatistica]
    s = resumo(df, estatistica)
    if not s['Jogos válidos']:
        st.warning('Nenhum valor disponível para a estatística e os filtros selecionados. Se necessário, priorize esse indicador na consulta lateral e carregue os dados novamente.')
        return
    st.caption(f"{len(df)} jogos no recorte | {s['Jogos válidos']} com {nome} disponível. Valores ausentes não são tratados como zero.")
    cols = st.columns(5)
    for col, chave in zip(cols, ['Jogos válidos', 'Média', 'Mediana', 'Desvio padrão', 'Máximo']):
        col.metric(chave, str(s[chave]) if chave == 'Jogos válidos' else formatar(s[chave]))
    # A consulta de quantidades é a primeira aba e abre por padrão.
    frequencia, geral, contexto, avancado, historico = st.tabs(['Consultar quantidades', 'Visão geral', 'Contexto de jogo', 'Métricas avançadas', 'Histórico e exportação'])
    with frequencia:
        mostrar_frequencia(df, estatistica)
    with geral:
        st.subheader(f'Evolução de {nome.lower()}')
        dados = evolucao(df, estatistica, janela)
        longo = dados.melt(id_vars=['DATA', 'ADVERSARIO'], value_vars=[estatistica, 'Média móvel'], var_name='Série', value_name='Valor')
        longo['Série'] = longo['Série'].replace({estatistica: nome})
        chart = alt.Chart(longo.dropna(subset=['Valor'])).mark_line(point=True).encode(x=alt.X('DATA:T', title='Data'), y=alt.Y('Valor:Q', title=nome, scale=alt.Scale(zero=False)), color='Série:N', tooltip=[alt.Tooltip('DATA:T', format='%d/%m/%Y'), 'ADVERSARIO:N', 'Série:N', alt.Tooltip('Valor:Q', format='.2f')]).interactive()
        st.altair_chart(chart, use_container_width=True)
        st.caption(f'Média móvel dos últimos {janela} jogos com valor disponível, dentro do recorte.')
        a, b = st.columns(2)
        with a:
            st.subheader('Distribuição')
            st.altair_chart(alt.Chart(df.dropna(subset=[estatistica])).mark_bar().encode(x=alt.X(f'{estatistica}:Q', bin=alt.Bin(maxbins=15), title=nome), y=alt.Y('count()', title='Jogos')), use_container_width=True)
        with b:
            st.subheader('Resumo estatístico')
            tabela(pd.DataFrame({'Indicador': list(s), 'Valor': [formatar(v) for v in s.values()]}))
        st.subheader('Extremos do desempenho')
        validos = df.dropna(subset=[estatistica])
        extremos = validos.loc[[validos[estatistica].idxmax(), validos[estatistica].idxmin()], ['DATA', 'ADVERSARIO', estatistica]].copy()
        extremos.insert(0, 'Indicador', ['Maior valor', 'Menor valor'])
        tabela(extremos)
    with contexto:
        st.subheader('Desempenho por contexto')
        a, b = st.columns(2)
        with a:
            st.markdown('**Casa e fora**')
            tabela(agrupar(df, 'MANDO', estatistica).round(2))
        with b:
            st.markdown('**Vitórias e derrotas**')
            tabela(agrupar(df, 'RESULTADO', estatistica).round(2))
        st.subheader('Por adversário')
        tabela(agrupar(df, 'ADVERSARIO', estatistica).round(2))
        st.subheader('Por tempo em quadra')
        tabela(minutos(df, estatistica).round(2))
        dados = df.dropna(subset=list(dict.fromkeys(['MINUTOS', estatistica])))
        if estatistica != 'MINUTOS':
            st.altair_chart(alt.Chart(dados).mark_circle(size=65, opacity=.7).encode(x=alt.X('MINUTOS:Q', title='Minutos'), y=alt.Y(f'{estatistica}:Q', title=nome), tooltip=['DATA:T', 'ADVERSARIO:N', 'MINUTOS:Q', f'{estatistica}:Q']), use_container_width=True)
        st.caption('As diferenças são descritivas e não demonstram causalidade; observe o tamanho das amostras.')
    with avancado:
        st.subheader('Eficiência de arremessos')
        for col, (chave, (valor, n)) in zip(st.columns(5), eficiencia(df).items()):
            col.metric(chave, formatar(valor) + ('%' if pd.notna(valor) else ''))
            col.caption(f'{n} jogos com dados')
        st.caption('Taxas calculadas a partir dos totais dos jogos completos para cada métrica. TS% usa o fator aproximado 0,44 para lances livres.')
        st.subheader('Produção por 36 minutos')
        tabela(pd.DataFrame([{'Estatística': ESTATISTICAS[c], 'Por 36 min': por_36(df, c)} for c in CONTAGENS]).round(2))
        st.subheader('Correlação de Pearson')
        matriz = correlacoes(df)
        longo = matriz.rename_axis('Variável X').reset_index().melt(id_vars='Variável X', var_name='Variável Y', value_name='Correlação')
        longo['Variável X'] = longo['Variável X'].map(ESTATISTICAS)
        longo['Variável Y'] = longo['Variável Y'].map(ESTATISTICAS)
        st.altair_chart(alt.Chart(longo.dropna(subset=['Correlação'])).mark_rect().encode(x=alt.X('Variável X:N', title=None), y=alt.Y('Variável Y:N', title=None), color=alt.Color('Correlação:Q', scale=alt.Scale(domain=[-1, 1], scheme='redblue')), tooltip=['Variável X:N', 'Variável Y:N', alt.Tooltip('Correlação:Q', format='.2f')]), use_container_width=True)
        st.caption('Mínimo de cinco observações válidas por par. Correlação não implica causalidade.')
    with historico:
        campos = ['DATA', 'ADVERSARIO', 'MANDO', 'RESULTADO'] + list(ESTATISTICAS)
        tabela(df[campos].round(2))
        st.download_button('Exportar histórico CSV', df.to_csv(index=False).encode('utf-8-sig'), file_name='historico_nba.csv', mime='text/csv')


def mostrar_comparacao(a, b, nomes):
    colunas = st.multiselect('Indicadores da comparação', list(ESTATISTICAS), default=['PONTOS', 'REBOTES', 'ASSISTENCIAS', 'PRA'], format_func=ESTATISTICAS.get)
    if not colunas:
        st.info('Selecione pelo menos um indicador.')
        return
    dados = comparar(a, b, nomes, colunas)
    tabela(dados.round(2))
    st.altair_chart(alt.Chart(dados.dropna(subset=['Média'])).mark_bar().encode(x=alt.X('Jogador:N', title=None), y=alt.Y('Média:Q', title='Média'), color='Jogador:N', column=alt.Column('Estatística:N', title=None), tooltip=['Jogador:N', 'Estatística:N', 'Jogos válidos:Q', alt.Tooltip('Média:Q', format='.2f')]).resolve_scale(y='independent'), use_container_width=True)
    st.caption('Cada atleta possui sua própria amostra de jogos; as médias de percentuais são por partida, não taxas agregadas.')
