import time, utime, gc, os

from machine import Pin, freq, SPI
from rp2 import StateMachine, asm_pio, PIO
from random import randint

from TS.TPI_backend_RC5 import sel_bank, set_ctrl, TS_IO

from TS.sdcard import *


@micropython.native
def DIR_FILES():                                                         # Get all files and directories from current directory
    
    files = []
    folders = []
    
    ext = ['TAP', 'TZX']                       # please add all extensions to be filtered 
    starts = ['.']                             # please add all first characters to be filtered
    
    for dirs in os.ilistdir():

        if dirs[1] == 16384:
            nom = dirs[0][:20]
            folders.append("%-22s" % ("<" + nom + ">") + "%10s" % "0 b")
            
    folders.sort()
    
    for archs in os.ilistdir():
        if archs[1] == 32768:
            
            nom = "%-18s" % archs[0]
            size = int(archs[3])
            if size >= 1024:
                size = size / 1024
                size_txt = "%.2f" % (size) + " Kb"
            else:
                size_txt = str(size) + " b"
            nom += "%10s" % (size_txt)
            files.append(nom)
            
    files.sort()
    
    for i in range(len(files)):
        files[i] = ("%03d" % i) + " " + files[i]
        
    files = folders + files
    
    return files


@micropython.native
def OFF_TABLE(f_name):                                                            # Builds an offset table of segments, from the current .TAP file
    
    offset_tbl = []
    offset = 0

    try:
        arch = open(f_name, "rb")
    except:
        print("Error trying to open " + f_name )
        input("Press <ENTER> to return to previous menu")
        return
    
    if f_name[-4:].upper() != ".TAP":
        rd_bytes = bytearray(1024)
        arch.readinto(rd_bytes)
        
        arch.close()
        gc.collect()

        return rd_bytes
    
    totlen = os.stat(f_name)[6]
    
    while offset < totlen:
    
        rd_bytes = bytearray(30)    
        arch.seek(offset)
        arch.readinto(rd_bytes)
        
        long = rd_bytes[0] + (256*rd_bytes[1])
        type_hdr = "%02X" % rd_bytes[2]
            
        if (long <= 20):
            name = rd_bytes[4:14].decode()
        else:
            name = "n/a"
            
        values = [offset, long, type_hdr, name]
        offset_tbl.append(values)
            
        long += 2
        offset += long
        
    arch.close()
    gc.collect()
    
    return offset_tbl


@micropython.native
def TEST_IO():
    
    print("Starting TX/RX testing")
    print(" ")
    print("INSTRUCTIONS")
    print("============")
    print(" ")
    print("1) Type in this small program on the TS, but DO NOT RUN IT just yet:")
    print(" ")
    print(' 	10 LET a = IN 14')
    print(' 	20 PRINT a; " ";')
    print(' 	30 OUT 14, a')
    print(' 	40 GO TO 10')
    print(" ")
    print("2) Press <ENTER> on Thonny to continue executing this script once prompted")
    print("3) RUN the program on the TS")
    print("4) The TS_Pico will generate random 0-255 values, which will sent to the TS, printed on the screen,")
    print("and then sent back to the TS-Pico. The script will tell whether the values are the same or different")
    print("5) You can cancel the test by hitting Ctrl+C on the TS-Pico")
    print("6) The script will inform the success/fail TX/RX rate")
    print(" ")
    print(" ")

    input("Press <ENTER> to continue executing the test script...: ")

    MQ = StateMachine(0, TS_IO, freq=15_000_000, out_base=Pin(2, Pin.OUT), in_base=Pin(2, Pin.IN), jmp_pin=Pin(11), sideset_base=Pin(12, Pin.OUT))
    MQ.active(1)

    good = 0
    bad = 0

    while True:
        
        try:
            a = randint(0,255)
            
            MQ.put(a)
            b = MQ.get()
            
            if a == b:
                print("Value " + str(a) + " sent/rcvd correctly")
                good += 1
            else:
                print("ERROR!: Value sent: " + str(a) + "; recvd: " + str(b))
                bad += 1
                
        except KeyboardInterrupt:
            
            tot = good + bad
            
            if tot > 0:
                good = good / tot * 100
                bad = bad / tot * 100
            print(" ")            
            print("Test finished. %0.2F success, %0.2F fail" %(good, bad))
            print("Turning of SM...")
            print(" ")
            MQ.active(0)
            print("SM turned off succesfully")
            input("Press <ENTER> to continue...")
            
            return


