#!/usr/bin/env python3
from opcua import Client,ua
ENDPOINT='opc.tcp://10.10.1.10:53530';seen=set();rows=[]
def props(n):
 out={}
 try:ps=n.get_properties()
 except Exception:return out
 for p in ps:
  try:out[p.get_browse_name().Name]=p.get_value()
  except Exception:pass
 return out
def walk(n):
 k=str(n.nodeid)
 if k in seen:return
 seen.add(k)
 try:clazz=n.get_node_class();name=n.get_browse_name().Name
 except Exception:return
 if clazz==ua.NodeClass.Variable and n.nodeid.NamespaceIndex!=0:
  p=props(n);rows.append((name,k,p.get('EURange'),p.get('InstrumentRange'),p.get('EngineeringUnits')))
 try:children=n.get_children()
 except Exception:children=[]
 for child in children:walk(child)
c=Client(ENDPOINT);c.connect()
try:walk(c.get_objects_node())
finally:c.disconnect()
print('Variables checked:',len(rows));print('With defined ranges:',sum(1 for r in rows if r[2] is not None or r[3] is not None))
for r in rows:
 if r[2] is not None or r[3] is not None:print(r)
