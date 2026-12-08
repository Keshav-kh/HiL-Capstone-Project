import time
from gpiozero import TonalBuzzer
from gpiozero.tones import Tone
b=TonalBuzzer(25,initial_value=None)
try:
 for hz in (440,523,659):b.play(Tone(hz));time.sleep(.35);b.stop();time.sleep(.35)
finally:b.stop();b.close()
