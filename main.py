import os
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'
def solve(board, M):
    R=len(board); C=len(board[0])
    idx={}
    digits=[]
    for r in range(R):
        for c in range(C):
            ch=board[r][c]
            if ch=='?': idx[(r,c)]=len(idx)
            elif ch.isdigit(): digits.append((r,c,int(ch)))
    if not idx: return 0,0
    cons=[]; frontier=set()
    for r,c,d in digits:
        cells=[]
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                if dr or dc:
                    q=(r+dr,c+dc)
                    if q in idx: cells.append(idx[q])
        if cells: cons.append((d,cells))
        frontier.update(cells)
    frontier=sorted(frontier)
    fpos={u:i for i,u in enumerate(frontier)}
    fcons=[(d,[fpos[u] for u in cells]) for d,cells in cons]
    n_free=len(idx)-len(frontier)
    # connected components of frontier via shared constraints
    parent=list(range(len(frontier)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for _,cells in fcons:
        for p in cells[1:]: parent[find(p)]=find(cells[0])
    comps={}
    for p in range(len(frontier)): comps.setdefault(find(p), []).append(p)
    comp_cons={}
    for d,cells in fcons: comp_cons.setdefault(find(cells[0]), []).append((d,cells))
    # enumerate each component: count -> (and_mask, or_mask) over local cell bits
    comp_data=[]  # list of (local_positions, {count: (and_mask, or_mask)})
    for root, members in comps.items():
        deg=[0]*len(frontier)
        for d,cells in comp_cons[root]:
            for p in cells: deg[p]+=1
        members.sort(key=lambda p:-deg[p])
        local={p:i for i,p in enumerate(members)}
        lc=[(d,[local[p] for p in cells]) for d,cells in comp_cons[root]]
        cell_cons=[[] for _ in members]
        for ci,(_,cells) in enumerate(lc):
            for p in cells: cell_cons[p].append(ci)
        need=[d for d,_ in lc]; left=[len(cells) for _,cells in lc]
        assign=[-1]*len(members)
        by_count={}
        lo=max(0, M-n_free-(len(frontier)-len(members))); hi=min(M, len(members))
        full=(1<<len(members))-1
        class Done(Exception): pass
        pending=set(range(lo, hi+1))
        def record(mines, m):
            if mines in by_count:
                a,o=by_count[mines]; by_count[mines]=(a & m, o | m)
            else: by_count[mines]=(m, m)
            if mines in pending and by_count[mines]==(0, full): pending.discard(mines)
            if not pending: raise Done
        def set_cell(p, v, trail, stack):
            # returns False on contradiction; pushes (p, undo) entries
            assign[p]=v; trail.append(p)
            for ci in cell_cons[p]:
                need[ci]-=v; left[ci]-=1; stack.append(ci)
            return all(need[ci]>=0 and need[ci]<=left[ci] for ci in cell_cons[p])
        def propagate(stack, trail):
            # stack: constraint indices to inspect; forces cells, queues new ones
            seen=set()
            while stack:
                ci=stack.pop()
                if ci in seen: continue
                seen.add(ci)
                if need[ci]<0 or need[ci]>left[ci]: return False
                if left[ci]==0: continue
                force=None
                if need[ci]==0: force=0
                elif need[ci]==left[ci]: force=1
                if force is None: continue
                for p in lc[ci][1]:
                    if assign[p]==-1:
                        if not set_cell(p, force, trail, stack): return False
            return True
        def rec(mines, assigned, mask=0):
            if assigned==len(members):
                record(mines, mask)
                return
            if mines>hi or mines+(len(members)-assigned)<lo: return
            p=-1; best=-1
            for i in range(len(members)):
                if assign[i]==-1 and len(cell_cons[i])>best: best=len(cell_cons[i]); p=i
            for v in (0,1):
                trail=[]; stack=[]
                if set_cell(p, v, trail, stack) and propagate(stack, trail):
                    nmask=mask; added=0
                    for q in trail:
                        if assign[q]: nmask|=1<<q; added+=1
                    rec(mines + added, assigned+len(trail), nmask)
                for q in trail:
                    for ci in cell_cons[q]:
                        need[ci]+=assign[q]; left[ci]+=1
                    assign[q]=-1
        try: rec(0,0)
        except Done: pass
        comp_data.append((members, by_count))
    # DP over components: achievable frontier mine totals
    reachable={0}
    for _,by_count in comp_data:
        reachable={t+k for t in reachable for k in by_count if t+k<=M}
    if not reachable: return 0,0
    good_totals={t for t in reachable if M-n_free<=t<=M}
    nm=ns=0
    for members,by_count in comp_data:
        # counts of this component usable in some good total
        others={0}
        for m2,bc2 in comp_data:
            if m2 is members: continue
            others={t+k for t in others for k in bc2 if t+k<=M}
        usable={k for k in by_count if any(k+o in good_totals for o in others)}
        if not usable: continue
        for i in range(len(members)):
            if all((by_count[k][0]>>i)&1 for k in usable): nm+=1
            if all(not ((by_count[k][1]>>i)&1) for k in usable): ns+=1
    if n_free:
        if good_totals=={M-n_free}: nm+=n_free
        elif good_totals=={M}: ns+=n_free
    return nm, ns
os.makedirs(O,exist_ok=True)
for f in sorted(os.listdir(I)):
    if not f.endswith('.in'): continue
    lines=open(I+'/'+f).read().splitlines()
    out=[]; idx=1; T=int(lines[0].split()[0])
    for _ in range(T):
        hdr=lines[idx].split(); idx+=1
        R,C,M=int(hdr[0]),int(hdr[1]),int(hdr[2])
        board=lines[idx:idx+R]; idx+=R
        nm,ns=solve(board,M)
        out.append(f'{nm} {ns}')
    open(O+'/'+f[:-3]+'.out','w').write('\n'.join(out)+'\n')
