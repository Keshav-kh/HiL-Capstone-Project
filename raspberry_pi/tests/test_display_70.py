import time,board
from adafruit_ht16k33.segments import Seg7x4
d=Seg7x4(board.I2C(),address=0x70,auto_write=False)
try:
 d.brightness=.25
 for value in ('1234','55.5','675'):
  d.fill(0);d.print(value);d.show();print(value);time.sleep(3)
finally:d.fill(0);d.show()
