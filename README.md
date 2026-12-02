# HX Espresso Lab

An interactive Streamlit simulation of a heat-exchanger (HX) espresso machine. It models warm-up, idle,
four espresso shots and milk steaming, and shows an animated cutaway of the machine coloured by temperature.
The default look is a cute café-game style; a realistic style can be chosen in the sidebar.

## Run it on your laptop
```
pip install -r requirements.txt
streamlit run app.py
```
The app opens at http://localhost:8501.

## Deploy on Streamlit Community Cloud
1. Upload every file and folder in this project to a GitHub repository. This includes `components/` and `.streamlit/`.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, pick the repository, branch `main`, and main file `app.py`.
4. Choose an app URL and click **Deploy**.

## Files
| File | What it does |
|---|---|
| `app.py` | The Streamlit interface: sidebar design controls, goal cards, charts, comparison, sweep, report |
| `hx_model.py` | The physics model: presets, transient simulation, goal checks, report text, geometry sweep (no Streamlit dependency) |
| `machine_view.py` | Turns a simulation result into data for the animated cutaway and embeds it |
| `components/machine_cute.html` | Cute cartoon cutaway (SVG) with in-browser playback (JavaScript) |
| `components/machine.html` | Realistic cutaway, same playback |
| `.streamlit/config.toml` | Pastel café colour theme |
| `requirements.txt` | Python packages needed: streamlit, numpy, pandas, plotly |

## The model in brief
- **Steam boiler:** one lumped temperature, with the heater under thermostat, pressurestat or PID control.
- **HX tube:** eight plug-flow segments that exchange heat with the boiler. UA combines inside convection (laminar or Gnielinski, with helix and bend enhancement), wall conduction and boiling on the outside.
- **Thermosiphon loop:** flow ∝ restrictor² · √ΔT between the HX and the E61 group.
- **Group:** a brass lump plus a mixed water chamber. There's an optional hybrid trim stage (mixing valve and trim heater).
- **Heat recovery:** an optional drain-water preheater or an inlet coil on the boiler skin.

Ported from the original MATLAB files (`hx_simulate.m`, `hx_presets.m`, `hx_app.m`, `hx_report.m`, `hx_sweep.m`, `hx_lab.m`).
