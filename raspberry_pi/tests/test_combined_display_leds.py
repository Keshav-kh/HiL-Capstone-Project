import time,board
from adafruit_ht16k33.segments import Seg7x4
from adafruit_mcp230xx.mcp23017 import MCP23017
i=board.I2C();d=Seg7x4(i,address=0x70,auto_write=False);m=MCP23017(i,address=0x20);bits=[1<<p for p in (8,9,10,11)];m.gpio=0;m.iodir=0xFFFF&~sum(bits)
try:
 for power,temp in ((0,20),(25,25),(50,30),(75,33.3),(100,40)):
  v=0
  for b,t in zip(bits,(25,50,75,99)):
   if power>=t:v|=b
  m.gpio=v;d.fill(0);d.print(f'{temp:.1f}');d.show();time.sleep(3)
finally:m.gpio=0;m.iodir=0xFFFF;d.fill(0);d.show()
