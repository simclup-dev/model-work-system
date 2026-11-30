"""Parse token usage from Claude Code session transcripts: calls, context size, read/write/output shares.
python3 session_usage.py SESSION.jsonl ..."""
import json,sys,glob,os
SIDECHAIN = os.environ.get('SIDECHAIN') == '1'  # 1 = include subagent transcripts (subagents/agent-*.jsonl)
# weights follow API pricing: input 1, cache write 1h = 2, 5m = 1.25, cache read 0.1, output 5
def load(f):
    seen={};rows=[]
    for l in open(f):
        try:d=json.loads(l)
        except: continue
        if d.get('type')!='assistant' or (d.get('isSidechain') and not SIDECHAIN): continue
        m=d.get('message',{});u=m.get('usage');mid=m.get('id')
        if not u or mid in seen: continue
        seen[mid]=1
        cc=u.get('cache_creation') or {}
        w1h=cc.get('ephemeral_1h_input_tokens',0); w5=cc.get('ephemeral_5m_input_tokens',0)
        if not cc: w1h=u.get('cache_creation_input_tokens',0)
        rows.append(dict(inp=u.get('input_tokens',0),w1h=w1h,w5=w5,r=u.get('cache_read_input_tokens',0),out=u.get('output_tokens',0),model=m.get('model'),ts=d.get('timestamp')))
    return rows
if __name__ == '__main__':
  for f in sys.argv[1:]:
        R=load(f)
        if not R: continue
        ctx=[x['inp']+x['w1h']+x['w5']+x['r'] for x in R]
        eq=lambda x: x['inp']+2*x['w1h']+1.25*x['w5']+0.1*x['r']+5*x['out']
        tot=sum(eq(x) for x in R)
        part=lambda k: sum({'r':0.1*x['r'],'w':2*x['w1h']+1.25*x['w5']+x['inp'],'o':5*x['out']}[k] for x in R)
        over=[i for i,c in enumerate(ctx) if c>200000]
        print(f"{os.path.basename(f)[:8]} calls {len(R)} start ctx {ctx[0]//1000}k max {max(ctx)//1000}k | eq.tokens {tot/1e6:.2f}M: read {part('r')/tot:.0%} write {part('w')/tot:.0%} output {part('o')/tot:.0%} | calls >200k: {len(over)}")
