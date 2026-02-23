"""Pokemon practice"""
def load(source):
    """Goal is to load pokemon from a csv into a Datastructure and return all rows"""
    pokemon = {}
    with open(source, "r", encoding="utf-8") as file:
        for line in file.readlines():
            row = line.split(',')
            #print(row)
            pokemon.update({row[0]:row})
    return pokemon

def find_by_id(pid, pokedex: dict):
    """Find Pokemon by ID"""
    pokemon = ""
    pokemon = pokedex.get(pid)
    return pokemon

if __name__ == "__main__":
    FILENAME = "pokemon.csv"
    data = load(FILENAME)
    print(find_by_id('700', data))
