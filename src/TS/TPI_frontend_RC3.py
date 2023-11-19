from gc import mem_free, collect
from machine import freq

from TS.TPI_backend_RC5 import TS2068_IO

freq(270_000_000)
print(freq())

while True:
    
    collect()
    # print("Free mem at start: " + str(mem_free()))
    
    TS2068_IO()


