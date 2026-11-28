import pandas as pd
import pytest
from src.frequencia import consultar_frequencia, distribuicao_frequencia


@pytest.fixture
def df():
    return pd.DataFrame({'PONTOS': [10, 20, 20, 30, None, 0], 'MINUTOS': [10.5, 20.123, 20.124, 30, None, 0]})


@pytest.mark.parametrize('operador,valor,maximo,esperado', [('min', 20, None, 3), ('max', 20, None, 4), ('eq', 20, None, 2), ('range', 10, 20, 3), ('eq', 0, None, 1), ('min', 40, None, 0)])
def test_operadores(df, operador, valor, maximo, esperado):
    r = consultar_frequencia(df, 'PONTOS', operador, valor, maximo)
    assert r['total'] == 5 and r['ausentes'] == 1
    assert r['correspondentes'] == esperado
    assert r['percentual'] == pytest.approx(100 * esperado / 5)
    assert len(r['partidas']) == esperado


def test_distribuicao(df):
    d = distribuicao_frequencia(df, 'PONTOS')
    assert d['Jogos exatos'].tolist() == [1, 1, 2, 1]
    assert d['Jogos ≥ valor'].tolist() == [5, 4, 3, 1]
    assert d['Jogos ≤ valor'].tolist() == [1, 2, 4, 5]
    assert d['Frequência exata (%)'].sum() == pytest.approx(100)


def test_vazio(df):
    r = consultar_frequencia(df.iloc[0:0], 'PONTOS', 'min', 10)
    assert r['percentual'] is None and r['total'] == 0
    assert distribuicao_frequencia(df.iloc[0:0], 'PONTOS').empty


def test_decimais(df):
    assert consultar_frequencia(df, 'MINUTOS', 'eq', 20.12)['correspondentes'] == 2


def test_intervalo_invalido(df):
    with pytest.raises(ValueError):
        consultar_frequencia(df, 'PONTOS', 'range', 30, 10)


def test_filtro_previo(df):
    r = consultar_frequencia(df.head(2), 'PONTOS', 'min', 20)
    assert r['total'] == 2 and r['correspondentes'] == 1