def TEST_SD():
    
    files = []
    f_name = ""
    
    U3_CS       = Pin(28, Pin.OUT, Pin.PULL_UP)
    D0          = Pin(2,  Pin.IN)
    D1          = Pin(3,  Pin.IN)
    D2          = Pin(4,  Pin.IN)

    spi = SPI(0, sck=D0, mosi=D1, miso=D2)
    sd = SDCard(spi, U3_CS)
    
    print(" ")

    try:
        print("Mounting SD card on /sd...")
        os.mount(sd, "/sd")
        
    except:
        print("Error mounting SD")
        input("Press <ENTER> to continue...")
        return
    
    os.chdir("/sd")
    
    print("SD card mounted OK on /sd")
    print(" ")
    
    while True:
        
        files = DIR_FILES()
        print("Current path is: " + os.getcwd() + ". Contents are:")
        
        for fil in files:
            print(fil)
            
        print(" ")        
        print("Use the following commands:")
        print("CD <name>: change to <name> dir")
        print("MD <name>: create <name> on current folder")
        print("RM <name>: completely delete <name>. WARNING!!!")
        print("SH <name>: show contents of file <name>")
        print("END: end testing and return to main menu")
        print(" ")
        
        cmd_in = input("Enter command:")
        print(" ")
        
        if len(cmd_in) < 3:
            continue
        
        cmd_exec = cmd_in[:3].upper()
        cmd_args = cmd_in[3:]
        
        if cmd_exec == "CD ":
            try:
                os.chdir(cmd_in[3:])
            except:
                print("Error trying to CD to " + cmd_args)
                print(" ")
                
                continue
            
        elif cmd_exec == "MD ":
            
            try:
                os.mkdir(cmd_in[3:])
            except:
                print("Error trying to create " + cmd_args)
                print(" ")
                
                continue
            
        elif cmd_exec == "RM ":
            
            print("WARNING!!!! THIS WILL COMPLETELY ERASE " + cmd_args + " AND ALL ITS CONTENTS!!!")
            conf = input("Are you sure? y/N: ")
            
            if conf.upper() != "Y":
                continue
            
            try:
                os.rmdir(cmd_in[3:])
            except:
                print("Error trying to delete " + cmd_args)
                print(" ")
                
        elif cmd_exec == "SH ":
            
            f_name = os.getcwd() + "/" + cmd_args

            off_table = OFF_TABLE(f_name)
            
            if off_table:
                if cmd_args[-4:].upper() != ".TAP":
                    print("Not a .TAP file. Showing first 1024 bytes of file")
                    print(off_table)
                else:            
                    print("Contents of file: " + f_name)
                    for item in off_table:
                        print(item)
            print(" ")
            input("Press <ENTER> to return to previous menu: ")
            print(" ")
            
        elif cmd_exec == "END":
            
            print("Unmounting SD and exiting....")

            try:
                os.umount("/sd")
                print("SD successfully unmounted. SD Card testing finished.")
                print("Returning to main menu")
            except:
                print("Error while unmounting SD!")
                input("Press <ENTER> to continue...: ")
                
            print(" ")                    
            return
        

