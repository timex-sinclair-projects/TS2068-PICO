<<<<<<< Updated upstream
from rp2 import StateMachine, asm_pio, PIO
import math
=======
from rp2 import StateMachine
import utime, math


def ACTIVATE_SD():                                                                              # Enable SD-Card access SM, after TX/RX operation
    
    U3_CS       = Pin(28, Pin.OUT, Pin.PULL_UP)
    D0          = Pin(2,  Pin.IN)
    D1          = Pin(3,  Pin.IN)
    D2          = Pin(4,  Pin.IN)

    spi = SPI(0, sck=D0, mosi=D1, miso=D2)
    sd = SDCard(spi, U3_CS)

    try:
        os.mount(sd, "/sd")
    except:
        print("fallo")
#         LOG("ERROR: Mounting SD Card failed in ACTIVATE_SD!", 2)
        spi = -99
        pass
    
    return spi
>>>>>>> Stashed changes


def EXT_CMD(MQ: StateMachine):                                                                  # "Placeholder" for external, used-defined command

    esc = MQ.put
    SEND_MSG(MQ, "User-defined command", "", 1)

    return


def FACTORIAL(MQ: StateMachine, pre, cmd):
    
    esc = MQ.put
    
    type_res = 128                                                                     # 128-199 "normal" resp; 200 OK; 201 and up error conditions
    length = 0                                                                         # Length of response

    SEND_MSG(MQ, "Calculating Factorial...", "", 1)                                    # Function to send msg after command processing.
    
    par1 = (pre[4] * 256) + pre[3]
    
    if par1 >= 33:                                                                     # TS-2068 can't safely handle factorial values over 33! :(
        type_res = 210                                                                 # If so, we use an error status for response
        msg="Number too big!"                                                          # and send an error msg
        
    else:    
        msg = str(math.factorial(par1))                                                # otherwise, we calculate the factorial and put it on a string
        
    length = len(msg)

    MQ.put(type_res)                                                                   # Send the result as TLV: Type, Length, Value
    MQ.put(length)
    
    for el in msg:
        MQ.put(el)
        
    return    


<<<<<<< Updated upstream
=======
def RND_WORD(MQ: StateMachine, pre, cmd):                              # Sends 'msg', 'msg1' to the TS, with 'st' status code

    buf = bytearray(10)
    esc = MQ.put
    
    esc(64)
    esc(1)
    
    with open("/readme.txt", "r") as f_in:
        f_in.seek(10000)
        f_in.readinto(buf)
    
    for el in buf:
        MQ.put(el)
    
    return


>>>>>>> Stashed changes
@micropython.native
def SEND_MSG(MQ: StateMachine, msg, msg1, st: bytes):                              # Sends 'msg', 'msg1' to the TS, with 'st' status code

    esc = MQ.put

    esc(64)
    esc(129)
    esc(st)
    esc(13)
    for m in msg:
        esc(m)
    if msg1:
        esc(13)
        for m in msg1:
            esc(m)
    esc(0)
    
    return


EXT_LD_FUNCT = {
    
    "TPI:EXTCMD" : EXT_CMD,
<<<<<<< Updated upstream
=======
    "TPI:.WORD" : RND_WORD,
>>>>>>> Stashed changes
    }


EXT_SA_FUNCT = {
    
    "TPI:EXTCMD" : EXT_CMD,
    "TPI:.FACT" : FACTORIAL,
    }
