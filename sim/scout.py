"""What happened on a tape: who got hit by what, when; who crossed; who stood still."""
import sys, json, numpy as np
K="car taxi MICROBUS TUKTUK BUS moto".split()
for p in sys.argv[1:]:
    raw=open(p,"rb").read(); n=int(np.frombuffer(raw[:4],np.uint32)[0]); h=json.loads(raw[4:4+n]); F=np.frombuffer(raw[4+n:],np.float32)
    print("==",p,h["T"]/50,"s",h["meta"])
    for s,S in enumerate(h.get("streets",[])[:2]):
        E=[e for e in h["eps"] if e["s"]==s]; H=[e for e in E if e.get("hit")]
        by={}; 
        for e in H: by[K[e["by"]]]=by.get(K[e["by"]],0)+1
        print(f" street {s}: lanes {S['lanes']} kinds {[K[k] for k in S['kind']]} dir {S['dir']}")
        print("  hits",len(H),by,"crossed",sum(e["end"]==2 for e in E),"fell",sum(e["end"]==3 for e in E),"wandered",sum(e["end"]==4 for e in E))
        t=np.sort([(e["a"]+e["hit"])/50 for e in H]); 
        best=max(((np.sum((t>=x)&(t<x+1.2)),x) for x in t),default=0); print("  biggest second:",best)
        P=lambda e: F[e["off"]:e["off"]+e["n"]*63].reshape(e["n"],9,7)
        g=[(round((e["a"]+e["n"])/50,1),e["who"],round(e["a"]/50,1)) for e in E if e["end"]==2]; print("  crossings (t,who,start):",g[:12])
        far=sorted([(round(float(P(e)[e["hit"],0,0]),1),K[e["by"]],round((e["a"]+e["hit"])/50,1),e["who"]) for e in H],reverse=True)[:6]; print("  got furthest before hit:",far)
        still=[e["who"] for e in E if e["n"]>=h["T"]-1 and P(e)[:,0,0].max()<0]; print("  on the pavement all along:",still)
        xs=[float(P(e)[min(e['n']-1,h['T']-1),0,0]) for e in E if not e.get("hit") and e["a"]+e["n"]>=h["T"]-1]; print("  where everyone is at the end:",np.round(np.sort(xs),1).tolist()[:34])
