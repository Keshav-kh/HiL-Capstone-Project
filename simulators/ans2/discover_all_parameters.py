#!/usr/bin/env python3
from opcua import Client,ua
ENDPOINT='opc.tcp://10.10.1.10:53530';OUT='ans2_parameters.txt';seen=set();rows=[]
def walk(n,path='Objects'):
 key=str(n.nodeid)
 if key in seen:return
 seen.add(key)
 try:name=n.get_browse_name().Name;clazz=n.get_node_class()
 except Exception:return
 here=f'{path}/{name}'
 if clazz==ua.NodeClass.Variable and n.nodeid.NamespaceIndex!=0:
  try:value=n.get_value()
  except Exception as e:value=f'<read error: {e}>'
  rows.append((name,str(n.nodeid),n.nodeid.NamespaceIndex,here,value))
 try:children=n.get_children()
 except Exception:children=[]
 for child in children:walk(child,here)
c=Client(ENDPOINT);c.connect()
try:walk(c.get_objects_node())
finally:c.disconnect()
rows.sort(key=lambda x:(x[2],x[0].lower(),x[1]))
with open(OUT,'w',encoding='utf-8') as f:
 f.write(f'ANS 2.0 PARAMETERS\nEndpoint: {ENDPOINT}\nTotal: {len(rows)}\n\n')
 for i,(name,node,ns,path,value) in enumerate(rows,1):f.write(f'{i}. {name}\n   Node ID: {node}\n   Namespace: {ns}\n   Path: {path}\n   Current value: {value}\n\n')
print(f'Wrote {len(rows)} parameters to {OUT}')
