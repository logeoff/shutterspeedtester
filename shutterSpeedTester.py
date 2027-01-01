"""Measure shutter duration from a light sensor and show it on an OLED."""

import time

import RPi.GPIO as GPIO
from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import sh1106

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(4, GPIO.IN)

serial = i2c(port=1, address=0x3C)
device = sh1106(serial)
display_canvas = canvas(device)

NO_LIGHT = 0
PAUSE_TIME_SECS = 4


def measure() -> float:
    """Wait for a light pulse and return its duration in seconds."""
    print("Ready and waiting to capture some light.")

    while GPIO.input(4) == NO_LIGHT:
        continue

    print("Start capturing ...")
    start = time.monotonic()

    while GPIO.input(4) != NO_LIGHT:
        continue

    print("Finish capturing")
    return time.monotonic() - start


def display_duration(duration: float) -> None:
    """Print a duration and keep it visible on the OLED."""
    speed = f"{duration:.3f}"
    print(speed)
    display_result("Done", speed)
    time.sleep(PAUSE_TIME_SECS)


def display_result(status: str, result: str) -> None:
    """Render the tester title, measured speed, and current status."""
    with display_canvas as draw:
        draw.rectangle(device.bounding_box, outline="white", fill="black")
        draw.text((3, 2), "Shutter Speed Tester", fill="white")

        message = f"Speed: {result}"
        if result:
            message += " sec(s)"

        draw.text((3, 14), message, fill="white")
        draw.text((3, 26), f"Status: {status}", fill="white")


def run() -> None:
    """Run the ready, measure, and display cycle continuously."""
    while True:
        display_result("Ready", "")
        display_duration(measure())


def main() -> None:
    """Start the tester and clean up GPIO pins when it exits."""
    try:
        run()
    except KeyboardInterrupt:
        print("\nStopping shutter speed tester.")
    finally:
        GPIO.cleanup()


if __name__ == "__main__":
    main()
