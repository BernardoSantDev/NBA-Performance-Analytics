"""Coleta com fontes alternativas e cache separado por temporada."""
from datetime import datetime, timezone
from pathlib import Path
import re

import pandas as pd
import streamlit as st
from nba_api.stats.static import players
from nba_api.stats.endpoints import playergamelog

try:
    from .espn_loader import carregar_espn, normalizar_nome
except ImportError:
    from espn_loader import carregar_espn, normalizar_nome


class DadosIndisponiveis(RuntimeError):
    pass


def temporada_atual():
    hoje = datetime.now()
    ano = hoje.year if hoje.month >= 10 else hoje.year - 1
    return f'{ano}-{(ano + 1) % 100:02d}'


def buscar_player_id(nome_jogador):
    nome = normalizar_nome(nome_jogador)
    lista = players.get_players()
    exatos = [p for p in lista if normalizar_nome(p['full_name']) == nome]
    if len(exatos) == 1:
        return exatos[0]['id']
    parciais = [p for p in lista if nome and nome in normalizar_nome(p['full_name'])]
    return parciais[0]['id'] if len(parciais) == 1 else None


def _nba(player_id, season, tipo):
    fases = {'1': ['Regular Season'], '2': ['Playoffs'], '3': ['Regular Season', 'Playoffs']}
    quadros = [playergamelog.PlayerGameLog(player_id=player_id, season=season, season_type_all_star=fase, timeout=10).get_data_frames()[0] for fase in fases[tipo]]
    return pd.concat(quadros, ignore_index=True)


@st.cache_data(ttl=900, show_spinner=False)
def _carregar(player_id, nome, season, tipo, estatistica):
    pasta = Path(__file__).resolve().parent.parent / 'data' / 'cache'
    arquivo = pasta / f'cache_{player_id}_{season}_{tipo}.csv'
    erros = []
    candidato = None
    # ESPN primeiro para não aguardar a NBA API em toda consulta na nuvem.
    for fonte, fetch in [('ESPN', lambda: carregar_espn(nome, season, tipo)), ('NBA API', lambda: _nba(player_id, season, tipo))]:
        try:
            df = fetch()
            if df.empty:
                # Confirma ausência de jogos com a outra fonte, se possível.
                if candidato is None:
                    candidato = (df, fonte)
                continue
            if not {'GAME_DATE', 'MATCHUP', 'PTS', 'MIN'}.issubset(df.columns):
                raise ValueError('Histórico sem colunas obrigatórias')
            df = df.copy()
            df['FONTE'] = fonte
            df['COLETADO_EM'] = datetime.now(timezone.utc).isoformat()
            if estatistica and (estatistica not in df or df[estatistica].isna().any()):
                if candidato is None or candidato[0].empty:
                    candidato = (df, fonte)
                continue
            try:
                pasta.mkdir(parents=True, exist_ok=True)
                # Mantém um cache independente por fonte.
                destino = arquivo.with_name(f'{arquivo.stem}_{fonte.replace(" ", "_")}.csv')
                df.to_csv(destino, index=False)
            except (OSError, pd.errors.ParserError):
                pass  # Falha de cache não impede a análise de dados válidos.
            return df, fonte, False
        except Exception as erro:
            erros.append(f'{fonte}: {erro}')
    caches = sorted(pasta.glob(f'{arquivo.stem}_*.csv'), key=lambda p: p.stat().st_mtime, reverse=True)
    for cache in caches:
        try:
            df = pd.read_csv(cache)
            if not df.empty and {'GAME_DATE', 'MATCHUP', 'PTS', 'MIN'}.issubset(df.columns) and (not estatistica or (estatistica in df and df[estatistica].notna().all())):
                fonte = str(df['FONTE'].iloc[0]) if 'FONTE' in df else 'desconhecida'
                return df, fonte, True
        except (OSError, ValueError, pd.errors.ParserError):
            continue
    if candidato is not None and (not candidato[0].empty or not erros):
        return candidato[0], candidato[1], False
    raise DadosIndisponiveis('Não foi possível consultar as fontes e não há cache desta temporada. ' + ' | '.join(erros))


def carregar_dados_jogador(nome_jogador, tipo_temporada, estatistica=None, temporada=None):
    if tipo_temporada not in ('1', '2', '3'):
        raise ValueError('Tipo de temporada inválido')
    player_id = buscar_player_id(nome_jogador)
    if player_id is None:
        return None
    # Usa o nome completo para pesquisar na ESPN, inclusive consultas parciais únicas.
    nome = next(p['full_name'] for p in players.get_players() if p['id'] == player_id)
    temporada = temporada or temporada_atual()
    if not re.fullmatch(r"\d{4}-\d{2}", temporada) or (int(temporada[:4]) + 1) % 100 != int(temporada[-2:]):
        raise ValueError("Temporada inválida; use AAAA-AA, por exemplo 2025-26.")
    df, fonte, cache = _carregar(player_id, nome, temporada, tipo_temporada, estatistica)
    df.attrs.update(fonte=fonte, cache=cache, temporada=temporada, jogador=nome)
    return df
