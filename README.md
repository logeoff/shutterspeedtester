# Shutter Speed Tester

A Raspberry Pi-based shutter-speed measurement tool that uses a light sensor and
the YWBL-WH 1.3-inch OLED display module with a 128x64 SH1106 controller.

The program watches GPIO 4 for a light signal, measures how long the signal
remains active, and displays the duration in seconds for four seconds.

## How it works

1. The OLED shows `Status: Ready`.
2. The program waits for GPIO 4 to change from `0` to a non-zero value.
3. A rising input is treated as the start of a shutter opening.
4. The program waits for GPIO 4 to return to `0`.
5. The elapsed time is calculated with `time.time()`.
6. The result is displayed as `Speed: <duration> sec(s)` for four seconds.
7. The program returns to the ready state and waits for the next event.

For example, a light pulse lasting 0.025 seconds is displayed as
`0.025 sec(s)`.

The result is also printed to the terminal.

## Hardware

- Raspberry Pi with GPIO and I2C support
- YWBL-WH OLED display module
  - 1.3-inch 128x64 resolution
  - SH1106 driver IC
  - I2C connection
  - I2C address `0x3C`
- Light sensor or sensor module that provides a digital output
- Jumper wires and a suitable power supply

### Raspberry Pi and breadboard wiring

The following diagram represents the arrangement shown in the photo:
Raspberry Pi GPIO header, breadboard, SH1106 OLED, and a digital light-sensor
module. The Raspberry Pi's **physical pin numbers** are shown rather than only
the BCM names used in software.

Source photo:

![Supplied Raspberry Pi breadboard setup](docs/PXL_20261230_235726797.jpg)

Simplified wiring diagram:

![Raspberry Pi breadboard wiring diagram](docs/wiring-diagram.svg)

| Raspberry Pi pin | Breadboard connection | Component pin |
| --- | --- | --- |
| Physical pin 1 - 3.3 V | Red 3.3 V rail | OLED VCC |
| Physical pin 6 - GND | Blue ground rail | OLED GND |
| Physical pin 3 - GPIO 2 / SDA | Breadboard row or jumper | OLED SDA |
| Physical pin 5 - GPIO 3 / SCL | Breadboard row or jumper | OLED SCL |
| Physical pin 7 - GPIO 4 | Breadboard row or jumper | Light sensor digital output |

The light sensor module's VCC and GND pins should also connect to the 3.3 V
and ground rails. The display and sensor module should share a common ground.
The code's `GPIO 4` is BCM GPIO 4, which is physical pin 7 on a standard
40-pin Raspberry Pi header.

The diagram assumes a sensor module with a digital output and a 3.3 V-compatible
logic level. If the sensor has no digital output, or if it has a module-specific
output circuit, consult that module's datasheet and adapt the output interface.
Do not connect a 5 V output directly to a Raspberry Pi GPIO.

Before wiring, disconnect Raspberry Pi power. Then:

1. Connect physical pin 1 (3.3 V) to the breadboard's red power rail.
2. Connect physical pin 6 (GND) to the breadboard's blue ground rail.
3. Connect the OLED VCC and GND pins to the corresponding rails.
4. Connect OLED SDA to physical pin 3 and OLED SCL to physical pin 5.
5. Connect the light sensor VCC and GND pins to the 3.3 V and ground rails.
6. Connect the sensor's digital output to physical pin 7 (BCM GPIO 4).
7. Recheck every connection before applying power.

### Required input behavior

The sensor interface must be wired so that:

- no light produces a logic-low (`0`) at GPIO 4;
- detected light produces a logic-high (a non-zero value) at GPIO 4.

The code uses BCM pin numbering, so `GPIO 4` is physical GPIO BCM 4. The sensor
module must provide compatible voltage levels for the Raspberry Pi GPIO. The
code does not enable an internal pull-up or pull-down resistor, so use the
sensor module's output configuration or add suitable external biasing.

### I2C OLED connection

The display is initialized using Raspberry Pi I2C port `1` and address `0x3C`.
A typical SH1106 I2C module connection is:

| OLED pin | Raspberry Pi connection |
| --- | --- |
| VCC | 3.3 V |
| GND | Ground |
| SCL | I2C1 SCL |
| SDA | I2C1 SDA |

Confirm the voltage, pin order, and I2C address for the exact YWBL-WH module
before connecting it. Pin numbering and labels can differ between module
manufacturers.

Enable I2C on the Raspberry Pi and verify that the display is detected:

```bash
sudo raspi-config
sudo i2cdetect -y 1
```

The display should normally appear at `0x3c`.

### Light sensor connection

The exact sensor wiring depends on the sensor module. Connect its digital
output to BCM GPIO 4 and its power and ground pins according to the sensor
module's specifications. Do not connect a sensor output that uses incompatible
voltage levels directly to a Raspberry Pi GPIO.

The sample program [lightSensorSample/test1.py](lightSensorSample/test1.py)
prints GPIO 4's raw input value every 0.1 seconds. It can be used to verify
sensor orientation and output behavior before running the tester.

## Software

The program requires Python and these Raspberry Pi libraries:

- `RPi.GPIO`
- `luma.oled`
- `luma.core`

Install them on the Raspberry Pi with:

```bash
sudo apt update
sudo apt install python3-rpi.gpio
python3 -m pip install --break-system-packages luma.oled
```

On older Raspberry Pi OS releases where pip externally managed environment
checks are not enforced, omit `--break-system-packages`.

The installed `luma.oled` package provides the SH1106 device implementation
used by the program.

## Running

From the project directory, run:

```bash
python3 shutterSpeedTester.py
```

The program requires the appropriate GPIO and I2C permissions. Run it with
the account configured for access to the Raspberry Pi hardware.

Expected terminal output:

```text
Ready and waiting to capture some light.
Start capturing ...
Finish capturing
0.025
```

The terminal result and the OLED result use the same elapsed duration.

## OLED display behavior

The OLED is cleared and redrawn as a 128x64 canvas. It displays:

- project title: `Shutter Speed Tester`
- measured duration: `Speed: <duration> sec(s)`
- state: `Status: Ready`, `Status: Done`, or the status supplied to
  `displayResult()`

The result remains visible for `PAUSETIMESECS`, currently four seconds.

## Troubleshooting

### The OLED is blank

- Confirm I2C is enabled.
- Run `sudo i2cdetect -y 1`.
- Confirm the device appears at address `0x3c`.
- Check VCC, GND, SDA, and SCL connections.
- Confirm that the module uses SH1106 and an I2C interface.
- Confirm the OLED voltage requirements.

### GPIO 4 does not respond

- Verify that the sensor output is connected to BCM GPIO 4.
- Check the sensor's voltage and logic-level compatibility.
- Confirm no-light is low and detected light is high.
- Run `python3 lightSensorSample/test1.py` and expose it to light.
- Check whether the sensor module needs a pull-up or pull-down resistor.

### The measured duration is incorrect

- Confirm that the sensor output changes cleanly and reliably.
- Avoid sensor modules whose output remains high after the light disappears.
- Check for electrical noise or unstable sensor thresholds.
- Verify that the light source is bright enough for the sensor.

## Current limitations

- The program uses a fixed GPIO input and fixed I2C address.
- There is no calibration or shutter-speed reciprocal conversion.
- Timing precision is limited by Python scheduling and the Raspberry Pi
  environment.
- The code does not add GPIO pull-up or pull-down configuration.
- The sensor threshold and output behavior depend on the connected sensor
  module.
