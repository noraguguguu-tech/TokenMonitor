# AI Token Monitor

A compact desktop monitor for tracking token usage, estimated cost, provider health, and primary/backup failover across OpenAI-compatible APIs.

## Highlights

- Primary and backup API routing
- OpenAI-compatible provider abstraction
- DeepSeek and OpenAI support out of the box
- Manual refresh by default to avoid accidental token spend
- Optional 60-second auto refresh
- Provider health check
- Latency benchmark with token and cost result
- Daily budget progress and request guard
- Per-call input/output token tracking
- Estimated cost by provider pricing
- Recent request history
- Token usage sparkline trend
- CSV export for usage records
- Apple-inspired translucent desktop widget UI

## Preview

Add a screenshot here after running the app:

```text
docs/screenshot.png
```

## Why This Project

Many AI developers use more than one model provider. This tool solves a practical workflow problem: when one provider is out of balance or rate-limited, the app can automatically fall back to another provider while still recording token usage and estimated cost.

## Tech Stack

- Python
- CustomTkinter
- OpenAI Python SDK
- python-dotenv
- Local text-file storage

## Supported Providers

- OpenAI
- DeepSeek

DeepSeek is used through its OpenAI-compatible API endpoint, so the app can reuse the same SDK client with a different `base_url`.

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then fill in your own API keys:

```bash
copy .env.example .env
```

Run the app:

```bash
python main.py
```

## Usage

1. Choose a primary API provider.
2. Choose a backup API provider.
3. Click `Refresh` to make one real API request.
4. Click `Health` to check provider availability.
5. Click `Benchmark` to compare provider latency and estimated cost.
6. Click `CSV` to export usage history.
7. Enable `Auto refresh every 60s` only when you want periodic requests.

The app tries the primary provider first. If it fails, it tries the backup provider. If both dropdowns point to the same provider, the app only sends one request.

## Cost Model

The app estimates cost with separate input and output token prices:

```text
cost = input_tokens * input_price + output_tokens * output_price
```

Built-in pricing:

- OpenAI `gpt-4o-mini`: input $0.15 / 1M tokens, output $0.60 / 1M tokens
- DeepSeek `deepseek-v4-flash`: input $0.14 / 1M tokens, output $0.28 / 1M tokens

Actual billing may differ. Always check the provider dashboard for final billing.

## Data Format

Successful requests are saved to:

```text
data/token_history.txt
```

Current record format:

```text
timestamp,provider,model,input_tokens,output_tokens,total_tokens,cost
```

CSV exports are written to:

```text
data/token_history.csv
```

Benchmark results are appended to:

```text
data/benchmark_history.txt
```

Older history formats are still supported.

## Roadmap

- Add more OpenAI-compatible providers
- Add a dashboard mode with charts
- Add model-level pricing configuration
- Package as a Windows executable
