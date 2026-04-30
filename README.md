# bia — eBay Advertising Effectiveness Analysis

Quantitative analysis of eBay's search-ad campaign using a **difference-in-differences (DiD)** framework across Designated Market Areas (DMAs).

The study asks: *does pausing eBay's paid search ads cause a measurable revenue decline?*
Data spans January–September 2012 across ~200 DMAs, split into a treatment group (ads paused from May–July 2012) and a control group (ads continued).

---

## Quick start

**Python CLI & notebooks**

```bash
uv sync                                      # install Python deps
uv run python main.py analyse                # run all regressions (uses data/eBayData.csv)
uv run python main.py plot                   # save charts to artifacts/
uv run jupyter notebook notebooks/           # open interactive notebooks
```

**Dashboard (API + frontend, local dev)**

```bash
# Terminal 1 — Python API
uv run uvicorn api:app --reload --port 8000

# Terminal 2 — React Router frontend (proxies /api → localhost:8000)
cd frontend && bun install && bun dev
# → http://localhost:5173
```

**Full stack via Docker Compose**

```bash
docker compose up --build
# → http://localhost  (nginx reverse proxy)
#   /        → React Router SSR app
#   /api/... → FastAPI
```

---

## Project structure

```
app/                    # Core Python package
  data.py               # Loading, cleaning, synthetic data generation
  analysis.py           # Regression models (Parts B–F)
  visualization.py      # Matplotlib/Seaborn plot utilities
  __init__.py           # Public API exports
frontend/               # Next.js dashboard (shadcn/ui)
notebooks/              # Jupyter analysis notebooks
  01_data_exploration.ipynb
  02_treatment_analysis.ipynb
  03_randomization_check.ipynb
  04_advertising_effectiveness.ipynb
data/                   # Place eBayData.csv here (not committed)
tests/                  # pytest test suite
main.py                 # CLI entrypoint
pyproject.toml          # Project metadata & dependencies
Justfile                # Task runner
```

---

## Data

`data/eBayData.csv` is included — 200 synthetic DMAs (100 treatment, 100 control) spanning January–September 2012 with a realistic ~4% treatment effect.

Schema:

| Column | Type | Description |
|---|---|---|
| `date` | str | `MM/DD/YYYY` format |
| `dma` | int | Designated Market Area ID |
| `isTreatmentPeriod` | int | `1` = during ad-pause window (May 22 – Jul 22 2012) |
| `isTreatmentGroup` | int | `1` = DMA had ads removed |
| `revenue` | float | Daily eBay revenue ($) |

To swap in the real eBay dataset, replace `data/eBayData.csv` with the original file — all analysis and the dashboard update automatically.

---

## Analysis overview

| Part | Model | Sample | Question |
|---|---|---|---|
| B | — | Full | What are the treatment period dates? |
| C | `log(rev) ~ period` | Treatment group | Did revenue change pre→post? |
| D | `log(rev) ~ group` | Pre-treatment | Are groups balanced? (randomisation check) |
| E | `log(rev) ~ group` | Post-treatment | Ad effect — percentage scale |
| F | `rev ~ group` | Post-treatment | Ad effect — dollar scale |

Key finding from the original study: eBay's ads caused approximately a **3.94% revenue increase** (removing them caused a ~3.94% decline in the treatment group).

---

## Notebooks

| Notebook | Content |
|---|---|
| [01 — Data Exploration](notebooks/01_data_exploration.ipynb) | Schema, distributions, date ranges, revenue over time |
| [02 — Treatment Analysis](notebooks/02_treatment_analysis.ipynb) | Treatment period bounds, pre/post comparison, Part C regression |
| [03 — Randomisation Check](notebooks/03_randomization_check.ipynb) | Pre-treatment balance test, Part D regression |
| [04 — Advertising Effectiveness](notebooks/04_advertising_effectiveness.ipynb) | Parts E & F regressions, plots, conclusions |

---

## Development

```bash
just validate     # lint + type check + tests (CI equivalent)
just test         # tests only
just lint         # ruff + mypy
```

### Running specific tests

```bash
uv run pytest tests/test_data.py -v
uv run pytest tests/test_analysis.py -v
```

---

## Dependencies

| Package | Role |
|---|---|
| `pandas` | DataFrame operations |
| `numpy` | Numerical computation |
| `statsmodels` | OLS regression |
| `matplotlib` / `seaborn` | Visualisation |
| `loguru` | Structured logging |
| `ipykernel` / `ipywidgets` | Jupyter support |

---

## References

1. Blake, T., Nosko, C., & Tadelis, S. (2015). *Consumer Heterogeneity and Paid Search Effectiveness: A Large-Scale Field Experiment*. Econometrica, 83(1), 155–174.
2. Seabold, S., & Perktold, J. (2010). *statsmodels: Econometric and statistical modeling with Python*. Proceedings of the 9th Python in Science Conference.
