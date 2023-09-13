import io
import sys
from bloques_tzx import *
from struct import pack

MAJOR = 1
MINOR = 20

blq_datos = ('10', '11', '14')
blq_validos = ('12', '13', '15', '16', '17', '20', '21', '23', '24', '26', '28', '2A', '2b', '30', '31', '32', '33', '34', '35', '40', '5A')
blq_omitidos = ('22', '25', '27')

nro_blq = 0

with open("Soccer.tap", "wb") as arch_salida:
    with open("Soccer.tzx", 'rb') as arch_entr:

        encab = arch_entr.read(10)
        if encab[0:7].decode('ascii') != 'ZXTape!' or encab[7] != 0x1A: 
            print("No es un archivo TZX")
            quit()

        else:
            print("Archivo TZX válido")
            print('Versión mayor %d  menor %d' %(encab[8], (encab[9])))

        while nro_blq < 100:
            tipo_blq = arch_entr.read(1).hex()
            if not tipo_blq:
                break

            print("Tipo bloque: %s" % tipo_blq)

            nro_blq += 1

            if tipo_blq in blq_datos:
                bytes = leer[tipo_blq](arch_entr)
                buf = arch_entr.read(bytes)
                arch_salida.write(pack('<H', len(buf)))
                arch_salida.write(buf)
                print("Bloque nro %d con datos válidos; convertido. %d bytes leídos" % (nro_blq, bytes))
                continue

            elif tipo_blq in blq_validos:
                bytes = leer[tipo_blq](arch_entr)
                arch_entr.read(bytes)
                print("Bloque nro %d con datos informativos válidos. %d bytes ignorados exitosamente" % (nro_blq, bytes))
                continue

            else:
                print("ERROR FATAL!!! Bloque nro %d no soportado" % nro_blq)
                continue

        arch_salida.close
        print("Archivo procesado correctamente. %d bloques en total" % nro_blq)

