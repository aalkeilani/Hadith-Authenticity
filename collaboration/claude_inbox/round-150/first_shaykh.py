import re,sys,json,random,fusion_v49e19 as A,fusion_v49e20 as B
random.seed(3)
for b in ('muslim','bukhari','ibnmajah'):
    L=[]
    k=0
    for n,t in B.load_units(b):
        T=B.norm(t); m=re.match(r'و?(?:حدثنا|حدثني|اخبرنا|اخبرني)\s+(\S+)',T)
        c=B.extract_all_chains(t)
        if m and c:
            o=A.extract_all_chains(t); k+=bool(o and m[1] not in o[0][0].split())
            if m[1] not in c[0][0].split() : L.append((n,c[0][0],T[:150].replace('\n',' ')))
    print(b,'first shaykh missing: e19',k,'e20',len(L)); [print('  ',*x) for x in random.sample(L,min(7,len(L)))]