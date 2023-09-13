from random import choice
from bloques_tzx import bloque10, bloque11

lista = (bloque10, bloque11)

for i in range(100):

    print(choice(lista)())
    # func()
    