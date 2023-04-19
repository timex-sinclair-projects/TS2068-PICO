# pyright: reportUndefinedVariable=false

from rp2 import PIO, StateMachine, asm_pio
from machine import Pin

WRITE_PIN   = Pin(11, Pin.IN, Pin.PULL_UP)
READ_PIN    = Pin(12, Pin.IN, Pin.PULL_UP)
PORTSEL_PIN = Pin(14, Pin.IN, Pin.PULL_UP)

D0_PIN      = Pin(2,  Pin.IN, Pin.PULL_UP)
D1_PIN      = Pin(3,  Pin.IN, Pin.PULL_UP)
D2_PIN      = Pin(4,  Pin.IN, Pin.PULL_UP)
D3_PIN      = Pin(5,  Pin.IN, Pin.PULL_UP)
D4_PIN      = Pin(6,  Pin.IN, Pin.PULL_UP)
D5_PIN      = Pin(7,  Pin.IN, Pin.PULL_UP)
D6_PIN      = Pin(8,  Pin.IN, Pin.PULL_UP)
D7_PIN      = Pin(9,  Pin.IN, Pin.PULL_UP)
DATA_PINBASE = D0_PIN

PIO(0).remove_program()
PIO(1).remove_program()

@asm_pio(
    out_init=(PIO.OUT_LOW,) * 8,
    in_shiftdir=PIO.SHIFT_LEFT,
    out_shiftdir=PIO.SHIFT_RIGHT
    )
def port():
    PORTRD  = 12
    PORTSEL = 14

    label("start")
    mov(x, invert(null))                # set busy bit (high order bit) in x
    wait(1, gpio, PORTSEL)              # wait for end of read/write

    wrap_target()
    wait(0, gpio, PORTSEL)              # wait for start of read/write
    jmp(pin, "read")                    # if its a read

    label("write")                      # do write
    # this doesn't work for some reason
    # mov(y, invert(null))                # if we are busy ignore command
    # jmp(x_not_y, "command")
    # jmp("start")
    # label("command")
    in_(null, 32)       [4]             # flush isr
    in_(pins, 8)                        # get data from the port
    push()                              # and push to the queue
    jmp("start")

    label("read")                       # do read
    mov(osr, invert(null))              # set data direction to out
    out(pindirs, 8)
    pull(noblock)                       # pull data to send from the queue, or x if nothing on queue
    mov(x, osr)                         # store the status in x for when there is nothing to send
    mov(isr, null)                      # not sure why this is needed...but it is
    out(pins, 8)                        # put data onto the port
    wait(1, gpio, PORTRD)               # wait for end of read
    mov(osr, null)                      # set data direction to in
    out(pindirs, 8)
    wrap()

STATUS_MASK     = 0x80
COMMAND_MASK    = 0x80
DATA_MASK       = 0x3f

NULL_COMMAND    = 0x00
DOWNLOAD_COMMAND= 0x01
READ_DATA       = 0x3f

SUCCESS_STATUS  = 0x00
ERROR_STATUS    = 0x01

IDLE_STATE      = 0
COMMAND_STATE   = 1
DOWNLOAD_STATE  = 2

def writeport(data):
    PORT.put(data)
    while(PORT.tx_fifo() != 0):
        pass

def writestatus(status):
    writeport((status & DATA_MASK) | STATUS_MASK)

def writedatalow(data):
    writeport(data & 0x0f)

def writedatahigh(data):
    writeport((data >> 4) & 0x0f)

PORT = StateMachine(0, port, freq=125_000_000, in_base=DATA_PINBASE, out_base=DATA_PINBASE, jmp_pin=WRITE_PIN)
PORT.active(1)

state = IDLE_STATE
data_low = True

#download = [ 4, 3, 2, 1]
download = [ 42, 86, 99, 1]
downloadindex = -1

def setstate(newstate, status):
    global state
    writestatus(status)
    state = newstate

while True:
    print('waiting for requests')
    request = int(PORT.get())
    if bool(request & COMMAND_MASK):
        state = COMMAND_STATE
    print(f'state={state} request={request}')

    if (state == IDLE_STATE):
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    if (state == COMMAND_STATE):
        command = request & ~COMMAND_MASK
        print(f'got command {command}')
        if command == NULL_COMMAND:
            print('null command')
            setstate(IDLE_STATE, SUCCESS_STATUS)
            continue
        if command == DOWNLOAD_COMMAND:
            print('download command')
            downloadindex = 0
            data_low = True
            setstate(DOWNLOAD_STATE, SUCCESS_STATUS)
            continue
        print(f'unknown command={command}')
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    if (state == DOWNLOAD_STATE):
        if request == READ_DATA:
            if data_low:
                print('read download data')
                if downloadindex >= len(download):
                    print('read download finished')
                    setstate(IDLE_STATE, SUCCESS_STATUS)
                    continue
                data = download[downloadindex]
                downloadindex += 1
                data_low = False
                print(f'writing download data low nibble={data}')
                writedatalow(data)
            else:
                data_low = True
                print(f'writing download data high nibble={data}')
                writedatahigh(data)
            continue
        print(f'unexpected request={request}')
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    print(f'unknown state={state}')
    setstate(IDLE_STATE, ERROR_STATUS)

PORT.active(0)