@micropython.native
def TEST_ROM():

    print(" ")
    print("Starting ROM/DCK testing.")
    print(" ")
    print("INSTRUCTIONS")
    print("============")
    print("1) Turn TS off")
    print("2) Select ROM/DCK slots to map from Flash")
    print("3) When prompted, turn TS on")
    print("4) You can select new ROM/DCK values")
    print("5) No ROM/DCK values selection returns to previous menu")
    print(" ")
    
    print(" ")
    
    rom_sm = 0
    
    while(rom_sm != 15):
    
        rom_sm = 15
        slot_rom = 99
        slot_rom = 99
        
        try:
            slot_rom = int(input("Enter slot to be mapped to ROM (0-15, other value=no ROM mapping: "))
        except ValueError:
            pass
        
        if (slot_rom <= 15) and (slot_rom >= 0):
            rom_sm = rom_sm - 1
        else:
            slot_rom = 0
        
        try:
            slot_dck = int(input("Enter slot to be mapped to DCK (0-15, other value=no ROM mapping: "))
        except ValueError:
            pass
        
        if (slot_dck <= 15) and (slot_dck >= 0):
            rom_sm = rom_sm - 4
        else:
            slot_dck = 0
        
        if rom_sm != 15:        
        
            bank_sm = slot_dck * 16 + slot_rom
            
            print(" ")
            print("Sending ROM/DCK value to SMs...")
            
            ROM = StateMachine(4, set_ctrl, freq=150_000_000, in_base=Pin(0, Pin.IN), jmp_pin=Pin(26), set_base=Pin(21, Pin.OUT), out_base=Pin(19, Pin.OUT))
            BANK = StateMachine(5, sel_bank, freq=150_000_000, jmp_pin=Pin(26), out_base=Pin(15, Pin.OUT))
    
            ROM.active(1)
            BANK.active(1)
            
            ROM.put(rom_sm)
            BANK.put(bank_sm)
            
            print(rom_sm, bank_sm)            
            print(" ")
            print("SMs values set. Turn on TS, ROM/DCK mappings should be in operation.")
            print(" ")
            
    
    print(" ")
    print("Finishing ROM/DCK testing. Turning off SMs....")

    ROM.put(15)
    
    ROM.active(0)
    BANK.active(0)
    
    INITIALIZE_PINS()
    
    print("SMs turned off. ROM/DCK testing finished.")
    input("Press <ENTER> to return to main menu...: ")
    
    return


def INITIALIZE_PINS():

    U6_EN = Pin(12, Pin.OUT, Pin.PULL_UP)
    WAIT = Pin(14, Pin.OUT, Pin.PULL_DOWN)
    U10_ENA = Pin(19, Pin.OUT, Pin.PULL_UP)
    U13_ENA = Pin(20, Pin.OUT, Pin.PULL_UP)
    BE = Pin(21, Pin.OUT, Pin.PULL_UP)
    ROSCS = Pin(26, Pin.IN, Pin.PULL_DOWN)
    U10_WE = Pin(27, Pin.OUT, Pin.PULL_UP)
    U3_CS = Pin(28, Pin.OUT, Pin.PULL_UP)

    U6_EN.value(1)
    WAIT.value(1)
    U10_ENA.value(1)
    U13_ENA.value(1)
    BE.value(1)
    U10_WE.value(1)
    U3_CS.value(1)
    
    return


print("TS Pico Test/Debug suite")
print("(c) 2023 TS-Pico DevTeam")
print(" ")
print("Initializing Pico....")

INITIALIZE_PINS()


led = Pin(25, Pin.OUT)

for f in range(6):
    led.toggle()
    utime.sleep(.1)

led.value(0)


freq(270_000_000)
print("Set processof frequency: " + str(freq()))

gc.collect()
print("Free mem at start: " + str(gc.mem_free()))

print("Initialization finised OK")
print(" ")

while True:
    
    a = 0
    print("Select which susbsystem to test:")
    print(" ")
    
    print("1.- Test TX/RX")
    print("2.- Test SD Card")
    print("3.- Test ROM/DCK")
    print("4.- Finish testing")
    print(" ")
    
    try:
        a = int(input("Enter option: "))
    except ValueError:
        continue
        
    if (a == 1):
        TEST_IO()
    elif (a == 2):
        TEST_SD()
    elif(a == 3):
        TEST_ROM()
    elif(a == 4):
        break
    else:    
        continue

try:
    os.unmount("/sd")
except:
    pass

print("All tests finished.")
    
