#!/usr/bin/env python3
"""Universal normalized packet receiver for the current board.
Validated hardware map. Simulator-specific adapters must provide the fields they support.
"""
import json,socket,time,threading
import board
from adafruit_ht16k33.segments import Seg7x4
from adafruit_mcp230xx.mcp23017 import MCP23017
from gpiozero import PWMOutputDevice,TonalBuzzer
from gpiozero.tones import Tone
HOST='192.168.77.2';PORT=5000;STALE=6
POWER=(8,9,10,11);RGB1=(5,6,7);RGB2=(2,4,3)
COLORS={'off':(0,0,0),'red':(1,0,0),'green':(0,1,0),'blue':(0,0,1),'yellow':(1,1,0)}
def clamp(v,a=0,b=100):return max(a,min(b,float(v)))
class HW:
 def __init__(self):
  i=board.I2C();self.d=Seg7x4(i,address=0x70,auto_write=False);self.d.brightness=.25;self.m=MCP23017(i,address=0x20)
  self.pb=[1<<p for p in POWER];self.r1=[1<<p for p in RGB1];self.r2=[1<<p for p in RGB2];self.mask=sum(self.pb+self.r1+self.r2);self.latch=sum(self.r1+self.r2);self.m.gpio=self.latch;self.m.iodir=0xFFFF&~self.mask
  self.f1=PWMOutputDevice(18,frequency=500,initial_value=0);self.f2=PWMOutputDevice(5,frequency=500,initial_value=0);self.b=TonalBuzzer(25,initial_value=None);self.f1r=self.f2r=False;self.last_beep=0
 def bit(self,b,on):self.latch=(self.latch|b) if on else self.latch&~b
 def rgb(self,bits,c):
  for b,on in zip(bits,COLORS[c]):self.bit(b,not bool(on))
  self.m.gpio=self.latch
 def power(self,p):
  for b,t in zip(self.pb,(25,50,75,99)):self.bit(b,p>=t)
  self.m.gpio=self.latch
 def show(self,v):self.d.fill(0);self.d.print(f'{float(v):.1f}');self.d.show()
 def fan(self,f,attr,pct):
  pct=clamp(pct);d=0 if pct<=0 else .30+.45*pct/100
  if d<=0:f.value=0;setattr(self,attr,False);return
  if not getattr(self,attr):f.value=1;time.sleep(.4)
  f.value=d;setattr(self,attr,True)
 def alarm(self,on):
  if not on:self.b.stop();return
  n=time.monotonic()
  if n-self.last_beep<1:return
  self.last_beep=n
  def beep():self.b.play(Tone(880));time.sleep(.12);self.b.stop()
  threading.Thread(target=beep,daemon=True).start()
 def apply(self,p):
  s=p.get('source');power=p.get('reactor_power')
  if power is None:return False
  power=float(power);self.power(power)
  if s=='ANS2':
   self.show(p['cd_temperature_c']);self.rgb(self.r1,'green' if p['sg1_temperature_c']<285 else 'yellow');self.rgb(self.r2,'green' if p['sg2_temperature_c']<285 else 'yellow');self.fan(self.f1,'f1r',clamp(p['turbine_speed']/157.08*100));self.fan(self.f2,'f2r',clamp(p['cc_pump_speed']))
  elif s=='ASHERAH':
   fuel=float(p['fuel_temperature_c']);cool=float(p['mean_coolant_temperature_c']);self.show(fuel);self.rgb(self.r1,'green' if power<50 else 'yellow' if power<80 else 'red');self.rgb(self.r2,'blue' if fuel<400 else 'green' if fuel<550 else 'yellow' if fuel<650 else 'red');self.fan(self.f1,'f1r',clamp(power));self.fan(self.f2,'f2r',clamp((cool-250)/100*100))
  else:print('ARCADE packet received; add final board mapping:',p);return True
  self.alarm(power>100);print(s,p.get('sequence'),power);return True
 def off(self):
  try:self.d.fill(0);self.d.show()
  except OSError:pass
  for b in self.pb:self.bit(b,False)
  for b in self.r1+self.r2:self.bit(b,True)
  try:self.m.gpio=self.latch
  except OSError:pass
  self.f1.value=self.f2.value=0;self.b.stop();self.f1r=self.f2r=False
 def close(self):self.off();self.f1.close();self.f2.close();self.b.close()
def main():
 h=HW();last=None;stale=False
 try:
  with socket.socket() as s:
   s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind((HOST,PORT));s.listen(8);s.settimeout(1);print('Listening',HOST,PORT)
   while True:
    if last and time.monotonic()-last>STALE and not stale:h.off();stale=True;print('STALE: outputs off')
    try:c,a=s.accept()
    except socket.timeout:continue
    c.settimeout(1);buf=''
    with c:
     while True:
      try:x=c.recv(4096)
      except socket.timeout:continue
      if not x:break
      buf+=x.decode(errors='replace')
      while '\n' in buf:
       line,buf=buf.split('\n',1)
       if line.strip() and h.apply(json.loads(line)):last=time.monotonic();stale=False
 except KeyboardInterrupt:pass
 finally:h.close()
if __name__=='__main__':main()
