"""Offline tool-manifest validation and required-input inspection; not an MCP server."""
def run(data):
    findings=[]; names=set()
    for t in data['tools']:
        if not isinstance(t,dict):
            findings.append({'name':None,'valid':False,'errors':['expected tool object']}); continue
        name=t.get('name'); schema=t.get('inputSchema',{})
        errors=[]
        if not isinstance(schema,dict):
            errors.append('expected object schema'); schema={}
        props=schema.get('properties',{})
        if not isinstance(name,str) or not name or name in names: errors.append('invalid or duplicate name')
        if isinstance(name,str): names.add(name)
        if schema.get('type')!='object' or not isinstance(props,dict):
            if 'expected object schema' not in errors: errors.append('expected object schema')
            props={}
        required=schema.get('required',[])
        if not isinstance(required,list) or any(not isinstance(k,str) or k not in props for k in required): errors.append('invalid required property')
        findings.append({'name':name,'valid':not errors,'errors':errors})
    return findings

if __name__ == '__main__':
    import argparse, json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__ or 'JSON command line tool')
    parser.add_argument('input',nargs='?',default=str(Path(__file__).with_name('example.json')))
    args=parser.parse_args()
    print(json.dumps(run(json.loads(Path(args.input).read_text(encoding='utf-8'))),indent=2,ensure_ascii=False))
