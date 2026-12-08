import time
from gpiozero import OutputDevice
f=OutputDevice(5,initial_value=False)
try:
 print("Fan 2 OFF");time.sleep(2);print("Fan 2 ON");f.on();time.sleep(3)
finally:f.off();f.close();print("Fan 2 OFF")
