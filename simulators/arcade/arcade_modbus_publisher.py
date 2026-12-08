#!/usr/bin/env python3
# STATUS: REFERENCE/TEMPLATE - NOT VALIDATED END-TO-END ON CURRENT REBUILT BOARD.
"""ARCADE Modbus reader retained from the earlier host workflow.
Verify PLC host/ports/registers against the active ARCADE deployment before use.
"""
import json,struct,time,ssl
from datetime import datetime,timezone
import paho.mqtt.client as mqtt
from pymodbus.client import ModbusTcpClient
BROKER='broker.hivemq.com'; MQTT_PORT=8883; TOPIC='psu-kqk5924/arcade/opcua/telemetry'
PARAMS={
 'sg1_pressure':('127.0.0.1',15015,2052),
 'sg2_pressure':('127.0.0.1',15015,2054),
 'reactor_power':('127.0.0.1',15015,2056),
 'rc1_pump_flow':('127.0.0.1',15010,2052),
}
def read_float(host,port,address):
 c=ModbusTcpClient(host,port=port,timeout=3)
 try:
  if not c.connect():raise ConnectionError(f'{host}:{port}')
  r=c.read_holding_registers(address=address,count=2,slave=1)
  if r.isError():raise RuntimeError(r)
  return struct.unpack('>f',struct.pack('>HH',*r.registers))[0]
 finally:c.close()
def main():
 m=mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,client_id='arcade-modbus-publisher');m.tls_set(cert_reqs=ssl.CERT_REQUIRED);m.connect(BROKER,MQTT_PORT,60);m.loop_start();seq=0
 try:
  while True:
   seq+=1;p={'schema_version':1,'source':'ARCADE','sequence':seq,'timestamp':datetime.now(timezone.utc).isoformat()}
   for name,(h,port,a) in PARAMS.items():p[name]=read_float(h,port,a)
   m.publish(TOPIC,json.dumps(p,separators=(',',':')),qos=1);print(p);time.sleep(1)
 except KeyboardInterrupt:pass
 finally:m.disconnect();m.loop_stop()
if __name__=='__main__':main()
