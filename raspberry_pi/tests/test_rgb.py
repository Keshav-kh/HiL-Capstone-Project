import time,board
from adafruit_mcp230xx.mcp23017 import MCP23017
MCP=0x20;R1=(5,6,7);R2=(2,4,3);COL={'red':(1,0,0),'green':(0,1,0),'blue':(0,0,1),'yellow':(1,1,0),'cyan':(0,1,1),'magenta':(1,0,1),'white':(1,1,1),'off':(0,0,0)}
m=MCP23017(board.I2C(),address=MCP);bits=[1<<p for p in R1+R2];mask=sum(bits);latch=mask;m.gpio=latch;m.iodir=0xFFFF&~mask
def setrgb(pins,c):
 global latch
 for p,on in zip(pins,COL[c]):
  b=1<<p;latch=(latch&~b) if on else (latch|b)
 m.gpio=latch
try:
 for pins in (R1,R2):
  for c in COL:setrgb(pins,c);print(pins,c);time.sleep(1.5)
finally:m.gpio=mask;m.iodir=0xFFFF
