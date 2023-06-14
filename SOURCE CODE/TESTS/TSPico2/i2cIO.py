from micropython import const
from machine import Pin, I2C

MCP_ADDRESS = const(0x20)
MCP_IODIR   = const(0x00)
MCP_IPOL    = const(0x01)
MCP_GPPU    = const(0x06)
MCP_GPIO    = const(0x09)

RESET_BIT   = const(1 << 0)
NMI_BIT     = const(1 << 1)
A18_BIT     = const(1 << 2)
SPISEL_BIT  = const(1 << 3)
BUTTON_BIT  = const(1 << 5)
GREENLED_BIT= const(1 << 6)
REDLED_BIT  = const(1 << 7)

I2CCLK_PIN  = Pin(27)
I2CDATA_PIN = Pin(26)

def begin():
    global i2c

    i2c = I2C(1, scl=I2CCLK_PIN, sda=I2CDATA_PIN)

    # enable pullup on BUTTON
    i2c.writeto_mem(MCP_ADDRESS, MCP_GPPU, bytes([BUTTON_BIT]))
    # invert BUTTON
    i2c.writeto_mem(MCP_ADDRESS, MCP_IPOL, bytes([BUTTON_BIT]))
    # SPISEL not selected, A18 low
    i2c.writeto_mem(MCP_ADDRESS, MCP_GPIO, bytes([SPISEL_BIT]))
    # set BUTTON, RESET, and NMI as inputs, all others as outputs
    i2c.writeto_mem(MCP_ADDRESS, MCP_IODIR, bytes([BUTTON_BIT | RESET_BIT | NMI_BIT]))

def isbutton():
    return i2c.readfrom_mem(MCP_ADDRESS, MCP_GPIO, 1)[0] & BUTTON_BIT