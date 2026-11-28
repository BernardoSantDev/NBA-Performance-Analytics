"""Padronização dos registros de partidas sem substituir ausências por zero."""
import pandas as pd

MAPA_ESTATISTICAS = {
    'MIN': 'MINUTOS', 'FGM': 'CESTAS_CONVERTIDAS', 'FGA': 'CESTAS_TENTADAS',
    'FG3M': 'C3_CONVERTIDOS', 'FG3A': 'C3_TENTADOS', 'FTM': 'LL_CONVERTIDOS',
    'FTA': 'LL_TENTADOS', 'OREB': 'REBOTES_OFENSIVOS', 'DREB': 'REBOTES_DEFENSIVOS',
    'REB': 'REBOTES', 'AST': 'ASSISTENCIAS', 'STL': 'ROUBOS', 'BLK': 'TOCOS',
    'TOV': 'TURNOVERS', 'PTS': 'PONTOS', 'PLUS_MINUS': 'PLUS_MINUS',
}


def limpar_dados(df):
    """Retorna uma cópia ordenada por data, com tipos e contexto padronizados."""
    df = df.rename(columns={**MAPA_ESTATISTICAS, 'GAME_DATE': 'DATA',
                            'MATCHUP': 'CONFRONTO', 'WL': 'RESULTADO'}).copy()
    df['CONFRONTO'] = df['CONFRONTO'].astype('string')
    df['ADVERSARIO'] = df['CONFRONTO'].str.extract(r'([A-Z]{2,4})\s*$')[0]
    df['MANDO'] = 'Desconhecido'
    df.loc[df['CONFRONTO'].str.contains(r'\s@\s', na=False), 'MANDO'] = 'Fora'
    df.loc[df['CONFRONTO'].str.contains(r'\svs\.?\s', case=False, na=False), 'MANDO'] = 'Casa'
    resultado = df.get('RESULTADO', pd.Series(index=df.index, dtype='string')).astype('string').str.upper()
    df['RESULTADO'] = resultado.map({'W': 'Vitória', 'L': 'Derrota', 'WIN': 'Vitória', 'LOSS': 'Derrota'}).fillna('Desconhecido')
    for coluna in MAPA_ESTATISTICAS.values():
        df[coluna] = pd.to_numeric(df.get(coluna, pd.Series(index=df.index, dtype=float)), errors='coerce')
        if coluna != 'PLUS_MINUS':
            df[coluna] = df[coluna].where(df[coluna] >= 0)
    df['DATA'] = pd.to_datetime(df['DATA'], format='mixed', errors='coerce')
    df = df.dropna(subset=['DATA', 'ADVERSARIO'])
    # Remove duplicatas apenas quando há identificador de partida válido.
    if 'GAME_ID' in df:
        df = df.loc[~(df['GAME_ID'].notna() & df['GAME_ID'].duplicated())]
    df['PRA'] = df[['PONTOS', 'REBOTES', 'ASSISTENCIAS']].sum(axis=1, min_count=3)
    for nome, acertos, tentativas in [('FG_%', 'CESTAS_CONVERTIDAS', 'CESTAS_TENTADAS'), ('C3_%', 'C3_CONVERTIDOS', 'C3_TENTADOS'), ('LL_%', 'LL_CONVERTIDOS', 'LL_TENTADOS')]:
        df[nome] = 100 * df[acertos] / df[tentativas].where(df[tentativas] > 0)
    df['EFG_%'] = 100 * (df['CESTAS_CONVERTIDAS'] + 0.5 * df['C3_CONVERTIDOS']) / df['CESTAS_TENTADAS'].where(df['CESTAS_TENTADAS'] > 0)
    denominador = 2 * (df['CESTAS_TENTADAS'] + 0.44 * df['LL_TENTADOS'])
    df['TS_%'] = 100 * df['PONTOS'] / denominador.where(denominador > 0)
    return df.sort_values('DATA', ascending=False).reset_index(drop=True)
