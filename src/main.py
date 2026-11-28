"""Consulta básica no terminal: python -m src.main."""
from src.data_loader import carregar_dados_jogador, DadosIndisponiveis
from src.cleaning import limpar_dados
from src.analytics import resumo, ESTATISTICAS


def main():
    nome = input('Nome completo do jogador: ').strip()
    temporada = input('Temporada (ex. 2025-26, Enter para atual): ').strip() or None
    coluna = input('Indicador (PONTOS, REBOTES, ASSISTENCIAS, PRA): ').strip().upper()
    if coluna not in ESTATISTICAS:
        print('Indicador inválido.')
        return
    try:
        bruto = carregar_dados_jogador(nome, '1', temporada=temporada)
        if bruto is None or bruto.empty:
            print('Nenhum histórico encontrado.')
            return
        print(f"Fonte: {bruto.attrs.get('fonte')} | Temporada: {bruto.attrs.get('temporada')}")
        if bruto.attrs.get('cache'):
            print('Atenção: dados em cache.')
        print(resumo(limpar_dados(bruto), coluna))
    except (DadosIndisponiveis, ValueError) as erro:
        print(f'Falha de coleta: {erro}')


if __name__ == '__main__':
    main()
