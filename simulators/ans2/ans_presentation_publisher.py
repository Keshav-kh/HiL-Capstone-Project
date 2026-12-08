#!/usr/bin/env python3
import json,ssl,time
from datetime import datetime,timezone
import paho.mqtt.client as mqtt
from opcua import Client
ENDPOINT='opc.tcp://10.10.1.10:53530'; BROKER='broker.hivemq.com'; PORT=8883; TOPIC='psu-kqk5924/ans2/opcua/telemetry'
NODES={'sg1_temperature_k':'ns=5;s=SG1_SteamTemp','sg2_temperature_k':'ns=5;s=SG2_SteamTemp','reactor_power':'ns=5;s=RX_ReactorPower','reactor_setpoint':'ns=5;s=CTRL_RXPowerSetpoint','cd_temperature_k':'ns=5;s=CD_CondTemp','turbine_speed':'ns=5;s=TB_Speed','cc_pump_speed':'ns=5;s=CC_PumpSpeed','rod_position':'ns=5;s=CR_Position'}
def mqtt_client():
 c=mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,client_id='ans2-presentation-publisher',protocol=mqtt.MQTTv311); c.tls_set(cert_reqs=ssl.CERT_REQUIRED,tls_version=ssl.PROTOCOL_TLS_CLIENT); c.reconnect_delay_set(1,30); c.connect(BROKER,PORT,60); c.loop_start(); return c
def main():
 m=mqtt_client(); o=Client(ENDPOINT); o.connect(); nodes={k:o.get_node(v) for k,v in NODES.items()}; seq=0
 try:
  while True:
   if not m.is_connected():time.sleep(1);continue
   seq+=1; p={'schema_version':1,'source':'ANS2','station':'01','timestamp':datetime.now(timezone.utc).isoformat(),'sequence':seq}
   for k,n in nodes.items():p[k]=float(n.get_value())
   p['sg1_temperature_c']=p['sg1_temperature_k']-273.15; p['sg2_temperature_c']=p['sg2_temperature_k']-273.15; p['cd_temperature_c']=p['cd_temperature_k']-273.15
   m.publish(TOPIC,json.dumps(p,separators=(',',':')),qos=1).wait_for_publish(10)
   print(f"{seq}: power={p['reactor_power']:.2f} SG1={p['sg1_temperature_c']:.1f} SG2={p['sg2_temperature_c']:.1f} CD={p['cd_temperature_c']:.1f}");time.sleep(1)
 except KeyboardInterrupt:pass
 finally:o.disconnect();m.disconnect();m.loop_stop()
if __name__=='__main__':main()
