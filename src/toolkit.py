"""Reusable tool contracts and a guarded function-call runner."""
import hashlib, json, time
from dataclasses import dataclass
from typing import Any, Callable

class ToolError(RuntimeError): pass
class TransientError(RuntimeError): pass

class TokenBucket:
    def __init__(self, capacity=5, per_second=1.0, clock=time.monotonic):
        self.capacity, self.rate, self.clock = capacity, per_second, clock
        self.tokens, self.last = float(capacity), clock()
    def take(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now-self.last)*self.rate)
        self.last = now
        if self.tokens < 1: return False
        self.tokens -= 1
        return True

@dataclass
class Tool:
    name: str
    fn: Callable[..., Any]
    schema: dict[str, type]
    side_effect: bool = False
    timeout: float = 2.0
    bucket: TokenBucket | None = None
    preview: Callable[..., str] | None = None
    def __post_init__(self):
        if self.bucket is None: self.bucket = TokenBucket()

def idempotency_key(run_id, name, args):
    raw = json.dumps([run_id, name, args], sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]

class Runner:
    def __init__(self, tools, dry_run=False, approve=lambda n,a: False,
                 max_steps=10, token_budget=500, run_id="demo", trace_path=None):
        self.tools = {t.name:t for t in tools}; self.dry_run=dry_run
        self.approve=approve; self.max_steps=max_steps; self.token_budget=token_budget
        self.run_id=run_id; self.steps=0; self.done={}; self.events=[]
        self.trace_path=trace_path
    def log(self, event, **data):
        row={"ts":round(time.time(),3),"event":event,**data}; self.events.append(row)
        if self.trace_path:
            with open(self.trace_path,"a",encoding="utf-8") as f: f.write(json.dumps(row,default=str)+"\\n")
    def invoke(self,name,args):
        self.steps += 1
        if self.steps > self.max_steps: raise ToolError("step limit exceeded")
        tool=self.tools.get(name)
        if tool is None: self.log("quarantined",tool=name); raise ToolError(f"unknown tool: {name}")
        if len(json.dumps(args))//3+1 > self.token_budget: raise ToolError("token budget exceeded")
        if set(args)!=set(tool.schema) or any(type(args[k]) is not typ for k,typ in tool.schema.items()):
            self.log("quarantined",tool=name,args=args); raise ToolError(f"invalid arguments for {name}")
        key=idempotency_key(self.run_id,name,args)
        if tool.side_effect and key in self.done:
            self.log("idempotent_replay",tool=name,key=key); return self.done[key]
        if not tool.bucket.take(): self.log("throttled",tool=name); raise ToolError("rate limit exceeded")
        if tool.side_effect:
            if self.dry_run:
                diff=tool.preview(**args) if tool.preview else f"would call {name}"
                self.log("dry_run",tool=name,diff=diff); return {"dry_run":diff}
            allowed=self.approve(name,args); self.log("approval",tool=name,approved=allowed)
            if not allowed: raise ToolError("approval required")
        try:
            result=tool.fn(**args)
        except Exception as exc:
            self.log("tool_error",tool=name,error=str(exc)); raise
        self.log("tool_ok",tool=name,result=result)
        if tool.side_effect: self.done[key]=result
        return result
