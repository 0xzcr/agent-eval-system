# agent-eval-system

A refund-support agent (LangChain, tool calling) and an evaluation suite (DeepEval) that scores it on seven criteria. Everything runs on a local model through Ollama, so no API key is needed: the agent and the LLM judge use the same local model.

## What the agent does

It handles refund requests under a fixed policy: identify the customer, check their purchase history, refuse anything older than 30 days or not actually bought, refund only the requested items, and issue a ticket with the right amount.

| Tool | What it returns |
|---|---|
| `get_user_purchase_history(user)` | items with price and purchase date, or "no username found" |
| `get_today_date()` | today's date, for the 30-day rule |
| `calculate_right_refund(user, items)` | the total for the requested items |
| `issue_refund_ticket(user, amount)` | a confirmation |

Purchase dates in `agent/data.py` are relative to today, so the 30-day rule gives the same verdict on every run.

## What the evaluation measures

Seven DeepEval metrics over 7 golden cases (`evaluation/dataset.py`): full refunds, partial refunds, an information-only request, an unknown user, an item outside the 30-day window, a mixed request where only one item qualifies, and an item the user never bought.

| Metric | Kind | Question it answers |
|---|---|---|
| Tool correctness | reference | Did it call the expected tools with the expected arguments? |
| Argument correctness | LLM judge | Were the tool arguments right for the request? |
| Answer correctness (G-Eval) | LLM judge | Does the final answer reach the same conclusion as the expected one? |
| Task completion | LLM judge, trace | Did the run satisfy the refund policy end to end? |
| Plan quality | LLM judge, trace | Was the plan sensible? |
| Plan adherence | LLM judge, trace | Did it follow its own plan? |
| Step efficiency | LLM judge, trace | Did it avoid redundant steps? |

The four trace metrics read the whole run through DeepEval's LangChain callback; the other three score the final test case.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -e . pytest

# a local model server (or use a native Ollama install)
docker compose up -d
docker compose exec ollama ollama pull qwen2.5:3b
echo "OLLAMA_MODEL=qwen2.5:3b" > .env

.venv/bin/python -m pytest -q tests                 # tools and golden data, no model needed
.venv/bin/python main.py "I am user123, I would like a refund for the book"
.venv/bin/python -m evaluation.eval_all              # all seven metrics over the goldens
```

**What has been run.** The tools and golden data pass their tests (5/5), and the agent runs end to end on `qwen2.5:3b`. Example: for "refund for the book" it called history, then calculate, then ticket, and issued 23, without checking the date first, which is exactly the kind of slip the plan-adherence and task-completion metrics are there to catch.

The full judge run is a different matter: 7 goldens × 7 metrics, with every judgment by the local model. On a 3B model in CPU-only Docker, each judgment can exceed DeepEval's 88-second per-attempt limit. Use a native Ollama install (Metal) with a 7B+ model, and set `DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE=600` if judgments still time out.

Each metric also has its own script in `evaluation/` (for example `python evaluation/tool_correctness.py`). The default model is `qwen3-coder:30b`; any Ollama model with tool calling works. A larger model is both a better agent and a better judge; Docker on a Mac runs on the CPU, so a native Ollama install is much faster.

## Layout

```
agent/        agent.py (create_agent + structured Answer), tools.py, data.py, prompts.py, models.py
evaluation/   dataset.py (goldens), eval_all.py (all metrics), one script per metric, model.py (judge)
tests/        deterministic checks of the tools and the golden data
main.py       ask the agent one question from the command line
```
