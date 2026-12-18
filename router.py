"""Pure provider-agnostic routing policy; no network or credentials."""
import argparse,json,math,statistics,time
from pathlib import Path
MIN_TASKS=10
MAX_TASKS=40
WINDOW=7*86400
GAIN=.20
def scores(samples,now):
    grouped={}
    for s in samples:
        if not isinstance(s,dict):continue
        route=s.get("route");task=s.get("task");at=s.get("at");sec=s.get("seconds");ok=s.get("ok")
        if not isinstance(route,str) or not isinstance(task,str) or not all(type(v) in (float,int) and math.isfinite(v) for v in (at,sec)) or not 0<=now-at<=WINDOW or not 0<=sec<=120 or type(ok) is not bool:continue
        g=grouped.setdefault(route,{})
        if task not in g or g[task]["at"]<at:g[task]=s
    result={}
    for route,g in grouped.items():
        rows=sorted(g.values(),key=lambda x:x["at"],reverse=True)[:MAX_TASKS]
        n=len(rows);ok=sum(x["ok"] for x in rows);rate=(ok+1)/(n+2)
        result[route]={"samples":n,"qualified":n>=MIN_TASKS,"score":(statistics.mean(x["seconds"] for x in rows)+5*(1-rate))/rate}
    return result
def rank(routes,evidence):
    result=list(routes);slots=[i for i,r in enumerate(result) if evidence.get(r["id"],{}).get("qualified") is True]
    ranked=[result[i] for i in slots]
    for i in range(1,len(ranked)):
        j=i
        while j>0 and evidence[ranked[j]["id"]]["score"]<evidence[ranked[j-1]["id"]]["score"]*(1-GAIN):
            ranked[j-1],ranked[j]=ranked[j],ranked[j-1];j-=1
    for i,r in zip(slots,ranked):result[i]=r
    return result
def plan(routes,samples,now,budget,local_only=False,capability=None):
    if type(budget) is not int or budget<0:raise ValueError("invalid budget")
    if type(local_only) is not bool or capability is not None and not isinstance(capability,str):raise ValueError("invalid policy")
    if not isinstance(routes,list) or not isinstance(samples,list):raise ValueError("invalid arrays")
    seen=set();eligible=[];excluded=[]
    for r in routes:
        if not isinstance(r,dict) or not isinstance(r.get("id"),str) or not r["id"] or r["id"] in seen:raise ValueError("invalid or duplicate route")
        ident=r["id"];seen.add(ident);cost=r.get("max_cost_micro");until=r.get("cooldown_until",0);caps=r.get("capabilities",[])
        reason=None
        if type(r.get("local")) is not bool or type(cost) is not int or cost<0 or type(until) not in (int,float) or not math.isfinite(until) or not isinstance(caps,list) or not all(isinstance(x,str) for x in caps):reason="UNKNOWN_POLICY"
        elif local_only and not r["local"]:reason="LOCAL_ONLY"
        elif capability and capability not in caps:reason="CAPABILITY_MISSING"
        elif until>now:reason="COOLDOWN"
        elif cost>budget:reason="BUDGET"
        if reason:excluded.append({"id":ident,"reason":reason})
        else:eligible.append(r)
    evidence=scores(samples,now);ordered=rank(eligible,evidence);remaining=budget;attempts=[]
    for r in ordered:
        cost=r["max_cost_micro"]
        if cost>remaining:excluded.append({"id":r["id"],"reason":"FALLBACK_BUDGET"})
        else:
            remaining-=cost;attempts.append({"id":r["id"],"max_cost_micro":cost})
    return {"attempt_plan":attempts,"excluded":excluded,"planned_upper_bound_micro":budget-remaining,"remaining_micro":remaining,"evidence":evidence,"provider_calls":0,"reservation_committed":False}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("config",type=Path);p.add_argument("--now",type=float);a=p.parse_args()
    try:
        with a.config.open("rb") as f:raw=f.read(4194305)
        if len(raw)>4194304:raise ValueError("input too large")
        d=json.loads(raw);now=time.time() if a.now is None else a.now
        if not isinstance(d,dict) or not math.isfinite(now):raise ValueError("invalid input")
        result=plan(d["routes"],d.get("samples",[]),now,d["budget_micro"],d.get("local_only",False),d.get("capability"))
    except (OSError,ValueError,TypeError,KeyError):
        print(json.dumps({"status":"INVALID_INPUT","provider_calls":0}));return 3
    print(json.dumps(result,indent=2));return 0 if result["attempt_plan"] else 2
if __name__=="__main__":raise SystemExit(main())
