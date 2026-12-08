import time
from gpiozero import OutputDevice
f=OutputDevice(18,initial_value=False)
try:
 print("Fan 1 OFF");time.sleep(2);print("Fan 1 ON");f.on();time.sleep(3)
finally:f.off();f.close();print("Fan 1 OFF")
