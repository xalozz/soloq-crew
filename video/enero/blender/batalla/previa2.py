import sys,subprocess,math; sys.path.insert(0,"."); from bat import C3
D,E,M=sys.argv[1:4]; g=["vaca","arcane","tresh","fizzv","heimer","abeja","diana","cho"]; L=[(m,C3[2+i],C3[3+i]) for i,m in enumerate(g)]+[("ruge",105.2,106.22),("corren",106.22,107.2),("sale",104.24,105.2),("espaldas",103.24,104.24),("tiembla",102.24,103.24)]+[("ojos",101.24+.25*i,101.24+.25*(i+1)) for i in range(4)]
fr=lambda a,b:[str(f) for f in range(3036,3340) if a-1e-6<=f/30<b-1e-6]
Q=sys.argv[4].split(',')
for p,a,b in [x for q in Q for x in L if x[0]==q]: print(p,flush=True); subprocess.run(["bash","bat2.sh",p,D,E,M,*fr(a,b)])
if "fin" in Q: subprocess.run(["bash","emb.sh",D,E,M,*[str(f) for f in range(3295,3333)]])
