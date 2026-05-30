# Energy & Manufacturing Demo

This project is an end-to-end learning build for predictive maintenance, short-term energy forecasting, and quality-risk triage in an industrial setting.

It is intentionally simple on the surface, but the repo is structured like a real delivery:
- clean FastAPI backend
- black-and-white HTML/CSS/JavaScript UI
- reproducible ML training pipeline
- notebooks with narrative markdown
- generated figures
- Docker deployment on port `7000`

## What’s Included

- `app.py` as the local entrypoint
- `src/energy_project/` as the application package
- `scripts/` for model training, figure generation, and notebook creation
- `notebooks/` for documented exploration and modeling
- `reports/figures/` for reusable project visuals
- `data/raw/energy_manufacturing_data.csv` as the source dataset
- `Dockerfile` and `render.yaml` for deployment
- `scratch.md` as the archived original README and working notes

## Dataset

The dataset is a synthetic industrial table with 15,487 rows and 48 columns. It combines:
- asset and plant context
- environment and sensor measurements
- maintenance history
- energy usage
- quality indicators

The key targets used in the project are:
- `maintenance_failure_30d`
- `forecast_next_hour_kwh`
- `quality_defect_flag`

## UI

The UI is a simple single-page form built with plain HTML, CSS, and JavaScript.

Design choices:
- black and white only
- no framework dependency
- compact layout
- readable inputs and results

The page lets a user submit a single asset profile and returns:
- maintenance risk
- next-hour energy prediction
- quality defect flag
- overall risk score
- action recommendation
- reason codes

## Backend

The backend is a FastAPI app with three main routes:
- `GET /` serves the UI
- `POST /api/score` returns the prediction payload
- `GET /health` supports container and platform health checks

The app loads a trained model bundle when available and falls back to deterministic scoring if the artifact is missing.

## ML Workflow

The modeling workflow is split into:

1. raw data loading
2. feature engineering
3. train/test split
4. lightweight model training
5. evaluation
6. artifact saving

Models used:
- regression for maintenance risk
- classification for quality defect detection
- regression for energy forecasting

Feature engineering includes:
- temperature delta
- energy spread
- quality loss
- load factor
- maintenance recency
- sensor risk
- missing-value flags

## Figures

Generated visuals live in `reports/figures/`:
- `maintenance_distribution.png`
- `energy_forecast_distribution.png`
- `energy_spread_scatter.png`
- `quality_by_shift.png`

These are generated with black-and-white styling so they match the UI and stay presentation-friendly.

## Notebooks

The notebooks are designed to tell the story in a documented, notebook-first way:
- `notebooks/01_eda_and_data_story.ipynb`
- `notebooks/02_modeling_and_deployment.ipynb`

They include markdown sections explaining:
- the dataset
- cleaning choices
- feature engineering
- model strategy
- deployment connection

## Scripts

- `scripts/train_models.py` trains and saves the model bundle
- `scripts/make_figures.py` creates the report figures
- `scripts/create_notebooks.py` generates the documented notebooks

## Deployment

### Local

Create and use the virtual environment:

```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
python scripts\\train_models.py
python app.py
```

Open:
- `http://127.0.0.1:7000/`
- `http://127.0.0.1:7000/docs`

### Docker

Build and run:

```bash
docker build -t energy-demo .
docker run --rm -p 7000:7000 energy-demo
```

The container rebuilds the figures and model bundle during image build so the deployment stays self-contained.

### Render

The repo includes `render.yaml` configured for:
- web service deployment
- install from `requirements.txt`
- start on port `7000`

## Project Structure

```text
Energy/
├── app.py
├── data/raw/energy_manufacturing_data.csv
├── notebooks/
├── reports/figures/
├── scripts/
├── src/energy_project/
├── tests/
├── Dockerfile
├── render.yaml
├── requirements.txt
└── README.md
```

## What I Learned

- how to keep machine learning, UI, and deployment in one coherent workflow
- how to separate reusable code from notebook exploration
- how to make a small demo feel like a real project
- how artifact generation fits into deployment
- how presentation choices such as grayscale design can improve consistency

## How To Reuse This Later

This pattern can be applied to future projects by swapping in:
- a different dataset
- different target variables
- new feature engineering rules
- a stronger model family
- a richer frontend if the use case needs it

The structure here is reusable because the project separates:
- data
- features
- models
- UI
- deployment

That makes it easier to extend without rewriting everything from scratch.
