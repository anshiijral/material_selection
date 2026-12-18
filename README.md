# Aerospace Material Selector

Compare Aluminum, Titanium and Carbon Fiber for four aircraft parts using 300 test records.

## Run it

Mac / Linux:   `./run.sh`
Windows:       double-click `run.bat`

Or manually:
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Opens at http://localhost:8501

## Using it
* **Theme** (top bar): Light, Dark or Sky. Charts, cards and the aircraft drawing all follow it.
* **Explain it simply** (top right) switches between plain-English text and an engineer view
  with formulas, raw distributions and summary statistics. Leave it on for non-technical audiences.
* **Find the best material**: pick a part, optionally change the priorities, see the winner and why.
* **Compare**: any property, any subset of materials.
* **Explore**: scatter, parallel lines, distributions, rating mix and a sunburst of the design data.
* **Heatmaps**: material profile, best material per part, property correlations.
* **The data**: filter and download the records.

## Files
* `app.py` – the interface
* `src/selector.py` – scoring logic
* `src/theme.py` – themes, CSS and the aircraft illustrations
* `dataset/` – the CSV
