"""Run the paper's one-bus co-design across Tables II–VI using the public case protocol."""
from pathlib import Path
import json
from onebus_codesign import search

def run():
    cfg=json.loads((Path(__file__).parent/'protocol.json').read_bytes())
    answer=[]
    for test in cfg['onebus_cases']:
        par={**cfg['table_I'],**test.get('changes',{})}
        result,_=search(par,test['half_widths'],cfg['design_settings'])
        answer.append(dict(case=test['name'],table=test['table'],published_V=test['published_V'],inputs=par,
                           half_widths=test['half_widths'],design=result))
    return answer
if __name__=='__main__':print(json.dumps(run(),indent=2))
