#!/usr/bin/env python3
import json, socket, ssl
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

BROKER='broker.hivemq.com'; PORT=8883
TOPIC='psu-kqk5924/+/opcua/telemetry'
PI_HOST='192.168.77.2'; PI_PORT=5000

class Pi:
    def __init__(self): self.sock=None
    def connect(self):
        self.close(); self.sock=socket.create_connection((PI_HOST,PI_PORT),timeout=5); self.sock.settimeout(10)
        print(f'Pi connected: {PI_HOST}:{PI_PORT}')
    def send(self,p):
        data=(json.dumps(p,separators=(',',':'),allow_nan=False)+'\n').encode()
        if self.sock is None:self.connect()
        try:self.sock.sendall(data)
        except OSError:self.connect(); self.sock.sendall(data)
    def close(self):
        if self.sock:
            try:self.sock.close()
            except OSError:pass
        self.sock=None
pi=Pi(); count=0

def detect(p,t):
    s=str(p.get('source','')).strip().upper()
    if s=='ANS 2.0':s='ANS2'
    if s in {'ANS2','ASHERAH','ARCADE'}:return s
    t=t.lower()
    for key,name in [('/ans2/','ANS2'),('/asherah/','ASHERAH'),('/arcade/','ARCADE')]:
        if key in t:return name
    return 'UNKNOWN'

def on_connect(c,u,f,rc,props):
    if rc==0:c.subscribe(TOPIC,qos=1); print('Subscribed:',TOPIC)
    else:print('MQTT connect failed:',rc)

def on_message(c,u,m):
    global count
    try:
        p=json.loads(m.payload.decode())
        if not isinstance(p,dict):return
        source=detect(p,m.topic)
        if source=='UNKNOWN':return
        p=dict(p); p['source']=source; p['relay']={'name':'Windows-Universal-Ethernet-Relay','forwarded_at':datetime.now(timezone.utc).isoformat(),'mqtt_topic':m.topic,'destination':f'{PI_HOST}:{PI_PORT}'}
        pi.send(p); count+=1; print(f'Forwarded {count} | {source} | power={p.get("reactor_power")}')
    except Exception as e:print('Relay error:',e)

def main():
    c=mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,client_id='windows-universal-ethernet-relay',protocol=mqtt.MQTTv311)
    c.tls_set(cert_reqs=ssl.CERT_REQUIRED,tls_version=ssl.PROTOCOL_TLS_CLIENT); c.on_connect=on_connect; c.on_message=on_message; c.reconnect_delay_set(1,30)
    try:pi.connect(); c.connect(BROKER,PORT,60); c.loop_forever(retry_first_connection=True)
    except KeyboardInterrupt:print('Stopping relay')
    finally:
        try:c.disconnect()
        except Exception:pass
        pi.close()
if __name__=='__main__':main()
