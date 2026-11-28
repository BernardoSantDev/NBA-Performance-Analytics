"""Adaptador ESPN: converte o histórico para as colunas da NBA API."""
import re
import unicodedata

import pandas as pd
import requests


def normalizar_nome(nome):
    return ' '.join(unicodedata.normalize('NFKD', nome).encode('ascii', 'ignore').decode().casefold().split())


def _json(url, **params):
    resposta = requests.get(url, params=params, timeout=(5, 10), headers={'Accept': 'application/json', 'User-Agent': 'NBAAnalytics/1.0'})
    resposta.raise_for_status()
    return resposta.json()


def buscar_espn_id(nome):
    # Os identificadores da ESPN e da NBA são diferentes.
    erros = []
    for host in ('site.web.api.espn.com', 'site.api.espn.com'):
        try:
            dados = _json(f'https://{host}/apis/search/v2', query=nome, limit=20)
            if not isinstance(dados.get('results'), list):
                raise ValueError('Formato inesperado da busca ESPN')
            for grupo in dados['results']:
                if grupo.get('type') not in ('player', 'athlete'):
                    continue
                for item in grupo.get('contents', []):
                    uid = str(item.get('uid', ''))
                    match = re.search(r'(?:^|~)a:(\d+)(?:~|$)', uid)
                    nomes = [item.get(k) for k in ('displayName', 'fullName', 'name', 'title')]
                    if match and 'l:46~' in uid and any(isinstance(n, str) and normalizar_nome(n) == normalizar_nome(nome) for n in nomes):
                        return match.group(1)
        except (requests.RequestException, ValueError, TypeError) as erro:
            erros.append(str(erro))
    # Não escolhe automaticamente outro atleta com nome parecido.
    raise ValueError('ESPN não confirmou o identificador do jogador' + (': ' + erros[-1] if erros else ''))


COLUNAS = ['GAME_ID', 'GAME_DATE', 'MATCHUP', 'WL', 'MIN', 'FGM', 'FGA', 'FG3M', 'FG3A', 'FTM', 'FTA', 'OREB', 'DREB', 'REB', 'AST', 'STL', 'BLK', 'TOV', 'PTS', 'PLUS_MINUS']
SIGLAS = {'GS': 'GSW', 'NY': 'NYK', 'NO': 'NOP', 'SA': 'SAS', 'UTAH': 'UTA', 'WSH': 'WAS', 'PHO': 'PHX', 'BKN': 'BKN', 'BRK': 'BKN'}


def _sigla(time):
    abreviacao = str((time or {}).get('abbreviation', '')).upper()
    return SIGLAS.get(abreviacao, abreviacao)


def _numero(valor):
    if isinstance(valor, str) and ':' in valor:
        minutos, segundos = valor.split(':', 1)
        return int(minutos) + int(segundos) / 60
    return pd.to_numeric(valor, errors='coerce')


def _arremessos(valor):
    partes = str(valor).split('-')
    return tuple(_numero(v) for v in partes) if len(partes) == 2 else (float('nan'), float('nan'))


def converter_gamelog(dados, tipo_temporada):
    # Os eventos contêm metadados; as estatísticas estão em seasonTypes.
    eventos = dados.get('events')
    fases = dados.get('seasonTypes')
    labels = dados.get('labels')
    if not isinstance(eventos, dict) or not isinstance(fases, list) or not isinstance(labels, list):
        raise ValueError('Formato de histórico ESPN não reconhecido')
    registros = []
    for fase in fases:
        nome = str(fase.get('displayName', '')).lower()
        if 'regular season' in nome:
            tipo = '1'
        elif 'postseason' in nome or 'playoff' in nome:
            tipo = '2'
        else:
            continue
        if tipo_temporada not in (tipo, '3'):
            continue
        for categoria in fase.get('categories', []):
            if 'play-in' in str(categoria.get('displayName', '')).lower():
                continue
            for jogo in categoria.get('events', []):
                valores = jogo.get('stats', [])
                if not valores:
                    continue
                if len(valores) != len(labels):
                    raise ValueError('Colunas ESPN incompatíveis com as estatísticas')
                stats = dict(zip(labels, valores))
                id_jogo = str(jogo['eventId'])
                evento = eventos.get(id_jogo, {})
                adversario = _sigla(evento.get('opponent'))
                if not adversario or not evento.get('gameDate'):
                    raise ValueError('Metadados ESPN incompletos')
                # Preserva a data local do jogo, inclusive partidas noturnas.
                data_bruta = str(evento['gameDate'])
                data = (pd.to_datetime(data_bruta).strftime('%Y-%m-%d') if len(data_bruta) == 10 else pd.to_datetime(data_bruta, utc=True).tz_convert('America/New_York').strftime('%Y-%m-%d'))
                minutos = _numero(stats.get('MIN'))
                pontos = _numero(stats.get('PTS'))
                if pd.isna(minutos) or pd.isna(pontos):
                    continue  # Não participou ou não há estatística válida.
                time = _sigla(evento.get('team'))
                local = {'at': '@', 'vs': 'vs.', 'vs.': 'vs.'}.get(str(evento.get('atVs', '')).lower(), '?')
                linha = {'GAME_ID': id_jogo, 'GAME_DATE': data, 'MATCHUP': f'{time} {local} {adversario}', 'WL': evento.get('gameResult'), 'MIN': minutos, 'PTS': pontos}
                for destino, alternativas in {'OREB': ('OREB', 'OR'), 'DREB': ('DREB', 'DR'), 'REB': ('REB',), 'AST': ('AST',), 'STL': ('STL',), 'BLK': ('BLK',), 'TOV': ('TO', 'TOV'), 'PLUS_MINUS': ('+/-', 'PLUS_MINUS')}.items():
                    linha[destino] = _numero(next((stats[k] for k in alternativas if k in stats), None))
                for rotulos, convertido, tentado in [(('FG',), 'FGM', 'FGA'), (('3PT', '3P'), 'FG3M', 'FG3A'), (('FT',), 'FTM', 'FTA')]:
                    linha[convertido], linha[tentado] = _arremessos(next((stats[k] for k in rotulos if k in stats), None))
                registros.append(linha)
    return pd.DataFrame(registros, columns=COLUNAS).drop_duplicates('GAME_ID')


def carregar_espn(nome, temporada, tipo_temporada):
    espn_id = buscar_espn_id(nome)
    ano_final = int(temporada.split('-')[0]) + 1
    url = f'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{espn_id}/gamelog'
    dados = _json(url, season=ano_final)
    # Confere a temporada quando o nome da fase informa o ano.
    for fase in dados.get('seasonTypes', []):
        ano = re.search(r'(\d{4})[-–](\d{2,4})', str(fase.get('displayName', '')))
        if ano and int(ano.group(1)) != ano_final - 1:
            raise ValueError('ESPN retornou uma temporada diferente da solicitada')
    return converter_gamelog(dados, tipo_temporada)
