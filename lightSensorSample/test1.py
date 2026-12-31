import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(4,GPIO.IN)


while True:
	print(GPIO.input(4))
	time.sleep(.1)
	
	
	
