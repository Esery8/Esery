import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
import hashlib
L=json.load(open(S+"/raw/misc/trail/list.json"))
for o in L:
    if o['y']==2027 and o['detail']:
        try: fetch(o['detail'],S+"/raw/misc/trail/detail",key=hashlib.sha1(o['detail'].encode()).hexdigest()[:16],delay=0.3)
        except Exception as e: print("ERR",o['detail'],e,flush=True)
print("done")
