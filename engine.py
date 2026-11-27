import math

def validate_processes(processes):
    if not isinstance(processes,list) or not processes or len(processes)>100: raise ValueError('Provide 1–100 processes')
    out=[]; seen=set()
    for i,p in enumerate(processes):
        pid=str(p.get('pid',f'P{i+1}')).strip()
        if not pid or pid in seen: raise ValueError('Process IDs must be unique and nonempty')
        seen.add(pid)
        a=int(p['arrival']); b=int(p['burst']); priority=int(p.get('priority',1))
        if a<0 or b<=0 or a>100000 or b>100000: raise ValueError('Arrival must be >=0 and burst 1–100000')
        out.append(dict(pid=pid,arrival=a,burst=b,priority=priority,idx=i))
    return out

def scheduling(processes,algorithm='FCFS',quantum=2):
    ps=validate_processes(processes); algorithm=algorithm.upper()
    if algorithm not in ('FCFS','SJF','SRTF','RR','PRIORITY'): raise ValueError('Unsupported scheduling algorithm')
    quantum=int(quantum)
    if quantum<=0: raise ValueError('Quantum must be positive')
    remaining={p['pid']:p['burst'] for p in ps}; first={}; finish={}; timeline=[]; t=0; done=set(); queue=[]; queued=set()
    def append(pid,start,end):
        if end<=start:return
        if timeline and timeline[-1]['pid']==pid and timeline[-1]['end']==start: timeline[-1]['end']=end
        else:timeline.append(dict(pid=pid,start=start,end=end))
    while len(done)<len(ps):
        available=[p for p in ps if p['arrival']<=t and p['pid'] not in done]
        if not available:
            nxt=min(p['arrival'] for p in ps if p['pid'] not in done)
            append('IDLE',t,nxt);t=nxt;continue
        if algorithm=='RR':
            for p in sorted(ps,key=lambda x:(x['arrival'],x['idx'])):
                if p['arrival']<=t and p['pid'] not in done and p['pid'] not in queued:
                    queue.append(p);queued.add(p['pid'])
            if not queue:continue
            p=queue.pop(0);queued.remove(p['pid']);pid=p['pid'];run=min(quantum,remaining[pid]);first.setdefault(pid,t)
            append(pid,t,t+run);t+=run;remaining[pid]-=run
            for q in sorted(ps,key=lambda x:(x['arrival'],x['idx'])):
                if q['arrival']<=t and q['pid'] not in done and q['pid']!=pid and q['pid'] not in queued:
                    queue.append(q);queued.add(q['pid'])
            if remaining[pid]:queue.append(p);queued.add(pid)
            else:done.add(pid);finish[pid]=t
        else:
            if algorithm=='FCFS':key=lambda p:(p['arrival'],p['idx'])
            elif algorithm in ('SJF','SRTF'):key=lambda p:(remaining[p['pid']],p['arrival'],p['idx'])
            else:key=lambda p:(p['priority'],p['arrival'],p['idx'])
            p=min(available,key=key);pid=p['pid'];first.setdefault(pid,t)
            if algorithm=='SRTF':run=1
            else:run=remaining[pid]
            append(pid,t,t+run);t+=run;remaining[pid]-=run
            if remaining[pid]==0:done.add(pid);finish[pid]=t
    rows=[]
    for p in ps:
        pid=p['pid'];tat=finish[pid]-p['arrival'];wt=tat-p['burst'];rt=first[pid]-p['arrival']
        rows.append(dict(pid=pid,arrival=p['arrival'],burst=p['burst'],completion=finish[pid],turnaround=tat,waiting=wt,response=rt))
    n=len(rows);total=sum(p['burst'] for p in ps);makespan=max(finish.values())
    return dict(algorithm=algorithm,timeline=timeline,rows=rows,metrics=dict(avg_waiting=round(sum(r['waiting'] for r in rows)/n,2),avg_turnaround=round(sum(r['turnaround'] for r in rows)/n,2),avg_response=round(sum(r['response'] for r in rows)/n,2),utilization=round(100*total/makespan,2),throughput=round(n/makespan,4),makespan=makespan))

def memory(blocks,processes,algorithm='FIRST'):
    if not isinstance(blocks,list) or not isinstance(processes,list) or not blocks or not processes:raise ValueError('Blocks and processes required')
    b=[int(x) for x in blocks];p=[int(x) for x in processes]
    if len(b)>100 or len(p)>100 or any(x<=0 for x in b+p):raise ValueError('Sizes must be positive; maximum 100 each')
    algorithm=algorithm.upper()
    if algorithm not in ('FIRST','BEST','WORST'):raise ValueError('Unknown allocation strategy')
    free=b[:];assign=[]
    for i,size in enumerate(p):
        fits=[j for j,x in enumerate(free) if x>=size]
        j=(fits[0] if algorithm=='FIRST' else min(fits,key=lambda j:free[j]) if algorithm=='BEST' else max(fits,key=lambda j:free[j])) if fits else None
        if j is not None:free[j]-=size
        assign.append(dict(process=f'P{i+1}',size=size,block=(j+1 if j is not None else None)))
    return dict(algorithm=algorithm,allocations=assign,remaining=free,allocated=sum(x['size'] for x in assign if x['block'] is not None),unallocated=sum(x['block'] is None for x in assign),utilization=round(100*sum(x['size'] for x in assign if x['block'] is not None)/sum(b),2))

