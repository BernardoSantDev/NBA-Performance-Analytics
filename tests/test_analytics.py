import pandas as pd
import pytest
from src.cleaning import limpar_dados
from src.analytics import resumo, por_36, eficiencia, evolucao, comparar, minutos


@pytest.fixture
def df():
    return limpar_dados(pd.DataFrame({'GAME_ID': ['1','2','3','3'], 'GAME_DATE': ['2026-01-01','2026-01-02','2026-01-03','2026-01-03'], 'MATCHUP': ['PHI vs. BOS','PHI @ NYK','PHI ? MIA','PHI ? MIA'], 'WL': ['W','L','W','W'], 'MIN': [30, 36, 0, 0], 'PTS': [20, 30, 0, 0], 'REB': [5, 6, None, None], 'AST': [5, 4, 0, 0], 'FGM': [8,10,0,0], 'FGA': [16,20,0,0], 'FG3M': [2,4,0,0], 'FG3A': [5,8,0,0], 'FTM': [2,6,0,0], 'FTA': [2,6,0,0]}))


def test_limpeza(df):
    assert len(df) == 3
    assert df['MANDO'].tolist() == ['Desconhecido','Fora','Casa']
    assert pd.isna(df.iloc[0]['PRA'])
    assert df.iloc[1]['PRA'] == 40
    assert pd.isna(df.iloc[0]['FG_%'])


def test_resumo(df):
    assert resumo(df,'PONTOS')['Média'] == pytest.approx(50/3)
    assert resumo(df,'PONTOS')['Mediana'] == 20
    assert resumo(df,'PLUS_MINUS')['Jogos válidos'] == 0
    assert pd.isna(resumo(df.head(1),'PONTOS')['Desvio padrão'])


def test_normalizacao(df):
    assert por_36(df,'PONTOS') == pytest.approx(36*50/66)
    assert eficiencia(df)['FG%'][0] == 50
    assert eficiencia(df)['TS%'][0] == pytest.approx(100*50/(2*(36+.44*8)))


def test_evolucao(df):
    assert evolucao(df,'PONTOS',2)['Média móvel'].iloc[-1] == 15
    assert pd.isna(evolucao(df,'PONTOS',2)['Média móvel'].iloc[0])


def test_comparacao(df):
    assert len(comparar(df,df,['A','B'],['PONTOS','PRA'])) == 4
    assert minutos(df,'PONTOS')['Jogos'].sum() == 3
