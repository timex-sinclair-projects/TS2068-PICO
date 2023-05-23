# pyright: reportUndefinedVariable=false

import time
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

# see http://k1.spdns.de/Develop/Projects/zasm/Info/TZX%20format.html
STANDARDSPEEDDATABLOCK      =   const(0x10)
TURBOSPEEDDATABLOCK         =   const(0x11)
PURETONE                    =   const(0x12)
PULSESEQUENCE               =   const(0x13)
PUREDATABLOCK               =   const(0x14)
DIRECTRECORDINGBLOCK        =   const(0x15)
CSWRECORDINGBLOCK           =   const(0x18)
GENERALIZEDDATABLOCK        =   const(0x19)
PAUSEORSTOPTHETAPECOMMAND   =   const(0x20)
GROUPSTART                  =   const(0x21)
GROUPEND                    =   const(0x22)
JUMPTOBLOCK                 =   const(0x23)
LOOPSTART                   =   const(0x24)
LOOPEND                     =   const(0x25)
CALLSEQUENCE                =   const(0x26)
RETURNFROMSEQUENCE          =   const(0x27)
SELECTBLOCK                 =   const(0x28)
STOPTHETAPEIFIN48KMODE      =   const(0x2A)
SETSIGNALLEVEL              =   const(0x2B)
TEXTDESCRIPTION             =   const(0x30)
MESSAGEBLOCK                =   const(0x31)
ARCHIVEINFO                 =   const(0x32)
HARDWARETYPE                =   const(0x33)
CUSTOMINFOBLOCK             =   const(0x35)
GLUEBLOCK                   =   const(0x5A)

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

def playblock(filebytes: bytearray, blockstart: int, blocklen: int):
    blocktype = filebytes[blockstart]
    playleader(blocktype)
    playsync()
    playdata(filebytes, range(blockstart, blockstart+blocklen))

def playtap(filebytes: bytearray, filelen: int):
    blockcnt = 0
    filepos = 0
    while filepos < filelen:
        blockcnt += 1
        blocklen = getlength_16bit(filebytes, filepos)
        blockstart = filepos + 2
        filepos += blocklen + 2

        playblock(filebytes, blockstart, blocklen)
        print(f"Finished block #{blockcnt}")

def getlength_32bit(filebytes, filepos):
    return filebytes[filepos] + (0x100*filebytes[filepos+1]) + (0x10000*filebytes[filepos+2]) + (0x1000000*filebytes[filepos+3])

def getlength_16bit(filebytes, filepos):
    return filebytes[filepos] + (0x100*filebytes[filepos+1])

def playtzx(filebytes: bytearray, filelen: int):
    signature = filebytes[0:7].decode("ASCII")
    eofmarker = filebytes[7]
    version = f"{filebytes[8]}.{filebytes[9]}"

    if signature != "ZXTape!":
        print("File is not a TZX file")
        return False

    print(f"TZX version: {version}")

    blockcnt = 0
    filepos = 10
    while filepos < filelen:
        blocktype = filebytes[filepos]
        filepos += 1
        if blocktype == eofmarker:
            return True
        elif blocktype == STANDARDSPEEDDATABLOCK:
            pausemillis = getlength_16bit(filebytes, filepos)
            filepos += 2
            blockcnt += 1
            blocklen = getlength_16bit(filebytes, filepos)
            playblock(filebytes, filepos+2, blocklen)
            print(f"Finished block #{blockcnt}")
            filepos += blocklen + 2
        elif blocktype == PAUSEORSTOPTHETAPECOMMAND:
            pausemillis = getlength_16bit(filebytes, filepos)
            if pausemillis == 0:
                print("Paused...")
                input("Press enter to continue")
            else:
                time.sleep(pausemillis/1000)
            filepos += 2
        elif blocktype == TEXTDESCRIPTION:
            textlen = filebytes[filepos]
            filepos += textlen + 1
        elif blocktype == MESSAGEBLOCK:
            messageseconds = filebytes[filepos]
            filepos += 1
            textlen = filebytes[filepos]
            message = filebytes[filepos+1:filepos+1+textlen].decode("ASCII")
            print(message)
            if messageseconds == 0:
                input("Press enter to continue")
            else:
                time.sleep(messageseconds)
            filepos += textlen + 1
        elif blocktype == ARCHIVEINFO:
            blocklen = getlength_16bit(filebytes, filepos)
            filepos += blocklen + 2
        elif blocktype == HARDWARETYPE:
            blocklen = filebytes[filepos]
            filepos += blocklen*3 + 1
        elif blocktype == CUSTOMINFOBLOCK:
            filepos += 16
            blocklen = getlength_32bit(filebytes, filepos)
            filepos += blocklen + 4
        elif blocktype == GLUEBLOCK:
            filepos += 9
        else:
            print(f"Unsupported block type {hex(blocktype)}")
            return False
    return True

def playfile(filename: str):
    with open(filename, "rb") as file:
        filebytes = bytearray(file.read())
    filelen = len(filebytes)

    print(f"Playing {filename}")
    filename = filename.lower()
    if filename.endswith(".tap"):
        playtap(filebytes, filelen)
    elif filename.endswith(".tzx"):
        playtzx(filebytes, filelen)
    else:
        print("File type not supported")

    PLAYER.put(ZEROPULSE)

    while PLAYER.tx_fifo() != 0:
        pass

# playfile("small.tap")
# playfile("bigger.tap")
playfile("demo.tap")
