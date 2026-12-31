import RPi.GPIO as GPIO

from luma.core.interface.serial import i2c, spi, pcf8574
from luma.core.interface.parallel import bitbang_6800
from luma.core.render import canvas
from luma.oled.device import sh1106

import time
import subprocess

NOLIGHT = 0
PAUSETIMESECS = 4

# Light Sensor
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(4,GPIO.IN)

# Display
serial = i2c(port=1, address=0x3C)
device = sh1106(serial)
c = canvas(device)


def measure():
	
	print("Ready and waiting to capture some light.")
	
	while True:
		l = GPIO.input(4)
		if l != NOLIGHT: # there is light start capturing
			print("Start capturing ...")
			break;
			
	start = time.time()	
	while True:
		#displayResult("Capturing","")
		l = GPIO.input(4)
		if l == NOLIGHT:
			print("Finish capturing")
			break;
			
	return time.time() - start
	
	
def display(duration):
	speed = f"{duration:.3f}"
	#if duration < 1:
	#	duration = duration * 1000
	#	speed = f"1/{duration:.0f}"
		
	print(speed)
	
	# keep result on display for bit.
	pause = time.time()
	while True:	
		displayResult("Done",speed)
		if time.time() - pause > PAUSETIMESECS:
			break;
	
def displayResult(status, result):
	with c as draw:
		draw.rectangle(device.bounding_box, outline="white", fill="black")
		draw.text((3, 2),  "Shutter Speed Tester", fill="white")
		
		sMsg = "Speed: " + result
		if result !="":
			sMsg = sMsg + " sec(s)"

		draw.text((3, 14), sMsg, fill="white")
		draw.text((3, 26), "Status: " + status, fill="white")
	
def run():
	while True:
		displayResult("Ready","")
		display(measure())
	
def main():	
	run()
	
if __name__ == "__main__":
	main()
