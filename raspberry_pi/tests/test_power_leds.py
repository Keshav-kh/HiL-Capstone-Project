import time,board
from adafruit_mcp230xx.mcp23017 import MCP23017
m=MCP23017(board.I2C(),address=0x20);pins=(8,9,10,11);bits=[1<<p for p in pins];mask=sum(bits);m.gpio=0;m.iodir=0xFFFF&~mask
try:
 for b in bits:m.gpio=b;time.sleep(2);m.gpio=0;time.sleep(1)
 v=0
 for b in bits:v|=b;m.gpio=v;time.sleep(2)
finally:m.gpio=0;m.iodir=0xFFFF
