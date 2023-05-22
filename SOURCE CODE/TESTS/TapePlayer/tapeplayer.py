# pyright: reportUndefinedVariable=false

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin
from micropython import const

# connect this pin directly to the EAR socket on the TS2068 or ZXSpectrum
EAR_PIN  = Pin(0, Pin.OUT, value=0)

# see https://worldofspectrum.org/faq/reference/48kreference.htm#TapeDataStructure
HDRBLOCKTYPE    = const(0)
HDRLEADERPULSES = const(8063)
DATLEADERPULSES = const(3223)

PIOEXTRACLK     = const(3)
LEADERPULSE     = const(2168 - PIOEXTRACLK)
SYNC1PULSE      = const(667  - PIOEXTRACLK)
SYNC2PULSE      = const(735  - PIOEXTRACLK)
ZEROPULSE       = const(855  - PIOEXTRACLK)
ONEPULSE        = const(1710 - PIOEXTRACLK)

PIO(0).remove_program()
PIO(1).remove_program()

# takes a sequence of alternating high and low pulse lengths from the FIFO
# and plays the sequence out on the SIDESET pin
@asm_pio(
    sideset_init=(PIO.OUT_LOW),
    in_shiftdir=PIO.SHIFT_LEFT,
    fifo_join=PIO.JOIN_TX
    )
def player():
    pull()                          # get the high pulse length
    mov(x, osr)
    label("high")
    jmp(x_dec, "high")  .side(1)    # ...then delay for the high pulse
    pull()                          # get the low pulse length
    mov(x, osr)
    label("low")
    jmp(x_dec, "low")   .side(0)    # ...then delay for the low pulse

# the player runs at the Spectrum clock frequency of 3.5MHz
# so each clock cycle is equivalent to a T-state
PLAYER = StateMachine(5, player, freq=3_500_000, sideset_base=EAR_PIN)
PLAYER.active(1)

def playleader(blocktype: int):
    pulses = HDRLEADERPULSES if blocktype==HDRBLOCKTYPE else DATLEADERPULSES
    for pulse in range(pulses):
        PLAYER.put(LEADERPULSE)

def playsync():
    PLAYER.put(SYNC1PULSE)
    PLAYER.put(SYNC2PULSE)

def playdata(filebytes: bytearray, datarange: range):
    bits = range(8)
    for datapos in datarange:
        data = filebytes[datapos]
        for bit in bits:
            pulse = ONEPULSE if data & 0x80 == 0x80 else ZEROPULSE
            PLAYER.put(pulse)
            PLAYER.put(pulse)
            data <<= 1

def playblock(filebytes: bytearray, blockcnt: int, blockpos: int):
    blockcnt += 1
    blocklen = filebytes[blockpos] + (256*filebytes[blockpos+1]) + 2
    blocktype = filebytes[blockpos + 2]

    blockstart = blockpos + 2
    blockend = blockpos + blocklen

    playleader(blocktype)
    playsync()
    playdata(filebytes, range(blockstart, blockend))

    print(f'Finished block #{blockcnt}')

    return (blockcnt, blockend)

def playfile(filename: str):
    with open(filename, "rb") as file:
        filebytes = bytearray(file.read())
    filelen = len(filebytes)
    fileblock = 0
    filepos = 0

    while filepos < filelen:
        fileblock, filepos = playblock(filebytes, fileblock, filepos)

    PLAYER.put(ZEROPULSE)

    while PLAYER.tx_fifo() != 0:
        pass

# playfile("small.tap")
# playfile("bigger.tap")
playfile("demo.tap")
