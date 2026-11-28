"""Consultas descritivas de frequência, independentes da interface."""
import math
import pandas as pd

OPERADORES = {
    'min': 'Pelo menos (≥)', 'eq': 'Exatamente (=)',
    'max': 'No máximo (≤)', 'range': 'Entre dois valores (inclusive)',
}


def consultar_frequencia(df, coluna, operador, valor, maximo=None):
    """Conta partidas válidas; ausências nunca entram no denominador.

    Valores são arredondados a duas casas antes da comparação, de acordo
    com a precisão apresentada no dashboard. Os limites são inclusivos.
    """
    if operador not in OPERADORES:
        raise ValueError('Operador inválido.')
    if not math.isfinite(valor):
        raise ValueError('Informe um valor finito.')
    if operador == 'range' and (maximo is None or not math.isfinite(maximo) or maximo < valor):
        raise ValueError('O limite máximo deve ser maior ou igual ao mínimo.')
    serie = pd.to_numeric(df[coluna], errors='coerce')
    validos = df.loc[serie.notna() & ~serie.isin([float('inf'), float('-inf')])].copy()
    validos[coluna] = serie.loc[validos.index].round(2)
    valor = round(valor, 2)
    s = validos[coluna]
    if operador == 'min':
        mascara = s.ge(valor)
    elif operador == 'max':
        mascara = s.le(valor)
    elif operador == 'eq':
        mascara = s.eq(valor)
    else:
        mascara = s.between(valor, round(maximo, 2), inclusive='both')
    validos['CORRESPONDE'] = mascara
    partidas = validos.loc[mascara].copy()
    total = len(validos)
    return {
        'total': total, 'correspondentes': len(partidas),
        'ausentes': len(df) - total,
        'percentual': 100 * len(partidas) / total if total else None,
        'partidas': partidas, 'historico': validos,
    }


def distribuicao_frequencia(df, coluna):
    """Tabela por valor observado, com frequência exata e acumulada."""
    s = pd.to_numeric(df[coluna], errors='coerce').replace([float('inf'), float('-inf')], float('nan')).dropna().round(2)
    contagem = s.value_counts().sort_index()
    total = len(s)
    tabela = pd.DataFrame({'Valor': contagem.index, 'Jogos exatos': contagem.values})
    tabela['Jogos ≥ valor'] = tabela['Jogos exatos'][::-1].cumsum()[::-1]
    tabela['Jogos ≤ valor'] = tabela['Jogos exatos'].cumsum()
    tabela['Frequência exata (%)'] = 100 * tabela['Jogos exatos'] / total if total else pd.Series(dtype=float)
    return tabela.reset_index(drop=True)
