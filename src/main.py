import json
import csv
import argparse
from datetime import date
from pathlib import Path
import logging


CLUB_HEADERS = [
    "Id do Clube",
    "Nome",
    "Campeonato",
    "Data de Fundação",
    "Cidade",
    "Estado",
    "País",
    "Estádio",
    "Presidente",
    "Apelido",
    "Cores"
]

PLAYER_HEADERS = [
    "Id do Clube",
    "Id do Jogador",
    "Nome",
    "Idade",
    "Gols",
    "Data de Estreia",
    "Posição",
    "Número da Camisa"
]

ALLOWED_CHAMPIONSHIPS = {"SERIE A", "SERIE B"}

def get_value(data, key):
    """
    Retorna o valor do campo.
    Campos ausentes ou com valor None viram string vazia.
    """
    
    value = data.get(key)
    if value is None:
        return ""
    return value

def format_date(value):
    """
    Converte uma data válida para yyyy-mm-dd

    Se o valor estiver ausente, for None ou não for uma data válida, retorna string vazia.
    """
    if value is None or value == "":
        return ""
    
    if not isinstance(value, str):
        return ""
    
    try:
        parsed_date = date.fromisoformat(value)
        return parsed_date.strftime("%Y-%m-%d")
    except ValueError:
        return ""
    
def format_colors(value):   
    """
    COnverte uma lista de cores para um único campo
    separador por |.
    
    Exemplo:
        ["preto", "branco"]
        vira:
        preto|branco

    Lista vazia, ausente ou None vira campo vazio.    
    """
    if not isinstance(value, list):
        return ""
    
    return "|".join(
        str(color)
        for color in value
        if color is not None
    )

def create_club_row(club):
    """
    Cria uma linha do clubs.csv a partir de um dicionário de clube.
    """
    return [
        get_value(club, "club_id"),
        get_value(club, "name"),
        get_value(club, "championship"),
        format_date(club.get("founding_date")),
        get_value(club, "city"),
        get_value(club, "state"),
        get_value(club, "country"),
        get_value(club, "stadium"),
        get_value(club, "president"),
        get_value(club, "nickname"),
        format_colors(club.get("colors")),
    ]

def create_player_row(club, player):
    """
    Cria uma linha do players.csv.
    """
    return [
        get_value(club, "club_id"),
        get_value(player, "player_id"),
        get_value(player, "name"),
        get_value(player, "age"),
        get_value(player, "goals"),
        format_date(player.get("debut_date")),
        get_value(player, "position"),
        get_value(player, "shirt_number"),
    ]

def process_file(input_path, output_dir):
    """
    Processa o arquivo JSON e gera os dois arquivos CSV.

    o arquivo de entrada é processado linha por linha para
    evitar carregar toda a base na memória.
    """

    output_dir.mkdir(parents=True, exist_ok=True)

    clubs_path = output_dir / "clubs.csv"
    players_path = output_dir / "players.csv"

    with (
        input_path.open("r", encoding="utf-8") as input_file,
        clubs_path.open("w", newline="", encoding="utf-8") as clubs_file,
        players_path.open("w", newline="", encoding="utf-8") as players_file
    ):
        clubs_writer = csv.writer(
            clubs_file,
            delimiter=",",
            quotechar='"',
            quoting=csv.QUOTE_MINIMAL,
            lineterminator="\n",
        )

        players_writer = csv.writer(
            players_file,
            delimiter=",",
            quotechar='"',
            quoting=csv.QUOTE_MINIMAL,
            lineterminator="\n",
        )

        # Cabeçalhos
        clubs_writer.writerow(CLUB_HEADERS)
        players_writer.writerow(PLAYER_HEADERS)

        # Processamento linha por linha
        for line_number, line in enumerate(input_file, start=1):

            # Ignora linhas completamente vazias
            if not line.strip():
                continue

            try:
                club = json.loads(line)
            except json.JSONDecodeError:
                logging.warning(
                    "Linha %d não é um JSON válido e foi ignorada.", line_number
                )  
                continue

            if not isinstance(club, dict):
                logging.warning(
                    "Linha %d não representaria um clube válido e foi ignorada.", line_number
                )
                continue

            championship = club.get("championship")
            if championship not in ALLOWED_CHAMPIONSHIPS:
                continue

            # CLUB
            clubs_writer.writerow(create_club_row(club))

            # PLAYERS
            players = club.get("players")
            
            if not isinstance(players, list):
                continue

            for player in players:
                if not isinstance(player, dict):
                    continue
                players_writer.writerow(create_player_row(club, player))

def main():

    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    parser = argparse.ArgumentParser(
        description=(
            "Processa um arquivo JSONL de clubes e gera"
            "clubs.csv e players.csv"
        )
    )                

    parser.add_argument(
        "input",
        type=Path,
        help="Caminho para o arquivo JSONL de entrada"
    )

    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Diretório de saída para os arquivos CSV (padrão: output)"
    )

    args = parser.parse_args()

    if not args.input.is_file():
        parser.error(
            f"Arquivo de entrada não encontrado: {args.input}"
        )

    process_file(
        input_path=args.input,
        output_dir=args.output_dir,
    )    

    print("Processamento concluído")
    print(f"Arquivo gerado: {args.output_dir / 'clubs.csv'}")
    print(f"Arquivo gerado: {args.output_dir / 'players.csv'}")

if __name__ == "__main__":
    main()