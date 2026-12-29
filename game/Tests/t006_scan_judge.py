# Judges the numbers that t006_scan_test.py writes: door jambs, where a player can walk, islands nobody can reach.
import sys
import csv,collections,json,math
T='C:/src/a8_freeform_unreal/DelveDeeperTest/'
D=list(csv.reader(open(T+'Tests/t006_scan_doors.csv')))
print('jamb pairs',collections.Counter((r[4],r[7],r[9]) for r in D).most_common(12))
odd={r[0] for r in D if r[7]!='98' or r[9]!='98'}; print('odd doors',sorted(odd))
for r in D:
    if r[0] in odd and r[6]=='0': print(r)
G={}
for r in csv.reader(open(T+'Tests/t006_scan_grid.csv')): G[(int(float(r[0]))//50,int(float(r[1]))//50)]=r
print('floor z',collections.Counter(r[2] for r in G.values()).most_common(12))
print('blockers',collections.Counter(r[4].split(':')[-1] for r in G.values()).most_common(8))
def ok(c):
    r=G.get(c)
    if not r or r[2]=='none': return False
    if r[4]=='free': return True
    return 'FloorDoor' in r[4]
def flood(ok,s):
    q=collections.deque([s]);seen={s}
    while q:
        x,y=q.popleft()
        for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if n not in seen and ok(n): seen.add(n);q.append(n)
    return seen
s=min((c for c in G if ok(c)),key=lambda c:abs(c[0]*50+25-5600)+abs(c[1]*50+25+100))
R=flood(ok,s); W={c for c in G if ok(c)}
print('start',s,'reached',len(R),'of standable',len(W))
left=W-R; comps=[]
while left:
    c=next(iter(left)); k=flood(lambda n:n in W,c); comps.append(k); left-=k
for k in sorted(comps,key=len,reverse=True)[:25]:
    xs=[c[0]*50+25 for c in k]; ys=[c[1]*50+25 for c in k]
    print('island',len(k),'x',min(xs),max(xs),'y',min(ys),max(ys),'z',collections.Counter(G[c][2] for c in k).most_common(3))
print('reached no ceiling',[(c[0]*50+25,c[1]*50+25) for c in R if G[c][5]=='none'][:40], sum(G[c][5]=='none' for c in R))
e=sorted((c[0]*50+25,c[1]*50+25) for c in R if -700<c[1]*50 <10800 and -700<c[0]*50<10700 and any(G.get((c[0]+a,c[1]+b),[0,0,'none'])[2]=='none' for a,b in((1,0),(-1,0),(0,1),(0,-1))))
print('spots a player reaches with no floor beside them:',e)