def paging(pages,frames,algorithm='FIFO'):
    pages=[int(x) for x in pages];frames=int(frames);algorithm=algorithm.upper()
    if not pages or len(pages)>1000 or frames<1 or frames>100:raise ValueError('Provide 1–1000 references and 1–100 frames')
    if algorithm not in ('FIFO','LRU','OPTIMAL'):raise ValueError('Unknown page replacement algorithm')
    resident=[];order=[];last={};faults=0;trace=[]
    for i,page in enumerate(pages):
        hit=page in resident
        if not hit:
            faults+=1
            if len(resident)==frames:
                if algorithm=='FIFO':victim=order.pop(0)
                elif algorithm=='LRU':victim=min(resident,key=lambda x:last[x])
                else:
                    future=pages[i+1:];victim=max(resident,key=lambda x:future.index(x) if x in future else math.inf)
                resident.remove(victim)
            resident.append(page)
            if algorithm=='FIFO':order.append(page)
        last[page]=i;trace.append(dict(page=page,frames=resident[:],status='HIT' if hit else 'FAULT'))
    return dict(algorithm=algorithm,faults=faults,hits=len(pages)-faults,hit_ratio=round((len(pages)-faults)*100/len(pages),2),trace=trace)

def bankers(available,allocation,maximum):
    av=[int(x) for x in available];al=[[int(x) for x in row] for row in allocation];mx=[[int(x) for x in row] for row in maximum]
    n=len(al);m=len(av)
    if not n or not m or n>50 or m>20 or len(mx)!=n or any(len(row)!=m for row in al+mx):raise ValueError('Matrix dimensions mismatch')
    if any(x<0 for x in av) or any(x<0 for row in al+mx for x in row):raise ValueError('Resources cannot be negative')
    need=[[mx[i][j]-al[i][j] for j in range(m)] for i in range(n)]
    if any(x<0 for row in need for x in row):raise ValueError('Maximum cannot be below allocation')
    work=av[:];finished=[False]*n;seq=[];trace=[]
    while len(seq)<n:
        found=False
        for i in range(n):
            if not finished[i] and all(need[i][j]<=work[j] for j in range(m)):
                before=work[:];work=[work[j]+al[i][j] for j in range(m)];finished[i]=True;seq.append(f'P{i}');trace.append(dict(process=f'P{i}',before=before,after=work[:]));found=True
        if not found:break
    return dict(safe=len(seq)==n,sequence=seq,need=need,trace=trace,unfinished=[f'P{i}' for i in range(n) if not finished[i]])

def disk(requests,head,algorithm='FCFS',disk_size=200,direction='RIGHT'):
    req=[int(x) for x in requests];head=int(head);disk_size=int(disk_size);algorithm=algorithm.upper();direction=direction.upper()
    if not req or len(req)>1000 or disk_size<2 or disk_size>1000000 or any(x<0 or x>=disk_size for x in req+[head]):raise ValueError('Requests/head must be inside disk range')
    if algorithm not in ('FCFS','SSTF','SCAN','CSCAN'):raise ValueError('Unknown disk algorithm')
    if direction not in ('LEFT','RIGHT'):raise ValueError('Direction must be LEFT or RIGHT')
    if algorithm=='FCFS':path=req[:]
    elif algorithm=='SSTF':
        pending=req[:];path=[];cur=head
        while pending:
            idx=min(range(len(pending)),key=lambda i:(abs(pending[i]-cur),pending[i]));cur=pending.pop(idx);path.append(cur)
    else:
        left=sorted((x for x in req if x<head),reverse=True);right=sorted(x for x in req if x>=head)
        if algorithm=='SCAN':
            path=(right+([disk_size-1] if left else [])+left) if direction=='RIGHT' else (left+([0] if right else [])+right)
        else:
            path=(right+([disk_size-1,0] if left else [])+sorted(left)) if direction=='RIGHT' else (left+([0,disk_size-1] if right else [])+sorted(right,reverse=True))
    cur=head;movement=0;trace=[]
    for dest in path:
        distance=abs(dest-cur);movement+=distance;trace.append(dict(start=cur,end=dest,distance=distance));cur=dest
    return dict(algorithm=algorithm,head=head,path=[head]+path,total_movement=movement,average_seek=round(movement/len(req),2),trace=trace)
