#!/usr/bin/env python3
# STATUS: TEMPLATE - NOT VALIDATED END-TO-END ON CURRENT REBUILT BOARD.
import json,ssl,time
from datetime import datetime,timezone
import paho.mqtt.client as mqtt
from opcua import Client
ENDPOINT='opc.tcp://127.0.0.1:53530'; BROKER='broker.hivemq.com'; PORT=8883; TOPIC='psu-kqk5924/asherah/opcua/telemetry'
NODES={'rod_position':'ns=5;s=CR_Position','reactor_power':'ns=5;s=RX_ReactorPower','reactor_setpoint':'ns=5;s=CTRL_RXPowerSetpoint','reactor_pressure_pa':'ns=5;s=RX_ReactorPress','fuel_temperature_k':'ns=5;s=RX_FuelTemp','mean_coolant_temperature_k':'ns=5;s=RX_MeanCoolTemp'}
def main():
 m=mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,client_id='asherah-vm-publisher',protocol=mqtt.MQTTv311);m.tls_set(cert_reqs=ssl.CERT_REQUIRED,tls_version=ssl.PROTOCOL_TLS_CLIENT);m.reconnect_delay_set(1,30);m.connect(BROKER,PORT,60);m.loop_start()
 o=Client(ENDPOINT);o.connect();nodes={k:o.get_node(v) for k,v in NODES.items()};seq=0
 try:
  while True:
   if not m.is_connected():time.sleep(1);continue
   seq+=1;p={'schema_version':1,'source':'ASHERAH','sequence':seq,'timestamp':datetime.now(timezone.utc).isoformat()}
   for k,n in nodes.items():p[k]=float(n.get_value())
   p['fuel_temperature_c']=p['fuel_temperature_k']-273.15;p['mean_coolant_temperature_c']=p['mean_coolant_temperature_k']-273.15;p['reactor_pressure_mpa']=p['reactor_pressure_pa']/1e6
   m.publish(TOPIC,json.dumps(p,separators=(',',':')),qos=1).wait_for_publish(10);print(seq,p['reactor_power'],p['fuel_temperature_c']);time.sleep(1)
 except KeyboardInterrupt:pass
 finally:o.disconnect();m.disconnect();m.loop_stop()
if __name__=='__main__':main()
