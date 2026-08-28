# Recommended Repository Structure

```text
support-ai/
├── app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   ├── config.py
│   │   └── logging.py
│   ├── data/
│   │   ├── loader.py
│   │   └── models.py
│   ├── evaluation/
│   │   ├── cases.py
│   │   ├── scorer.py
│   │   └── runner.py
│   ├── models/
│   │   └── outputs.py
│   ├── prompts/
│   │   ├── triage_v1.py
│   │   └── account_health_v1.py
│   ├── retrieval/
│   │   └── kb.py
│   └── services/
│       ├── triage.py
│       └── account_health.py
├── tests/
├── scripts/
│   ├── ingest.py
│   └── run_eval.py
├── docs/
├── data/                 # local only; do not commit if prohibited
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Suggested commands

```bash
python -m app
python scripts/run_eval.py
pytest
```
