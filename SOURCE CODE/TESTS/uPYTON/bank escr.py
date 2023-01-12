import gc, utime, random

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin
# testing
# Wiring:
#     /EXROM:  GPIO0 
#     /RDROM:  GPIO1 
#     A14:     GPIO19 
#     /U10_E:  GPIO20
#     /BE:     GPIO21
#     /U10_OE: GPIO26

@asm_pio(
    set_init=(PIO.OUT_HIGH,) * 3,      # we define 3 consecutive set pins, starting from GPIO19: this corresponds to A14_B, /U10_E and /BE_L respectively
    sideset_init=PIO.OUT_HIGH,         # we also define a sideset, which later will be defined as GPIO26, which corresponds to /U10_OE
    in_shiftdir=PIO.SHIFT_LEFT,        # we shift the bits to the left, so first is the MSB
    )                                  # not defined here are two input pins, GPIO0 and 1. Read below to see how they work
def bypass():
    wrap_target()                      # this tells the ASM PIO to loop here when a wrap() macro is found. wrap() and wrap_target() don´t count in the 32 instructions limit
    set(pins, 7)         .side(1)      # and set all A14=0, /U10_E and /BE_L to 1. Also /U10_OE (side pin) is set to 1.
    wait (0, gpio, 13)   .side(1)      # now wait for /MREQ to go low . Side pin is still 1
    nop()                .side(1) [7]  # and wait for the data to stabilize on the buses
#     jmp (pin, "low")     .side(1)
#     set(pins, 5)         .side(0)    # uncomment these lines if you want to switch a cartridge in. If uncommented, cartridge swapping will prevent
#     jmp("esperar")       .side(0)    # all ROM switching. In this program both switching are mutually exclusive. Another routine takes care of that, don't worry
#     label("low")
    in_(pins, 2)         .side(1)      # examine status of GPIO 0 (/EXR_L) and 1 (/RDROM_L) by reading its value to the ISR
    mov(x, isr)          .side(1)      # we move ISR content to scratch register X to work with
    mov(isr, null)       .side(1)      # and free the ISR. This technique is explained by "Life with David" on The Pio Chronicles. See README on GitHub
    jmp(x_dec, "home")   .side(1)      # We first try to decrement X and if so, Jump to "home" further processing 
    set(pins, 1)         .side(0)      # If we couldn't jump, that means /EXR_L=/RDROM_L=0 and this is an EX-ROM access. We set /U10_E, /U10_OE, and /BE_L low
    jmp("esperar")       .side(0)      # and A14 high, thus enabling output from the Flahs. A14 address the second "block" of this page, where EX-ROM is expected to be
                                       # We finally exit by jumping to "esperar"
    label("home")                      # we now examine wheter this is a "home" access. If so, /EXR_L would be 1 and /RDROM_L would be 0, or 01 on the input bits
    jmp(x_dec, "nada")   .side(1)      # if we can decrement X, that means its value is greater than 0 and so no ROM access. We do nothing ("nada") and jump to the exit
    set(pins, 0)         .side(0)      # if we couldn't jump, means X=0 so its value before was 01. So this is a HOME ROM access. We now set all control bits to 0
    label("esperar")                   # and reached the end of the routine
    wait (1, gpio, 13)   .side(0)      # we wait for /MREQ to go high again, but still with /U10_OE low
    nop()                .side(1)      # now put side pin = /U10_OE high
    jmp("fin")                         # and jump to "fin" to loop againt and start all over
    label("nada")                      # we got here because no ROM access was detected. 
    wait (1, gpio, 13)   .side(1)      # so we wait for /MREQ to go high, but this time with /U10_OE still up
    label("fin")
    wrap()                             # now loop to wait for the beginning of a /MREQ cycle. And that´s it!
    
@asm_pio(
    sideset_init=(PIO.OUT_HIGH),       # the following two routines are explained in "prueba_escr.py" comments
    out_init=(PIO.OUT_LOW,) * 8, 
    out_shiftdir=PIO.SHIFT_RIGHT,
    autopull=True,
    pull_thresh=8,
    fifo_join=PIO.JOIN_TX
    ) 
def escribir():
    wait (0, gpio, 11)   .side(1)
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(1) [7]
    nop()                .side(0) [7]
    nop()                .side(0) [7]
    out(pins, 8)         .side(0)
    wait (1, gpio, 11)   .side(0)
    mov(pins, null)      .side(0)
        

@micropython.native
def cargar_blq(ldblq: int, ldpos: int, arr: bytearray, MQ: StateMachine):
    
    ldblq += 1
    ldlong = (arr[ldpos]) + (256*arr[ldpos+1]) + 2
    
    desde = ldpos+2
    hasta = ldpos + ldlong
    
    r = range(desde, hasta)
    escr = MQ.put
    
    for ldi in r:
        escr(arr[ldi])
        
    ldpos = ldpos + ldlong
    print("Finished loadinb block" + str(ldblq))
    
    while(MQ.tx_fifo() != 0):
        pass
    
    return(ldpos, ldblq)

ROM = StateMachine(0, bypass, freq=125_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(22),
                   set_base=Pin(19, Pin.OUT), sideset_base=Pin(26, Pin.OUT))

A15 = Pin(15, Pin.OUT, Pin.PULL_DOWN)  # start by defining A15..A19 as output lines, in high initial state    
A16 = Pin(16, Pin.OUT, Pin.PULL_DOWN)
A17 = Pin(17, Pin.OUT, Pin.PULL_DOWN)
A18 = Pin(18, Pin.OUT, Pin.PULL_DOWN)

A15.value(1)                           # you have to manually select which ROM to use, giving appropiate values to A15..A19
A16.value(0)                           # of course this can be controlled by a uPython program, but for testing purposes it's better this way
A17.value(0)                           # A18=0 means ROM images, A18=1 means cartridge images
A18.value(0)                           # remember to uncomment lines 23-26 for cartidge switching to work

ROM.active(1)


while True:                            # this endless loop is useful if you want to LOAD more than one TAP file

    archivo = open("Penetrator.tap")
    arr = bytearray(archivo.read())

    gc.collect()
    print(gc.mem_free())
    print(len(arr))

    ldblq = 0
    ldpos = 0

    print("Initialization finished")


    MQ = StateMachine(1, escribir, freq=100_000_000, out_base=Pin(2, Pin.OUT), sideset_base=Pin(12, Pin.OUT))
    MQ.active(1)

    while ldpos < len(arr):
        ldpos, ldblq = cargar_blq(ldblq, ldpos, arr, MQ)
        
       
    print("LOAD operation finished")

MQ.active(0)
ROM.active(0)
