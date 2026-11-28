"""Aba interativa para investigar valores observados por partida."""
import altair as alt
import streamlit as st
from src.analytics import ESTATISTICAS
from src.frequencia import OPERADORES, consultar_frequencia, distribuicao_frequencia


def mostrar_frequencia(df, estatistica):
    nome = ESTATISTICAS[estatistica]
    st.subheader(f'Consultar quantidades — {nome}')
    valores = df[estatistica].dropna()
    if valores.empty:
        st.info('Não há dados para esse indicador.')
        return
    a, b, c = st.columns(3)
    operador = a.selectbox('Tipo de consulta', list(OPERADORES), format_func=OPERADORES.get, key=f'freq_op_{estatistica}')
    # Contagens são inteiras; minutos e percentuais aceitam decimais.
    decimal = estatistica == 'MINUTOS' or estatistica.endswith('%')
    valor_padrao = float(round(valores.median(), 2)) if decimal else int(round(valores.median()))
    minimo_permitido = None if estatistica == 'PLUS_MINUS' else (0.0 if decimal else 0)
    kwargs = dict(min_value=minimo_permitido, step=0.1 if decimal else 1, format='%.2f' if decimal else '%d')
    valor = b.number_input('Valor mínimo' if operador == 'range' else f'Valor ({nome})', value=valor_padrao, key=f'freq_valor_{estatistica}', **kwargs)
    maximo = c.number_input('Valor máximo', value=max(valor, valor_padrao), key=f'freq_max_{estatistica}', **kwargs) if operador == 'range' else None
    try:
        r = consultar_frequencia(df, estatistica, operador, valor, maximo)
    except ValueError as erro:
        st.warning(str(erro))
        return
    if not r['total']:
        st.info('Nenhuma partida com valor válido.')
        return
    # Resumo textual da consulta, além dos indicadores e gráficos.
    texto_valor = f'{valor:g}'
    condicao = {'min': f'pelo menos {texto_valor}', 'eq': f'exatamente {texto_valor}', 'max': f'no máximo {texto_valor}', 'range': f'entre {texto_valor} e {maximo:g}' if maximo is not None else ''}[operador]
    st.markdown(f"**{r['correspondentes']} de {r['total']} jogos** ({r['percentual']:.1f}%) correspondem à consulta: {nome} — {condicao}.")
    for col, label, v in zip(st.columns(4), ['Jogos válidos', 'Jogos correspondentes', 'Frequência histórica', 'Sem informação'], [r['total'], r['correspondentes'], f"{r['percentual']:.1f}%", r['ausentes']]):
        col.metric(label, v)
    st.caption('O percentual considera apenas partidas com valor conhecido. Comparações usam duas casas decimais e incluem os limites.')
    historico = r['historico'].sort_values('DATA').copy()
    historico['Consulta'] = historico['CORRESPONDE'].map({True: 'Corresponde', False: 'Não corresponde'})
    historico['Partida'] = historico['DATA'].dt.strftime('%d/%m/%Y') + ' · ' + historico['ADVERSARIO'].astype(str)
    chart = alt.Chart(historico).mark_bar().encode(
        x=alt.X('Partida:N', sort=historico['Partida'].tolist(), title='Partida', axis=alt.Axis(labelAngle=-45)),
        y=alt.Y(f'{estatistica}:Q', title=nome),
        color=alt.Color('Consulta:N', scale=alt.Scale(domain=['Corresponde', 'Não corresponde'], range=['#22C55E', '#94A3B8'])),
        tooltip=[alt.Tooltip('DATA:T', format='%d/%m/%Y'), 'ADVERSARIO:N', 'MANDO:N', 'RESULTADO:N', alt.Tooltip(f'{estatistica}:Q', title=nome, format='.2f'), 'Consulta:N'],
    ).interactive()
    st.altair_chart(chart, use_container_width=True)
    st.subheader('Partidas correspondentes')
    campos = list(dict.fromkeys(['DATA', 'ADVERSARIO', 'MANDO', 'RESULTADO', 'MINUTOS', estatistica]))
    partidas = r['partidas'][campos].sort_values('DATA', ascending=False).copy()
    partidas['DATA'] = partidas['DATA'].dt.strftime('%d/%m/%Y')
    if partidas.empty:
        st.info('Nenhuma partida corresponde à consulta.')
    else:
        st.dataframe(partidas, hide_index=True, use_container_width=True)
        st.download_button('Exportar partidas correspondentes (CSV)', partidas.to_csv(index=False).encode('utf-8-sig'), 'partidas_correspondentes.csv', 'text/csv', key=f'freq_csv_{estatistica}')
    st.subheader('Distribuição completa dos valores')
    st.caption('Veja quantas partidas tiveram exatamente, pelo menos ou no máximo cada valor observado.')
    st.dataframe(distribuicao_frequencia(df, estatistica).round(2), hide_index=True, use_container_width=True)
