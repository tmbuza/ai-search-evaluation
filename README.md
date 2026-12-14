# AI Search, Discoverability, and Recommendation Evaluation

CDI · Python + Quarto

First real case study: **How accurately, consistently, and appropriately do AI assistants discover, describe, and recommend Complex Data Insights and its educational resources?**

This guide contains a complete synthetic walkthrough, a CDI baseline collection protocol, and a reusable study workflow. Real CDI observations are not yet collected.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/python/run_workflow.py data/synthetic results/synthetic
python scripts/python/plot_results.py results/synthetic assets/figures/synthetic
python scripts/python/verify_results.py data/synthetic results/synthetic
python -m unittest discover -s tests
quarto render
```

Run at the project root. Python uses only its standard library. Rendered site output goes to docs/. No live AI measurements are included.

For the real study, review templates/protocol.md before executing the planned runs. Update pending rows only after collecting evidence. Do not alter CDI's website before capturing the baseline. Keep raw responses and reports private unless their contents are cleared for release.
