# This sample program will transfer data FROM the TS TO the RPI, and save it to the file "salida.dat" for future examination
# A BASIC or ML program on the TS side should send a specified amount of data (in the example 250 bytes, but can be modified) by sending OUT $0E, data

import gc                            # We need this library to use gc()

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

# We now define our StateMachine. GPIO 2 to 9 correspond to D0..D7 configured as input pins, as we're receiving data; side pin is GPIO12 
# which is connected to /U6_EN. Also uses GPIO10 which is /+R_L or the READ signal. 

@asm_pio(
    sideset_init=(PIO.OUT_HIGH),      # initialise the sideset pin as output in HIGH state
    in_shiftdir=PIO.SHIFT_LEFT,       # we will shift the ISR (Input Shift Register) moving data to the left, so preserving first as MSB
    autopush=True,                    # will autopush data from the input pins onto the ISR once the predefined thresold is reached, which we set to ...
    push_thresh=8,                    # ... 8 bits
    fifo_join=PIO.JOIN_RX             # finally, we define to join the two FIFOs (RX and TX) to form a single, 8 words, 32 bits per word queue. 
    )                                 # By default each FIFO queue is 4 words long
def leer():
    wait (0, gpio, 10)   .side(1)     # our PIO ASM program starts waiting for /+R_L line to go down
    nop()                .side(1) [7] # when low, we wait some time for the buses to settle down and data to be available 
    nop()                .side(1) [7] # ... still waiting....notice the [7]. This tells the Pico to wait for 7 more instructions. It is equivalent
    nop()                .side(1) [7] # to writing 7 nop() instructions....remember each ASM PIO can only have 32 instructions. label() and other macros don´t count
    nop()                .side(0) [7] # Now we pull /U6_EN low to enable the bus driver IC....
    nop()                .side(0) [7] #....wait some more for bus stabilization...remember...Z80 is 3.58Mhz and SM is working at 100Mhz....
    in_(pins, 8)         .side(1) [7] # now we fetch the data from the D0..D7 pins and store it on the ISR
    wait (1, gpio, 10)   .side(1)     # We wait until /+R_L line go up again ....
    mov(pins, null)      .side(1)     # ....and set the output pins to 0, waiting for the next byte.


@micropython.native
def leer(arr, RD):                    # This is the function that reads the array of bytes from the TS. It is called as function to optimize for speed
    for i in range(250):              # The "@micropython.native" decorator is also there for the same purpose. Please check https://www.youtube.com/watch?v=hHec4qL00x0 for further references
        arr[i] = RD.get()             # The rest of the routine is pretty straightforward. We pass an empty array and a SM called RD that gets the job done, and return a filled array
#             print(arr[i]))          # If uncommented, this will print every received byte. Use only in BASIC, in ML the performance penalty will be too high
        return arr

archivo = open("salida.dat", "wb")

RD = StateMachine(0, leer, freq=100_000_000, in_base=Pin(2, Pin.IN), sideset_base=Pin(12, Pin.OUT)) # Initialise the SM with the corresponding GPIOs and speed
RD.active(1)                           # Start the machine

arr = bytearray(250)                   # Of course, you can change this amount of bytes received. Change it in the leer() function too, :)
gc.collect()                           # It is important to perform garbage collection on the RPi side prior to running the routine
                                       # Even more important if more data is to be transferred. Otherwise the garbage collection could happen 
                                       # in the middle of the data transfer and corrupt our received data!

arr = leer(arr, RD)                    # Get the bytes

RD.active(0)                           # Stop the machine

for i in range(250):
    print(arr[i])

archivo.write(arr)
archivo.close()                        # Now you can examine "salida.dat" to check if the data is correct
