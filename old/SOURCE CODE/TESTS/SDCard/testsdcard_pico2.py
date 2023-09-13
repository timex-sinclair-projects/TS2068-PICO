from machine import SPI, Pin
import sdcard, uos

_SDFolder = '/sd'

SPISEL = Pin(16, Pin.OUT, Pin.PULL_UP)
SDCS   = Pin(17, Pin.OUT, Pin.PULL_UP)

D0     = Pin(2,  Pin.OUT, Pin.PULL_UP)
D1     = Pin(3,  Pin.OUT, Pin.PULL_UP)
D2     = Pin(4,  Pin.OUT, Pin.PULL_UP)

SPISEL.value(0)

spi = SPI(0, sck=D0, mosi=D1, miso=D2)
sd = sdcard.SDCard(spi, SDCS)
uos.mount(sd, _SDFolder)
print(uos.listdir(_SDFolder))

with open(f'{_SDFolder}/test.txt', 'w') as file:
    file.write('Hello world\r\n')
    file.write('Test test 123\r\n')

print(uos.listdir(_SDFolder))

with open(f'{_SDFolder}/test.txt', 'r') as file:
    data = file.read()
    print(data)

uos.remove(f'{_SDFolder}/test.txt')

print(uos.listdir(_SDFolder))

uos.umount(_SDFolder)
spi.deinit()
