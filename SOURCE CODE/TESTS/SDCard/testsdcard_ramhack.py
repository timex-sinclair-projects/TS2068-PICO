from machine import SPI, Pin
import sdcard, uos

_SDFolder = '/sd'

U7_EN       = Pin(17, Pin.OUT, Pin.PULL_UP)
U6_EN       = Pin(12, Pin.OUT, Pin.PULL_UP)
U3_CS       = Pin(28, Pin.OUT, Pin.PULL_UP)
D0          = Pin(2,  Pin.OUT, Pin.PULL_UP)
D1          = Pin(3,  Pin.OUT, Pin.PULL_UP)
D2          = Pin(4,  Pin.OUT, Pin.PULL_UP)

U7_EN.value(1)      # disable TS control signals
U6_EN.value(1)      # disable DATA

spi = SPI(0, sck=D0, mosi=D1, miso=D2)
sd = sdcard.SDCard(spi, U3_CS)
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
