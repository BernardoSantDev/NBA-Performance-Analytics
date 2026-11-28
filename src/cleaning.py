import pandas as pd

MAPA_ESTATISTICAS = {
    'MIN': 'MINUTOS', 'FGM': 'CESTAS_CONVERTIDAS', 'FGA': 'CESTAS_TENTADAS',
    'FG3M': 'C3_CONVERTIDOS', 'FG3A': 'C3_TENTADOS', 'FTM': 'LL_CONVERTIDOS',
    'FTA': 'LL_TENTADOS', 'OREB': 'REBOTES_OFENSIVOS', 'DREB': 'REBOTES_DEFENSIVOS',
    'REB': 'REBOTES', 'AST': 'ASSISTENCIAS', 'STL': 'ROUBOS', 'BLK': 'TOCOS',
    'TOV': 'TURNOVERS', 'PTS': 'PONTOS', 'PLUS_MINUS': 'PLUS_MINUS',
}


def limpar_dados(df):
    df = df.rename(columns={**MAPA_ESTATISTICAS, 'GAME_DATE': 'DATA', 'MATCHUP': 'CONFRONTO', 'WL': 'RESULTADO'}).copy()
    df['ADVERSARIO'] = df['CONFRONTO'].str.split().str[-1].str.upper()
    for coluna in MAPA_ESTATISTICAS.values():
        if coluna not in df:
            df[coluna] = float('nan')
        df[coluna] = pd.to_numeric(df[coluna], errors='coerce')
    for coluna, convertidos, tentados in [('FG_%', 'CESTAS_CONVERTIDAS', 'CESTAS_TENTADAS'), ('C3_%', 'C3_CONVERTIDOS', 'C3_TENTADOS'), ('LL_%', 'LL_CONVERTIDOS', 'LL_TENTADOS')]:
        df[coluna] = df[convertidos] / df[tentados].where(df[tentados] > 0)
    df['DATA'] = pd.to_datetime(df['DATA'], format='mixed', errors='coerce')
    return df.dropna(subset=['DATA', 'ADVERSARIO']).sort_values('DATA', ascending=False).reset_index(drop=True)
