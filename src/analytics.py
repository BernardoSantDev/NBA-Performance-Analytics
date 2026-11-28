"""Funções de análise independentes da interface e das APIs."""
import pandas as pd

ESTATISTICAS = {
    'PONTOS': 'Pontos', 'REBOTES': 'Rebotes', 'ASSISTENCIAS': 'Assistências',
    'PRA': 'Pontos + rebotes + assistências', 'ROUBOS': 'Roubos', 'TOCOS': 'Tocos',
    'TURNOVERS': 'Turnovers', 'MINUTOS': 'Minutos', 'PLUS_MINUS': 'Plus/minus',
    'REBOTES_OFENSIVOS': 'Rebotes ofensivos', 'REBOTES_DEFENSIVOS': 'Rebotes defensivos',
    'CESTAS_CONVERTIDAS': 'Cestas convertidas', 'CESTAS_TENTADAS': 'Cestas tentadas',
    'C3_CONVERTIDOS': 'Cestas de três', 'C3_TENTADOS': 'Tentativas de três',
    'LL_CONVERTIDOS': 'Lances livres convertidos', 'LL_TENTADOS': 'Lances livres tentados',
    'FG_%': 'FG%', 'C3_%': '3P%', 'LL_%': 'FT%', 'EFG_%': 'eFG%', 'TS_%': 'TS%',
}
CONTAGENS = ['PONTOS', 'REBOTES', 'ASSISTENCIAS', 'PRA', 'ROUBOS', 'TOCOS', 'TURNOVERS', 'C3_CONVERTIDOS']


def resumo(df, coluna):
    s = df[coluna].dropna()
    media = s.mean()
    desvio = s.std(ddof=1)
    # CV não é adequado para escalas com valores negativos ou média nula.
    cv = 100 * desvio / media if len(s) > 1 and media > 0 and coluna != 'PLUS_MINUS' and (s >= 0).all() else float('nan')
    return {'Jogos válidos': len(s), 'Média': media, 'Mediana': s.median(),
            'Desvio padrão': desvio, 'Variância': s.var(ddof=1), 'CV (%)': cv,
            'Mínimo': s.min(), 'Q1': s.quantile(.25), 'Q3': s.quantile(.75), 'Máximo': s.max()}


def agrupar(df, grupo, coluna):
    return (df.dropna(subset=[coluna]).groupby(grupo, dropna=False, observed=True)[coluna]
            .agg(Jogos='count', Média='mean', Mediana='median', Desvio='std')
            .sort_values('Jogos', ascending=False).reset_index())


def por_36(df, coluna):
    validos = df.loc[(df['MINUTOS'] > 0) & df[coluna].notna()]
    total = validos['MINUTOS'].sum()
    return 36 * validos[coluna].sum() / total if total > 0 else float('nan')


def eficiencia(df):
    """Taxas agregadas: razão dos totais das mesmas partidas completas."""
    formulas = {
        'FG%': (['CESTAS_CONVERTIDAS', 'CESTAS_TENTADAS'], lambda t: t['CESTAS_CONVERTIDAS'], lambda t: t['CESTAS_TENTADAS']),
        '3P%': (['C3_CONVERTIDOS', 'C3_TENTADOS'], lambda t: t['C3_CONVERTIDOS'], lambda t: t['C3_TENTADOS']),
        'FT%': (['LL_CONVERTIDOS', 'LL_TENTADOS'], lambda t: t['LL_CONVERTIDOS'], lambda t: t['LL_TENTADOS']),
        'eFG%': (['CESTAS_CONVERTIDAS', 'C3_CONVERTIDOS', 'CESTAS_TENTADAS'], lambda t: t['CESTAS_CONVERTIDAS'] + .5*t['C3_CONVERTIDOS'], lambda t: t['CESTAS_TENTADAS']),
        'TS%': (['PONTOS', 'CESTAS_TENTADAS', 'LL_TENTADOS'], lambda t: t['PONTOS'], lambda t: 2*(t['CESTAS_TENTADAS'] + .44*t['LL_TENTADOS'])),
    }
    resultado = {}
    for nome, (cols, num, den) in formulas.items():
        pares = df[cols].dropna()
        totais = pares.sum()
        d = den(totais)
        resultado[nome] = (100 * num(totais) / d if d > 0 else float('nan'), len(pares))
    return resultado


def evolucao(df, coluna, janela=5):
    dados = df[['DATA', 'ADVERSARIO', coluna]].sort_values('DATA').dropna(subset=[coluna]).copy()
    dados['Média móvel'] = dados[coluna].rolling(janela, min_periods=janela).mean()
    return dados


def correlacoes(df):
    cols = ['MINUTOS', 'PONTOS', 'REBOTES', 'ASSISTENCIAS', 'ROUBOS', 'TOCOS', 'TURNOVERS', 'CESTAS_TENTADAS']
    return df[cols].corr(min_periods=5)


def minutos(df, coluna):
    dados = df.copy()
    dados['Faixa de minutos'] = pd.cut(dados['MINUTOS'], [-1, 10, 20, 30, 40, float('inf')], labels=['0–10', '>10–20', '>20–30', '>30–40', '>40'])
    return agrupar(dados.dropna(subset=['Faixa de minutos']), 'Faixa de minutos', coluna)


def comparar(df_a, df_b, nomes, colunas):
    linhas = []
    for coluna in colunas:
        for nome, df in zip(nomes, [df_a, df_b]):
            s = resumo(df, coluna)
            linhas.append({'Jogador': nome, 'Estatística': ESTATISTICAS[coluna], 'Jogos válidos': s['Jogos válidos'], 'Média': s['Média'], 'Mediana': s['Mediana'], 'Desvio padrão': s['Desvio padrão'], 'Por 36 min': por_36(df, coluna) if coluna in CONTAGENS else float('nan')})
    return pd.DataFrame(linhas)
