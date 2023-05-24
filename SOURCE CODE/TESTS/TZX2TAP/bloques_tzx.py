
# convertibles: 10, 11, 14
# leibles: 12, 13, 15, 16, 17, 20, 21, 23, 24, 26, 28, 2A, 2b, 30-35, 40, 5A
# no implementados (error): 18, 19, 4B
# ignorar: 22, 25, 27

import io
from struct import unpack

def blq10(arch):
    datos = arch.read(0x4)
    long = unpack('<H', datos[0x02:0x04])[0]
    return(long)

def blq11(arch):
    datos = arch.read(0x12)
    long = unpack('<BBB', datos[0x0F:0x12])
    long = long[2] << 16 | long[1] << 8 | long[0]
    return(long)

def blq12(arch):
    return (4) 

def blq13(arch):
    datos = arch.read(0x1)
    long = unpack('<B', datos)[0]
    return (long * 2)

def blq14(arch):
    datos = arch.read(0x10)
    long = unpack('<BBB', datos[0x07:0x0A])
    long = long[2] << 16 | long[1] << 8 | long[0]
    return(long)

def blq15(arch):
    datos = arch.read(0x08)
    long = unpack('<BBB', datos[0x05:0x08])
    long = long[2] << 16 | long[1] << 8 | long[0]
    return long

def blq16(arch):
    datos = arch.read(0x4)
    long = unpack('<L', datos)[0]
    return (long - 4)

def blq17(arch):
    datos = arch.read(0x4)
    long = unpack('<L', datos)[0]
    return (long - 4)

def blq20(arch):
    return (2)

def blq21(arch):
    datos = arch.read(0x1)
    long = unpack('<B', datos)[0]
    return (long)

def blq23(arch):
    return(2)

def blq24(arch):
    return(2)

def blq26(arch):
    datos = arch.read(0x2)
    long = unpack('<H', datos)[0]
    return(long * 2)

def blq28(arch):
    datos = arch.read(0x2)
    long = unpack('<H', datos)[0]
    return(long)

def blq2A(arch):
    return (4)

def blq2B(arch):
    return (5)

def blq30(arch):
    datos = arch.read(0x1)
    long = unpack('<B', datos)[0]
    return(long)

def blq31(arch):
    datos = arch.read(0x2)
    long = unpack('<xB', datos)[0]
    return(long)

def blq32(arch):

    datos = arch.read(0x2)
    long = unpack('<H', datos)[0]
    return(long)

def blq33(arch):
    datos = arch.read(0x1)
    long = unpack('<B', datos)[0]
    return(long * 3)

def blq34(arch):
    return (8)

def blq35(arch):
    datos = arch.read(0x14)
    long = unpack('<L', datos[0x10:0x14])[0]
    return(long)

def blq40(arch):
    datos = arch.read(0x4)
    long = unpack('<BBB', datos[0x01:0x04])
    long = long[2] << 16 | long[1] << 8 | long[0]
    return(long)

def blq5A(arch):
    return (9)


leer = {
    '10': blq10,
    '11': blq11,
    '12': blq12,
    '13': blq13,
    '14': blq14,
    '15': blq15,
    '16': blq16,
    '17': blq17,
    '20': blq20,
    '21': blq21,
    '23': blq23,
    '24': blq24,
    '26': blq26,
    '28': blq28,
    '2A': blq2A,
    '2B': blq2B,
    '30': blq30,
    '31': blq31,
    '32': blq32,
    '33': blq33,
    '34': blq34,
    '35': blq35,
    '40': blq40,
    '5A': blq5A,
}
