from time import sleep
from gpiozero import OutputDevice
PINS=(17,27,22,24);SEQ=((1,0,1,0),(0,1,1,0),(0,1,0,1),(1,0,0,1))
out=[OutputDevice(p,initial_value=False) for p in PINS]
def run(n,forward=True,delay=.015):
 s=SEQ if forward else SEQ[::-1]
 for i in range(n):
  pat=s[i%4]
  for o,v in zip(out,pat):o.value=v
  sleep(delay)
 for o in out:o.off()
try:
 run(513);sleep(2);run(513,False)
finally:
 for o in out:o.off();o.close()
