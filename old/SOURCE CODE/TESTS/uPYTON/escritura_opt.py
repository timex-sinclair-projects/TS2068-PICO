import gc

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

@asm_pio(
    sideset_init=(PIO.OUT_HIGH),
    out_init=(PIO.OUT_LOW,) * 8, 
    out_shiftdir=PIO.SHIFT_RIGHT,
    autopull=True,
    pull_thresh=8,
    fifo_join=PIO.JOIN_TX
    ) 
def escribir():
    wait (0, gpio, 11)   .side(1)     # This is pretty much the same routine as in prueba_esc
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(0) [7]
    nop()                .side(0) [7]
    out(pins, 8)         .side(0)
    wait (1, gpio, 11)   .side(0)
    mov(pins, null)      .side(0)
    
@asm_pio(
    sideset_init=(PIO.OUT_HIGH),
    in_shiftdir=PIO.SHIFT_LEFT,
    autopush=True,
    push_thresh=8,
    fifo_join=PIO.JOIN_RX
    )
def leer():
    wait (0, gpio, 10)   .side(1)       # This is only here if you need to send something from the TS to the RPi for testing. Not used in the LOAD command
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(0) [7]
    nop()                .side(0) [7]
    in_(pins, 8)         .side(1) [7]
    wait (1, gpio, 10)

@micropython.native                     # Again, this routine is optimized for speed. Should not need the 4 null iterations on the LD_BYTES ROM routine anymore
def cargar_blq(ldblq: int, ldpos: int, arr: bytearray, MQ: StateMachine):
    
    ldblq += 1                          # We start by increasing the current block number
    ldlong = (arr[ldpos]) + (256*arr[ldpos+1]) + 2 # And defining the amount of data in the block to be loaded
    
    desde = ldpos+2                     # Starting position of load; two positions from the header length
    hasta = ldpos + ldlong              # Where to stop.
    
    r = range(desde, hasta)             # again, this is an optimization for speed in uPython
    escr = MQ.put                       # All this initializations should happen while we are at the 256-times loop at the beginning of LD_BYTES
    
    for ldi in r:                       # this part will consume most of the time, so should be as short and simple as possible
        escr(arr[ldi])
        
    ldpos = ldpos + ldlong
    print("Fin carga bloque " + str(ldblq)) # We finished LOADing the block and return the parameters to the calling module in the main
    
    while(MQ.tx_fifo() != 0):           # This one cost me BLOOD, SWEAT and TEARS! There was still data on the TX Fifo waiting to be sent when the routine ended
        pass                            # Without this pause, that data would be lost. Figuring out this one took me almost a week!
    
    return(ldpos, ldblq)

archivo = open("Archivos/Penetrator.tap")
arr = bytearray(archivo.read())

gc.collect()
print(gc.mem_free())
print(len(arr))

ldblq = 0
ldpos = 0

print("Initialization finished")
        
MQ = StateMachine(1, escribir, freq=100_000_000, out_base=Pin(2, Pin.OUT), sideset_base=Pin(12, Pin.OUT))
MQ.active(1)

# while True:

while ldpos < len(arr):
    ldpos, ldblq = cargar_blq(ldblq, ldpos, arr, MQ)
    
print("LOAD operation finished")

ldpos = 0
ldlong = 0
ldblq = 0