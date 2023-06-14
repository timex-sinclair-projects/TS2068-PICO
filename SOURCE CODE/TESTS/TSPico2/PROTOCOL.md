# Overview
At the lowest level the TSPico is accessible through a Z80 IO port using a transaction. Each transaction consists of a request and a response. Each request sets a busy flag in the TSPico. When the TSPico is ready for another request it will reset the busy flag. The TSPico will only accept new requests when it is not busy. A complete transaction involves sending a request, then reading the response until the TSPico is not busy.

The IO port is at address 0x0F.

Layered on top of this low level transaction is a command and status. Each command has a corresponding status.

A command may be followed by zero or more parameters. New commands reset any currently in-progress command.

A status may be preceded by one or more data bytes. Data is sent as 4-bit nibble pairs with the low order nibble first. The meaning of the data is dependent on the command.

## Request (OUT)
|Bit    |Description                                    |
| :-    | :-                                            |
|D7     |Is this a command (1=command, 0=parameter)     |
|D6     |Unused                                         |
|D5-D0  |Command or Parameter                           |

## Response (IN)
|Bit    |Description                                    |
| :-    | :-                                            |
|D7     |Is this a status (1=status, 0=data)            |
|D6     |Is the TSPico busy (1=busy, 0=not busy)        |
|D5-D0  |Status or Data                                 |

## Commands
|Command|Description                                    |
| :-    | :-                                            |
|0x00   |Null – do nothing                              |
|0x01   |Download bootstrap                             |
|0x02   |Load                                           |
|0x03   |Save                                           |
|0x04   |Switch ROM                                     |
|0x3F   |Read data – read the next nibble               |

## Status
|Status |Description                                    |
| :-    | :-                                            |
|0x00   |Success                                        |
|0x01   |Generic error                                  |

# Command sequences

## Null
|Step   |Byte   |Type   |Description                            |
| :-    | :-    | :-    | :-                                    |
|1      |-> 0x00|Command|Do nothing. This can be used to        |
|       |       |       |establish if the TSPico is responding. |

## Download bootstrap
The bootstrap is an assembly routine that is used to load the RAM with the initial ROM.

|Step   |Byte   |Type   | Description                           |
| :-    | :-    | :-    | :-                                    |
|1      |-> 0x01|Command|Start download                         |
|2      |<- 0x00|Status |Success                                |
|3      |-> 0x3F|Command|Request data                           |
|4      |<- DATA|Data   |Read data                              |
|       |       |       |Do 3 & 4 until a status is returned    |
|5      |<- 0x00|Status |Success. May be any status             |
