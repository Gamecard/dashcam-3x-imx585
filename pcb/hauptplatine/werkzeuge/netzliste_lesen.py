# SPDX-License-Identifier: GPL-3.0-or-later
import re,sys
def lese(pfad):
    t=open(pfad).read()
    tok=re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+',t)
    def bau(i):
        l=[]
        while i<len(tok):
            x=tok[i]
            if x=="(":
                s,i=bau(i+1); l.append(s)
            elif x==")": return l,i+1
            else:
                l.append(x[1:-1] if x.startswith('"') else x); i+=1
        return l,i
    baum,_=bau(0); baum=baum[0]
    def f(k,n): return [x for x in k if isinstance(x,list) and x and x[0]==n]
    teile={}
    for c in f(f(baum,"components")[0],"comp"):
        d={x[0]:x[1] for x in c[1:] if isinstance(x,list) and len(x)==2 and isinstance(x[1],str)}
        fl={}
        for fe in f(f(c,"fields")[0],"field") if f(c,"fields") else []:
            fl[f(fe,"name")[0][1]]=fe[-1] if isinstance(fe[-1],str) else ""
        d["felder"]=fl; teile[d["ref"]]=d
    netze={}
    for n in f(f(baum,"nets")[0],"net"):
        name=f(n,"name")[0][1]
        netze[name]=[(f(k,"ref")[0][1],f(k,"pin")[0][1],(f(k,"pinfunction") or [[0,""]])[0][1]) for k in f(n,"node")]
    return teile,netze
if __name__=="__main__":
    teile,netze=lese(sys.argv[1])
    for n in sys.argv[2:]:
        for name,kn in netze.items():
            if re.fullmatch(n,name):
                print(name,":"," ".join(f"{r}.{p}({fn})[{teile[r]['value']}]" for r,p,fn in kn)); print()
