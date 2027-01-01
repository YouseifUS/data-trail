"""List numbers in '-- We found' comments that do not appear in any query output so far. Input: output of psql -a."""
import re,sys
num=lambda s:{x.replace(',','').rstrip('.') for x in re.findall(r'(?<![\w-])\d[\d,]*\.?\d*',s)}
seen=set(); out=[]; inside=False; total=0
def variants(seen): 
    v=set(seen)
    for x in seen:
        try: f=float(x)
        except: continue
        v|={f'{f:.0f}',f'{f:.1f}',f'{f:.2f}',str(int(f))}
    return v
for l in open(sys.argv[1]):
    if l.startswith('--') :
        if re.match(r'-- (We found|Answer)',l): inside=True
        elif re.match(r'-- (Next|\d+\.\d|=|Chapter|Why)',l): inside=False
        if inside:
            n=num(l); total+=len(n); m=n-variants(seen)
            if m: out.append((sorted(m),l.strip()))
    else: seen|=num(l)
print('numbers in findings:',total,'| not directly in an output:',sum(len(m) for m,_ in out))
for m,l in out: print(m,l)
