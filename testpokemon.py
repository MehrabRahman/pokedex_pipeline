import pokemon
def test_find_by_id():
    data = {'1': []}
    pokemon.find_by_id('1', data)

def test_e2e():
    test_data = pokemon.load("testdata.csv")
    pokemon.find_by_id('1', test_data)