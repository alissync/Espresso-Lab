# Espresso Lab

An interactive Streamlit simulation of a heat-exchanger (HX) espresso machine. It models warm-up, idle,
four espresso shots and milk steaming, and shows an animated cutaway of the machine coloured by temperature.
The cutaway is drawn in a cute café-game style, with live narration, a heat-flow panel and live charts.
It includes a Smart Eco machine designed by a simulation study of about 7,400 designs.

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
| `app.py` | The Streamlit interface: main menu, free play (café orders, goals, hints, charts, comparison, sweep, report, real-machine check) and design guide screen |
| `challenges.py` | 🧩 Challenge mode: find the faulty part, fix pressure problems, diagnose a heating element with a multimeter, build an eco machine |
| `boiler_lab.py` | ⚖️ Boiler lab: single boiler vs heat exchanger vs dual boiler, with an interactive comparison and a 75-morning study |
| `parts.py` | The parts you can swap in the machine window, and real machines on sale today to compare a design with |
| `menu_scene.py` | The main-menu artwork: the outside of the new café |
| `eco_page.py` | The 🌿 Smart Eco study page |
| `eco_study.py` | The design study script (run `python eco_study.py` to repeat it); writes `study_results.csv` and `study_best.json` |
| `design_guide.py` | Explanations of every setting and the live "What would change?" table |
| `hx_model.py` | The physics model: presets, heat-exchanger / single / dual boilers, pump pressure, café orders and milk steaming, goal checks, report text, geometry sweep (no Streamlit dependency) |
| `machine_view.py` | Turns a simulation result into data for the game window and embeds it with a two-way bridge, so clicks in the game come back to Python |
| `components/cafe_head.html`, `components/cafe_a.js` … `cafe_g.js` | The game window: cute and realistic machines with the comparison slider, labels, drag-and-drop orders, milk steaming, latte art, part swapping, feedback and live charts |
| `.streamlit/config.toml` | Pastel café colour theme |
| `requirements.txt` | Python packages needed: streamlit, numpy, pandas, plotly |

## The model in brief
- **Steam boiler:** one lumped temperature, with the heater under thermostat, pressurestat or PID control.
- **HX tube:** eight plug-flow segments that exchange heat with the boiler. UA combines inside convection (laminar or Gnielinski, with helix and bend enhancement), wall conduction and boiling on the outside.
- **Thermosiphon loop:** flow ∝ restrictor² · √ΔT between the HX and the E61 group.
- **Group:** a brass lump plus a mixed water chamber. There's an optional hybrid trim stage (mixing valve and trim heater).
- **Heat recovery:** an optional drain-water preheater or an inlet coil on the boiler skin.

Ported from the original MATLAB files (`hx_simulate.m`, `hx_presets.m`, `hx_app.m`, `hx_report.m`, `hx_sweep.m`, `hx_lab.m`).
