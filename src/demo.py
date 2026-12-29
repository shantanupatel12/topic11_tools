"""Command-line demonstrations for Topic 11."""
import argparse, json
from .toolkit import Runner, Tool, TokenBucket, ToolError
from . import shop

def make_runner(dry_run=False, approve=lambda n,a: True):
    tools=[
      Tool("find_order",shop.find_order,{"customer_id":str}),
      Tool("refund",shop.refund,{"order_id":str,"amount":int},True,preview=shop.preview_refund)
    ]
    return Runner(tools,dry_run=dry_run,approve=approve,run_id="topic11-demo")

def main():
    p=argparse.ArgumentParser(); p.add_argument("task",choices=["contract","dryrun","approval","ratelimit","chain","guardrails","agent"])
    p.add_argument("--ask",action="store_true"); a=p.parse_args()
    if a.task=="contract":
        print(json.dumps([{"name":"find_order","side_effect":False},{"name":"refund","side_effect":True,"approval_required":True}],indent=2)); return
    if a.task=="dryrun":
        print(make_runner(True).invoke("refund",{"order_id":"ORD-1001","amount":300})); return
    if a.task=="approval":
        approve=(lambda n,args: input(f"Approve {n} {args}? type yes: ").strip().lower()=="yes") if a.ask else (lambda n,args: False)
        try: print(make_runner(approve=approve).invoke("refund",{"order_id":"ORD-1001","amount":300}))
        except ToolError as e: print("Blocked:",e)
        return
    if a.task=="ratelimit":
        b=TokenBucket(2,0.01); print([b.take() for _ in range(4)]); return
    if a.task=="chain":
        r=make_runner(); order=r.invoke("find_order",{"customer_id":"C-101"})
        print(r.invoke("refund",{"order_id":order["order_id"],"amount":300})); return
    if a.task=="guardrails":
        r=make_runner()
        for name,args in [("unknown",{}),("refund",{"order_id":"ORD-1001","amount":"300"})]:
            try: r.invoke(name,args)
            except ToolError as e: print(type(e).__name__+":",e)
        return
    print("Agent demo: choose a registered tool, validate arguments, then invoke through Runner.")

if __name__=="__main__": main()
