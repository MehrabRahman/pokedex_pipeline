"""Pokemon practice"""
import logging
logging.basicConfig(level=logging.WARN)
logger = logging.getLogger("pokemon_logger")

def load(source):
    """Goal is to load pokemon from a csv into a Datastructure and return all rows"""
    pokemon = {}
    with open(source, "r", encoding="utf-8") as file:
        for line in file.readlines():
            row = line.split(',')
            pokemon.update({row[0]:row})
    logger.info("Rows read: %d", len(pokemon))
    return pokemon

def find_by_id(pid, pokedex: dict):
    """Find Pokemon by ID"""
    pokemon = ""
    logger.info("PID = %s", pid)
    pokemon = pokedex.get(pid)
    return pokemon

if __name__ == "__main__":
    FILENAME = "pokemon.csv"
    data = load(FILENAME)
    print(find_by_id('700', data))
