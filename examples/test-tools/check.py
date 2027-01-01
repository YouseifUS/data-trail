import re,sys,pathlib,yaml
ok={'name','description','argument-hint','arguments','disable-model-invocation'}
for p in sorted(pathlib.Path(sys.argv[1]).glob('*/SKILL.md')):
    t=p.read_text(); fm,body=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S).groups(); d=yaml.safe_load(fm)
    links=re.findall(r'\]\(([^)]+)\)',body)
    print(p.parent.name, d, '| unknown:',set(d)-ok,'| name ok:',d['name']==p.parent.name,'| dmi:',d['disable-model-invocation'] is True,
      '| broken links:',[l for l in links if not (p.parent/l).exists()],'| unlinked files:',[f.name for f in p.parent.iterdir() if f.name!='SKILL.md' and f.name not in links],
      '| $:',re.findall(r'\$\S+',body),'| bang:',re.findall(r'(?:^|\s)!`',body),'\n')
