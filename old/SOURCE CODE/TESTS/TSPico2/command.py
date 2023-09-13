from rp2 import PIO
from micropython import const
import gc
import time
import random

print('Starting')

PIO(0).remove_program()
PIO(1).remove_program()

import tapeplayer
import i2cIO
import portIO
import ROM

i2cIO.begin()
portIO.begin()
ROM.begin()

STATUS_MASK     = const(0x80)
COMMAND_MASK    = const(0x80)
DATA_MASK       = const(0x3f)

NULL_COMMAND            = const(0x00)
DOWNLOAD_HOME_COMMAND   = const(0x01)
RAM_ON_COMMAND          = const(0x02)
ROM_OFF_COMMAND         = const(0x03)
ROM_ON_COMMAND          = const(0x04)
DOWNLOAD_EXROM_COMMAND  = const(0x05)
LOAD_COMMAND            = const(0x06)
READ_DATA               = const(0x3f)

SUCCESS_STATUS  = const(0x00)
ERROR_STATUS    = const(0x01)

IDLE_STATE      = const(0)
COMMAND_STATE   = const(1)
DOWNLOAD_STATE  = const(2)
LOAD_STATE      = const(3)

def writestatus(status):
    portIO.writeport((status & DATA_MASK) | STATUS_MASK)

def writedatalow(data):
    portIO.writeport(data & 0x0f)

def writedatahigh(data):
    portIO.writeport((data >> 4) & 0x0f)

state = IDLE_STATE
load = None

def setstate(newstate, status):
    global state
    writestatus(status)
    state = newstate

print('Started')

while True:
    # print('waiting for requests')
    while portIO.isidle():
        if i2cIO.isbutton():
            # tapeplayer.playfile('bootstrap.tap')
            tapeplayer.playfile('test.tap')
    request = portIO.readport()
    if bool(request & COMMAND_MASK):
        state = COMMAND_STATE
    # print(f'state={state} request={request}')

    if (state == IDLE_STATE):
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    if (state == COMMAND_STATE):
        command = request & ~COMMAND_MASK
        print(f'got command {command}')
        if command == NULL_COMMAND:
            print('null command')
            #time.sleep(.1)
            #time.sleep(2)
            # input("Press enter to continue...")
            #setstate(IDLE_STATE, ERROR_STATUS)
            setstate(IDLE_STATE, SUCCESS_STATUS)
            continue
        if command == DOWNLOAD_HOME_COMMAND:
            print('download home command')
            with open('ts2068_h.rom', 'rb') as file:
                download = bytearray(file.read())
            downloadindex = 0
            downloadchecksum = 0
            data_low = True
            setstate(DOWNLOAD_STATE, SUCCESS_STATUS)
            continue
        if command == DOWNLOAD_EXROM_COMMAND:
            print('download exrom command')
            #with open('ts2068_x.rom', 'rb') as file:
            with open('ts2068_xp.rom', 'rb') as file:
                download = bytearray(file.read())
            downloadindex = 0
            downloadchecksum = 0
            data_low = True
            setstate(DOWNLOAD_STATE, SUCCESS_STATUS)
            continue
        if command == LOAD_COMMAND:
            print('load command')
            if load is None or loadindex>=len(load):
                load = None
                gc.collect()
                with open('Penetrator.tap', 'rb') as file:
                    load = bytearray(file.read())
                loadindex = 0
            loadchecksum = 0
            block_start = True
            data_low = True
            setstate(LOAD_STATE, SUCCESS_STATUS)
            continue
        if command == RAM_ON_COMMAND:
            print('RAM on command')
            ROM.ramOn()
            setstate(IDLE_STATE, SUCCESS_STATUS)
            continue
        if command == ROM_OFF_COMMAND:
            print('ROM off command')
            ROM.romOff()
            setstate(IDLE_STATE, SUCCESS_STATUS)
            continue
        if command == ROM_ON_COMMAND:
            print('ROM on command')
            ROM.romOn()
            setstate(IDLE_STATE, SUCCESS_STATUS)
            continue
        print(f'unknown command={command}')
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    if (state == DOWNLOAD_STATE):
        if request == READ_DATA:
            if data_low:
                # print('read download data')
                if downloadindex >= len(download):
                    print()
                    print('read download finished')
                    print(f'download checksum={hex(downloadchecksum)}')
                    download = None
                    gc.collect()
                    setstate(IDLE_STATE, SUCCESS_STATUS)
                    continue
                data = download[downloadindex]
                downloadindex += 1
                downloadchecksum += data
                downloadchecksum &= 0xff
                data_low = False
                if (downloadindex%100)==0:
                    print('.', end='')
                # print(f'writing download data low nibble={data}')
                writedatalow(data)
            else:
                data_low = True
                # print(f'writing download data high nibble={data}')
                writedatahigh(data)
            continue
        print(f'unexpected request={request}')
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    if (state == LOAD_STATE):
        if request == READ_DATA:
            if data_low:
                # print('read load data')
                if loadindex >= len(load):
                    print()
                    print('read load finished')
                    print(f'load checksum={hex(loadchecksum)}')
                    load = None
                    gc.collect()
                    setstate(IDLE_STATE, SUCCESS_STATUS)
                    continue
                if not block_start:
                    blockindex += 1
                    if blockindex >= blocklen:
                        print('read load block finish')
                        block_start = True
                if block_start:
                    print('read load block start')
                    blocklen = load[loadindex] + (0x100*load[loadindex+1])
                    loadindex += 2
                    blockindex = 0
                    block_start = False
                data = load[loadindex]
                loadindex += 1
                loadchecksum += data
                loadchecksum &= 0xff
                data_low = False
                if (loadindex%100)==0:
                    print('.', end='')
                # print(f'writing load data low nibble={data}')
                writedatalow(data)
            else:
                data_low = True
                # print(f'writing load data high nibble={data}')
                writedatahigh(data)
            continue
        print(f'unexpected request={request}')
        setstate(IDLE_STATE, ERROR_STATUS)
        continue

    print(f'unknown state={state}')
    setstate(IDLE_STATE, ERROR_STATUS)
