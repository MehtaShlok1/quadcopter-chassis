import sys,glob,json,numpy as np,re
for n in sys.argv[1:]:
    i=json.load(open(n+'/info.json'));o={}
    for f in sorted(glob.glob(n+'/postProcessing/*/0/force.dat')):
        a=np.array([[float(v) for v in re.sub('[()]',' ',l).split()] for l in open(f) if l[0]!='#'])
        m=len(a);last=a[int(m*.6):,1:4]*2
        o[f.split('/')[-3]]=(last[:,0].mean(),last[:,0].std(),last[:,2].mean())
    D,s,L=o['all'];q=.5*1.225*i['U']**2;W={'r1':.7513,'r2':.7295}[i['rev']]*9.81
    print(n,'iters',m,'D %.3f sd %.3f L %.3f CdA %.5f Cd %.2f balance tilt %.1f'%(D,s,L,D/q,D/q/i['A'],np.degrees(np.arctan2(D,W-L))),{k[2:]:round(v[0],3) for k,v in o.items() if k!='all'})
