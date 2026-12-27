# Is bigger AI also becoming more closed?

An interactive visualisation of notable AI models from 2010 to 2026: how many were released each year, how big they are, who built them, and how open they are.

## View it

Open `a3_viz.html` in any web browser. It needs an internet connection to load the chart library.

- Drag across years in chart 1 (the dot timeline) to pick a time range
- Click an organisation in chart 3 (the heatmap) to follow it
- Click an empty spot in a chart to reset it
- Hover over any mark for details

## Rebuild it

1. Install Python 3, then run: `pip install pandas==3.1.1 altair==6.3.0`
2. From this folder, run: `python a3_viz.py`
3. This writes a new `a3_viz.html`

## Data

`data/notable_ai_models_2026-11-08.csv` is Epoch AI's "Data on Notable AI Models", downloaded on 8 Nov 2026 and used under the Creative Commons Attribution (CC BY) licence.

Source: https://epoch.ai/data/notable-ai-models
