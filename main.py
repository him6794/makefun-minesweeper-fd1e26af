import os
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'

class _Done(Exception): pass

def _enum_component(n, cons, lo, hi):
    """Enumerate all assignments of n cells satisfying cons.
    cons: list of (need, left, tuple(local cell indices)); need/left are the
    current remaining values. Returns by_count: {mine_total: (and_mask, or_mask)}
    with masks over local indices 0..n-1 (bit=1 in and_mask iff cell is a mine
    in every solution with that total; or_mask iff in some solution)."""
    cell_cons=[[] for _ in range(n)]
    for ci,(_,_,cells) in enumerate(cons):
        for p in cells: cell_cons[p].append(ci)
    need=[c[0] for c in cons]; left=[c[1] for c in cons]
    assign=[-1]*n
    by_count={}
    full=(1<<n)-1
    pending=set(range(lo, hi+1))
    def record(mines, m):
        if mines in by_count:
            a,o=by_count[mines]; by_count[mines]=(a & m, o | m)
        else: by_count[mines]=(m, m)
        if mines in pending and by_count[mines]==(0, full): pending.discard(mines)
        if not pending: raise _Done
    vis=[0]*len(cons); vis_gen=[0]
    def set_cell(p, v, trail, stack):
        assign[p]=v; trail.append(p)
        ccp=cell_cons[p]
        for ci in ccp:
            need[ci]-=v; left[ci]-=1; stack.append(ci)
        for ci in ccp:
            if not 0<=need[ci]<=left[ci]: return False
        return True
    def propagate(stack, trail):
        vis_gen[0]+=1; g=vis_gen[0]
        while stack:
            ci=stack.pop()
            if vis[ci]==g: continue
            vis[ci]=g
            if not 0<=need[ci]<=left[ci]: return False
            if left[ci]==0: continue
            force=None
            if need[ci]==0: force=0
            elif need[ci]==left[ci]: force=1
            if force is None: continue
            for p in cons[ci][2]:
                if assign[p]==-1:
                    if not set_cell(p, force, trail, stack): return False
        return True
    def rec(mines, assigned, mask=0, did_prop=False, start=0):
        if assigned==n:
            record(mines, mask)
            return
        if mines>hi or mines+(n-assigned)<lo: return
        if not did_prop:
            for p in range(start, n):
                if assign[p]==-1: break
            else:
                return
            for v in (0,1):
                trail=[]; stack=[]
                if set_cell(p, v, trail, stack) and propagate(stack, trail):
                    nmask=mask; added=0
                    for q in trail:
                        if assign[q]: nmask|=1<<q; added+=1
                    rec(mines+added, assigned+len(trail), nmask, len(trail)>1, p+1)
                for q in trail:
                    _v=assign[q]
                    for ci in cell_cons[q]:
                        need[ci]+=_v; left[ci]+=1
                    assign[q]=-1
            return
        rem=[i for i in range(n) if assign[i]==-1]
        if len(rem)>=8:
            # try splitting remaining cells into independent groups
            parent={i:i for i in rem}
            def find(x):
                while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
                return x
            for _,_,cells in cons:
                u=[q for q in cells if assign[q]==-1]
                for q in u[1:]: parent[find(q)]=find(u[0])
            groups={}
            for i in rem: groups.setdefault(find(i), []).append(i)
            if len(groups)>1:
                total_rem=len(rem)
                cur={0:(0,0)}  # sub_total -> (and_mask, or_mask) over local indices
                for group in groups.values():
                    gset=set(group)
                    # sub_cons: constraints whose unassigned cells lie in this group
                    sub_raw=[]
                    for cidx,(_,_,cells) in enumerate(cons):
                        if left[cidx]<=0: continue
                        u=[q for q in cells if assign[q]==-1]
                        if u and all(q in gset for q in u):
                            sub_raw.append((need[cidx], left[cidx], u))
                    # sort group by degree (within sub_cons) for good branching
                    deg={q:0 for q in group}
                    for _,_,u in sub_raw:
                        for q in u: deg[q]+=1
                    group_sorted=sorted(group, key=lambda q:-deg[q])
                    glocal={q:i for i,q in enumerate(group_sorted)}
                    sub_cons=[(nd, lf, tuple(glocal[q] for q in u)) for nd,lf,u in sub_raw]
                    lo_sub=max(0, lo-mines-(total_rem-len(group)))
                    hi_sub=min(len(group), hi-mines)
                    sub_by=_enum_component(len(group_sorted), sub_cons, lo_sub, hi_sub)
                    new={}
                    for c1,(a1,o1) in cur.items():
                        for c2,(a2,o2) in sub_by.items():
                            # map sub-local masks to parent-local via group_sorted
                            ma=mo=0
                            mm=a2
                            while mm:
                                b=mm & -mm; j=b.bit_length()-1; mm^=b; ma|=1<<group_sorted[j]
                            mm=o2
                            while mm:
                                b=mm & -mm; j=b.bit_length()-1; mm^=b; mo|=1<<group_sorted[j]
                            a=a1|ma; o=o1|mo
                            if c1+c2 in new:
                                pa,po=new[c1+c2]; new[c1+c2]=(pa & a, po | o)
                            else: new[c1+c2]=(a,o)
                    cur=new
                    if not cur: break
                if cur:
                    for st,(a,o) in cur.items():
                        total=mines+st
                        if lo<=total<=hi:
                            m_and=mask|a; m_or=mask|o
                            if total in by_count:
                                pa,po=by_count[total]; by_count[total]=(pa & m_and, po | m_or)
                            else: by_count[total]=(m_and, m_or)
                            if total in pending and by_count[total]==(0, full): pending.discard(total)
                if not pending: raise _Done
                return
        # branch on the unassigned cell in the most constraints
        p=rem[0]
        if len(rem)<3: pass
        else:
         bd=-1
         for q in rem:
            if len(cell_cons[q])<=bd: continue
            d=0
            for ci in cell_cons[q]:
                if left[ci]>0: d+=1
            if d>bd: bd=d; p=q
        for v in (0,1):
            trail=[]; stack=[]
            if set_cell(p, v, trail, stack) and propagate(stack, trail):
                nmask=mask; added=0
                for q in trail:
                    if assign[q]: nmask|=1<<q; added+=1
                rec(mines+added, assigned+len(trail), nmask, len(trail)>1)
            for q in trail:
                _v=assign[q]
                for ci in cell_cons[q]:
                    need[ci]+=_v; left[ci]+=1
                assign[q]=-1
    try: rec(0,0)
    except _Done: pass
    return by_count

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
    comp_data=[]  # list of (local_positions, {count: (and_mask, or_mask)})
    for root, members in comps.items():
        deg=[0]*len(frontier)
        for d,cells in comp_cons[root]:
            for p in cells: deg[p]+=1
        members.sort(key=lambda p:-deg[p])
        local={p:i for i,p in enumerate(members)}
        lc=[(d, len(cells), tuple(local[p] for p in cells)) for d,cells in comp_cons[root]]
        lo=max(0, M-n_free-(len(frontier)-len(members))); hi=min(M, len(members))
        by_count=_enum_component(len(members), lc, lo, hi)
        comp_data.append((members, by_count))
    # DP over components: achievable frontier mine totals
    reachable={0}
    for _,by_count in comp_data:
        reachable={t+k for t in reachable for k in by_count if t+k<=M}
    if not reachable: return 0,0
    good_totals={t for t in reachable if M-n_free<=t<=M}
    # prefix/suffix achievable-total sets, so each component's "others" is one convolution
    pref=[{0}]
    for _,bc in comp_data:
        pref.append({t+k for t in pref[-1] for k in bc if t+k<=M})
    suff=[None]*(len(comp_data)+1); suff[len(comp_data)]={0}
    for j in range(len(comp_data)-1, -1, -1):
        suff[j]={t+k for t in suff[j+1] for k in comp_data[j][1] if t+k<=M}
    nm=ns=0
    for ci,(members,by_count) in enumerate(comp_data):
        others={t+k for t in pref[ci] for k in suff[ci+1] if t+k<=M}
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
