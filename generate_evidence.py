import json
from pathlib import Path
from engine import scheduling,memory,paging,bankers,disk
base=Path(__file__).resolve().parent
inputs=json.loads((base/'sample_inputs.json').read_text())
functions={'scheduling':scheduling,'memory':memory,'paging':paging,'bankers':bankers,'disk':disk}
outputs={name:fn(**inputs[name]) for name,fn in functions.items()}
(base/'sample_output_traces.json').write_text(json.dumps(outputs,indent=2))
print('Generated sample_output_traces.json')
