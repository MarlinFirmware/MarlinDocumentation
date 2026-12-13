---
title: Networking and Expansion Buses
description: "Connect Marlin to a network or to other devices: Ethernet telnet on the Teensy 4.1, Wi-Fi modules and ESP32 Wi-Fi, the RS485 bus and M485, and the CAN bus for toolhead boards."
parent: Features
nav_order: 45
layout: article
toc: true
---

# Networking and Expansion Buses

Most printers talk to one host over a USB cable, which the [Host Interface](/docs/features/host_interface.html)
page covers. This page is for everything beyond that: sending G-code over a network cable or Wi-Fi, and talking to
other devices over an RS485 or CAN bus. Each of these is a build option on a small set of boards. If your board
does not have the hardware, the option does nothing useful or the build stops with an error.

| I want to… | Use | Needs |
|---|---|---|
| Send G-code over a network cable | [Ethernet](#ethernet) | A Teensy 4.1 build with an Ethernet jack |
| Send G-code over Wi-Fi | [Wi-Fi](#wi-fi) | A Wi-Fi module wired to a serial port, or an ESP32 board |
| Talk to RS485 devices | [RS485](#rs485-bus) | A free serial port, an RS485 transceiver and its enable pins |
| Talk to toolhead boards on CAN | [CAN bus](#can-bus) | An STM32 board with CAN pins and a transceiver |
| Read magnetic position encoders | [I2C position encoders](/docs/features/accessories.html#i2c-position-encoders) | Encoder modules on the I2C bus |

## Ethernet

On a Teensy 4.1 board with an Ethernet jack, Marlin can run a telnet server on port 23. A host that opens a telnet
connection to the printer sends G-code and reads replies just as it would over a USB cable.

### Enable it

Set [`SERIAL_PORT_2`](/docs/settings/serial.html#SERIAL_PORT_2) to `-2`. The firmware comment for
`SERIAL_PORT_2` says that `-2` is Ethernet on Teensy 4.1 boards. This turns on Marlin's Ethernet code
(`HAS_ETHERNET`), the `M552`, `M553` and `M554` commands, and the [`MAC_ADDRESS`](/docs/settings/network.html#MAC_ADDRESS)
option in `Configuration_adv.h`. On a Teensy 4.1 the MAC address is read from the chip, so `MAC_ADDRESS` is only used on
other boards.

{: .note }
> On an ESP32 build, `-2` means the built-in Bluetooth serial port instead, not Ethernet. See the comment above
> `SERIAL_PORT_2` in `Configuration.h`.

The network starts disabled. Marlin saves its Ethernet settings with the rest of its settings when `EEPROM_SETTINGS`
is enabled, so you only need to set it up once and then `M500`.

### Set it up

1. Plug in the cable. The printer reports `Ethernet cable connected` when it sees a link, and
   `Ethernet cable is not connected.` when it loses one.
2. Enable the interface with [`M552`](/docs/gcode/M552.html) `S1`. The reply says `Ethernet port enabled.`
3. Choose how the printer gets its address:
   - For an address from your router (DHCP), use `M552 P0.0.0.0`.
   - For a fixed address, use `M552 P192.168.1.50` with an address that is free on your network. If you leave the
     gateway and subnet unset, Marlin assumes a gateway ending in `.1` (the first three numbers of your address) and a
     subnet mask of `255.255.255.0`. Set them explicitly with [`M554`](/docs/gcode/M554.html) `P` (gateway) and
     [`M553`](/docs/gcode/M553.html) `P` (subnet mask) if yours differ.
4. Restart the interface with `M552 S-1` to apply the new values.
5. When the link is up and has an address, Marlin prints `Successfully started telnet server with IP` followed by the address.
6. Save with [`M500`](/docs/gcode/M500.html).

When the interface is enabled, sending `M552` with no parameters reports the state and the IP address.

### Use it

Open a telnet session to the printer's address on port 23. Marlin greets the client with its version and build date
and logs `Client connected` on the main serial port. One client at a time is supported; when it disconnects, the
printer logs `Client disconnected` and waits for the next.

### If it does not work

| Message or symptom | Likely cause | Fix |
|---|---|---|
| `No Ethernet hardware found.` | The board has no Ethernet controller, or the build is for a different board. | Use a board with Ethernet, such as a Teensy 4.1 with its jack. |
| `Ethernet cable is not connected.` | No link. | Check the cable and the switch or router port. |
| `Ethernet port disabled.` with `Send 'M552 S1' to enable.` | The interface is off. | `M552 S1`, then `M500`. |
| No IP address printed | DHCP gave no answer, or the fixed address is wrong for the network. | Check the router, or set `M552 P`, `M553 P` and `M554 P` by hand. |

## Wi-Fi

There are three different ways Wi-Fi reaches Marlin. Choose by the board you have, not by preference.

**A Wi-Fi module on a serial port.** A small module, such as an ESP-01 running the ESP3D firmware, is wired to a
free UART on the board. To Marlin it looks like any other serial connection, so set up the port and baud rate as for
a host: see the [Host Interface](/docs/features/host_interface.html) page. No Wi-Fi option in Marlin is needed, and
the module's own firmware provides the web page and updates.

**An ESP32 board.** On a board built around an ESP32, Marlin can run the Wi-Fi itself:

- [`WIFISUPPORT`](/docs/settings/network.html#WIFISUPPORT) turns on Marlin's own Wi-Fi. The build requires
  `WIFI_SSID` and `WIFI_PWD` (the network name and password) to be defined, and stops with
  "ESP32 motherboard with WIFISUPPORT requires WIFI_SSID and WIFI_PWD." otherwise.
- [`WEBSUPPORT`](/docs/settings/network.html#WEBSUPPORT) adds a web server, and
  [`OTASUPPORT`](/docs/settings/network.html#OTASUPPORT) allows over-the-air firmware updates.
- [`ESP3D_WIFISUPPORT`](/docs/settings/network.html#ESP3D_WIFISUPPORT) instead uses the ESP3D library, which has its
  own web interface. Enable only one of `WIFISUPPORT` and `ESP3D_WIFISUPPORT`; the build stops otherwise. ESP3D needs an
  ESP32 board and a serial port set to `-3` (for example `SERIAL_PORT_2 -3`), which carries the G-code from ESP3D to Marlin.
  [`WIFI_CUSTOM_COMMAND`](/docs/settings/network.html#WIFI_CUSTOM_COMMAND) lets ESP3D `[ESP...]` commands pass through.

**An MKS Wi-Fi module.** On MKS Robin, Neptune and Monster boards, [`MKS_WIFI_MODULE`](/docs/settings/network.html#MKS_WIFI_MODULE)
makes Marlin talk to the module directly, to transfer files and to set the network. It needs `WIFISUPPORT`, a
board that defines `WIFI_RESET_PIN` and `WIFI_IO1_PIN`, and SD support for file transfers. The network name and
password can be changed on the printer with [`M587`](/docs/gcode/M587.html) or the touch screen and saved with `M500`.
With `MKS_WIFI_AP_MODE` the module hosts a network of its own instead of joining yours.

## RS485 bus

RS485 is a two-wire serial bus, with a transceiver chip between the board's UART and the bus wires. In Marlin it is
used to send raw packets to a device, with replies read back.

### Enable it

1. Set [`RS485_SERIAL_PORT`](/docs/settings/serial.html#RS485_SERIAL_PORT) to a serial port that nothing else uses.
   The build stops if it matches `SERIAL_PORT`, `SERIAL_PORT_2`, `SERIAL_PORT_3`, `MMU_SERIAL_PORT` or `LCD_SERIAL_PORT`.
2. Your board's pins file must define `RS485_TX_ENABLE_PIN` and `RS485_RX_ENABLE_PIN`, which switch the transceiver
   between sending and receiving. In the firmware only the Opulo Lumen boards define them. Any other board needs them
   added to its pins file.
3. Leave [`M485_PROTOCOL`](/docs/settings/serial.html#M485_PROTOCOL) at `1` unless your host needs a newer reply
   format, and [`RS485_BUS_BUFFER_SIZE`](/docs/settings/serial.html#RS485_BUS_BUFFER_SIZE) at its default unless packets are
   being lost.

The bus runs at a fixed 57600 baud, not at `BAUDRATE`.

### Send a packet

[`M485`](/docs/gcode/M485.html) takes a string of hexadecimal digits, two per byte, for example `M485 0A1B2C`. Marlin
frames and sends it, waits for a reply and prints it as `rs485-reply: ` followed by the bytes in hex. Replies that
arrive before a command is sent are printed as `rs485-unexpected-packet: `.

| Message | Meaning |
|---|---|
| `String must contain an even number of bytes.` | The hex string has an odd number of digits. |
| `String too long (N bytes max).` | The packet is larger than the send buffer. |
| `Not a hex character: X` | The string contains something other than `0-9`, `A-F`. |
| `RS485: Write failed interrupted`, `buffer full` or `timeout` | The bus was busy or the transceiver did not respond. |
| `rs485-reply: TIMEOUT` (protocol 1) or `rs485-timeout` (protocol 2 and up) | No device answered. Check wiring, termination and the enable pins. |

## CAN bus

CAN is a two-wire bus that lets a main board talk to small boards on the toolhead over a single twisted pair. Marlin
can use the board's CAN port to find devices running Klipper or Katapult firmware.

[`CAN_BUS`](/docs/settings/serial.html#CAN_BUS) needs an STM32 board; the build stops with "CAN_BUS is currently only
supported on STM32 (HAL/STM32)." on anything else. It also needs `CAN_RX_PIN` and `CAN_TX_PIN`. If your board's pins
file lacks them, define them in `Configuration.h`. The board needs a CAN transceiver. Only classic CAN 2.0 frames
are used.

Set [`CAN_BITRATE`](/docs/settings/serial.html#CAN_BITRATE) to match every device on the bus; the default is 1000000
bits per second, which is also Klipper's default. The bus needs a 120 ohm terminating resistor at each end.

The `M960` command reports the bus state and lists the Klipper or Katapult nodes it finds. It is not yet described
in the G-code reference.

## Pitfalls

- A port number can only be used for one purpose. Marlin's checks stop the build for the RS485 port, but a Wi-Fi
  module wired to a port also used by a display is a wiring conflict the build cannot see.
- Ethernet and Bluetooth share the `-2` port number. Which one you get depends on the board.
- Marlin does not secure its network connections. Telnet and the web server have no password, so keep the printer on
  a trusted network and do not expose it to the internet.

## Related

- [Host Interface](/docs/features/host_interface.html)
- [Network settings](/docs/settings/network.html) and [Serial settings](/docs/settings/serial.html)
- [Accessories](/docs/features/accessories.html#i2c-position-encoders): I2C position encoders
- G-code: [`M485`](/docs/gcode/M485.html), [`M552`](/docs/gcode/M552.html), [`M553`](/docs/gcode/M553.html),
  [`M554`](/docs/gcode/M554.html), [`M587`](/docs/gcode/M587.html)
