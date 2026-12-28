# Topic 11: Function Calling, Advanced Tools

Python 3.12, standard library only.

## Run
    ./run_all.sh                          # tests and all evidence (PY=python3 if needed)
    python -m src.demo contract           # Task 1
    python -m src.demo dryrun             # Task 2 (same as: chain --dry-run)
    python -m src.demo approval --ask     # Task 3, type yes to approve
    python -m src.demo ratelimit          # Task 4
    python -m src.demo chain              # Task 5 (this demo auto-approves)
    python -m src.demo guardrails
    python -m src.demo agent              # stretch
    python dashboard.py                   # http://localhost:8000

## Deploy on Render
Push to GitHub, then in Render choose New > Blueprint and select the repository (uses render.yaml).

## Reflection
A tool that changes data needs more care than one that only reads. In this project every tool declares its argument types, whether it has a side effect, its timeout and its rate limit, and a single runner enforces those declarations. Keeping the checks in one place means a new tool cannot easily skip them.

Dry run stops before any write and shows the before and after value, so a person can judge the change. The approval gate defaults to deny and records both answers in the trace. Read tools retry with exponential backoff, but a write that times out is not retried, because the change may already have happened. An idempotency key built from the run, tool and arguments stops a repeated call in the same run from refunding twice.

The token bucket allows a short burst and then throttles until it refills. The three-step chain shows real dependency: the customer ID selects the order, and the order selects the refund.

The limits matter. The call order is scripted, so no language model chooses tools yet. Idempotency records and rate limit buckets live in memory and reset on restart. The dashboard has no login, which is acceptable only because every request uses fresh synthetic data and its approval button changes nothing real. A thread timeout stops waiting but cannot kill the running function. The agent is a small stand-in rather than the Topic 1 loop.

Next steps would be a model-driven planner with validated tool calls, a database for idempotency keys, authentication before any real write, and latency measurements for each tool.

## Test output
```
test_approval (tests.test_tools.ToolTests.test_approval) ... ok
test_chain_fails_on_unknown_customer (tests.test_tools.ToolTests.test_chain_fails_on_unknown_customer) ... ok
test_contract (tests.test_tools.ToolTests.test_contract) ... ok
test_dashboard (tests.test_tools.ToolTests.test_dashboard) ... ok
test_dry_run (tests.test_tools.ToolTests.test_dry_run) ... ok
test_rate_limit_and_refill (tests.test_tools.ToolTests.test_rate_limit_and_refill) ... ok
test_write_timeout_is_not_retried (tests.test_tools.ToolTests.test_write_timeout_is_not_retried) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.031s

OK
```