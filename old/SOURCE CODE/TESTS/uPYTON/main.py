# This routine will simply initialize all control signals on the RPi to a high state. Then will blink the LED three times to show it's done
# However it is VERY important to do so and start with the RPi control lines in a known state.

import gc
import utime

from machine import Pin

U6_EN = Pin(12, Pin.OUT, Pin.PULL_DOWN)
WAIT = Pin(14, Pin.OUT, Pin.PULL_DOWN)
U10_E = Pin(20, Pin.OUT, Pin.PULL_DOWN)
BE = Pin(21, Pin.OUT, Pin.PULL_DOWN)
U10_OE = Pin(26, Pin.OUT, Pin.PULL_DOWN)
U10_WE = Pin(27, Pin.OUT, Pin.PULL_DOWN)


U6_EN.value(1)
WAIT.value(1)
U10_E.value(1)
BE.value(1)
U10_OE.value(1)
U10_WE.value(1)

led = Pin(25, Pin.OUT)

for f in range(6):
    led.toggle()
    utime.sleep(.1)

led.value(0)
