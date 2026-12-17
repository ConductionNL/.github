"""Extract the readable conversation of a Claude Code session transcript."""
import json,sys,os
src,out=sys.argv[1],sys.argv[2]
rows=[];first=last=None
with open(src,errors='replace') as h:
    for line in h:
        try:o=json.loads(line)
        except Exception:continue
        ts=o.get('timestamp'); first=first or ts; last=ts or last
        m=o.get('message') or {}
        if o.get('isSidechain'):continue
        role=m.get('role'); c=m.get('content')
        if role=='user':
            if isinstance(c,str): t=c
            else: t='\n'.join(b.get('text','') for b in c or [] if isinstance(b,dict) and b.get('type')=='text')
            if t.strip() and not t.lstrip().startswith(('<system-reminder','<task-notification','<command-')): rows.append('USER: '+t.strip()[:4000])
        elif role=='assistant' and isinstance(c,list):
            t='\n'.join(b.get('text','') for b in c if b.get('type')=='text')
            if t.strip(): rows.append('CLAUDE: '+t.strip()[:3000])
with open(out,'w') as h:
    h.write(f'# session {os.path.basename(src)} {first} .. {last}\n\n'+'\n\n'.join(rows))
