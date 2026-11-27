#!/usr/bin/env bash
set -euo pipefail
python3 - <<'PYINFO'
import json,os,platform,shutil
try:
    load=os.getloadavg()[0]
except OSError:load=None
mem={}
try:
    with open('/proc/meminfo') as f:
        for line in f:
            key,value=line.split(':',1)
            if key in ('MemTotal','MemAvailable'):mem[key]=int(value.strip().split()[0])
except OSError:pass
usage=shutil.disk_usage('/')
print(json.dumps({'platform':platform.system(),'kernel':platform.release(),'cpus':os.cpu_count(),'load_1m':load,'memory_total_mb':round(mem.get('MemTotal',0)/1024,1),'memory_available_mb':round(mem.get('MemAvailable',0)/1024,1),'disk_total_gb':round(usage.total/1024**3,1),'disk_free_gb':round(usage.free/1024**3,1)}))
PYINFO
