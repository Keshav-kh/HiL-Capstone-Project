from time import sleep
from gpiozero import OutputDevice
PINS=(17,27,22,24);SEQ=((1,0,1,0),(0,1,1,0),(0,1,0,1),(1,0,0,1));TRAVEL=513
out=[OutputDevice(p,initial_value=False) for p in PINS];pos=0;phase=0
def move(target):
 global pos,phase
 steps=round(max(0,min(100,target))/100*TRAVEL);d=1 if steps>pos else -1
 for _ in range(abs(steps-pos)):
  phase=(phase+d)%4
  for o,v in zip(out,SEQ[phase]):o.value=v
  pos+=d;sleep(.015)
 for o in out:o.off()
try:
 input('Place shaft at chosen 0%, then press Enter: ')
 for p in (0,25,50,75,100,75,50,25,0):print('Moving',p);move(p);sleep(1.5)
finally:
 for o in out:o.off();o.close()
