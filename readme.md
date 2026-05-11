# FEBERI experimental data and analysis

This repository contains the experimental data, analysis notebooks, and Lindblad-model simulations associated with the paper:

**Towards quantum sensing of electron beams using solid-state spins**  
Jakob M. Grzesik, Dominic Catanzaro, Charles Roques-Carmes, Eric I. Rosenthal, Guido L. van de Stolpe, Aviv Karnieli, Giovanni Scuri, Souvik Biswas, Kenneth J. Leedle, Dylan S. Black, Robert L. Byer, Ido Kaminer, R. Joel England, Shanhui Fan, Olav Solgaard, and Jelena Vuckovic  
arXiv:2508.13112, submitted August 18, 2025
https://arxiv.org/abs/2508.13112

The paper studies negatively charged nitrogen-vacancy centers in diamond as quantum sensors of a bunched free-electron beam. The code here supports the setup characterization, charge-state analysis, ODMR/relaxometry analysis, and the master-equation simulations used to interpret the sensing limits.

## Repository layout

```text
.
|-- Setup/
|   |-- data/
|   |   |-- spcm-data-analysis.ipynb
|   |   |-- BigOmega-postmicrowavefix/
|   |   |-- odmr-06052025/
|   |   `-- figs/
|-- charge-conversion/
|   |-- charge-conversion-analysis.ipynb
|   |-- odmr/
|   |-- spectra/
|   |-- ref_spectra/
|   `-- figs/
`-- lindblad-model/
    |-- feberi_model.py
    |-- utils.py
    |-- Figure1-v2.ipynb
    |-- Figure4.ipynb
    |-- Figure5-v2.ipynb
    |-- Figure5-compiled.ipynb
    |-- 2025-*/HH-MM-SS/
```

## What each part does

### `Setup/`

This folder contains setup diagrams and basic spin-measurement characterization data.

- `Setup/data/spcm-data-analysis.ipynb` analyzes raw spin-measurement JSON files from the confocal/SPCM acquisition.
- It defines fit models for:
  - Rabi oscillations: damped sinusoid.
  - T1 decay: exponential decay with offset.
  - Hahn echo/T2: stretched exponential.
  - ODMR spectra: sums of Lorentzian resonances.
- It reads JSON files from `BigOmega-postmicrowavefix/` and `odmr-06052025/`.
- It writes characterization figures into `Setup/data/figs/`, including Rabi, Hahn echo, ODMR, T1, and Ramsey-style plots.

The JSON spin files contain arrays such as `x`, `z_ch0`, and `z_ch1`, plus acquisition metadata under `params`. The notebooks generally normalize or difference the two channels to extract contrast.

### `charge-conversion/`

This folder analyzes how electron-beam exposure affects NV charge-state observables.

- `charge-conversion-analysis.ipynb` contains the full workflow.
- The `odmr/` subfolder contains ODMR JSON files and saved ODMR fit plots. The notebook fits Lorentzian dips and compares them to constant fits to quantify whether ODMR contrast remains visible at different beam currents.
- The `spectra/` subfolder contains spectrometer exports, mostly paired `.csv` and `.spe` files.
- The `ref_spectra/` subfolder contains reference spectra used to decompose measured spectra into NV- and NV0 components.
- The notebook builds a grid-voltage-to-current interpolation, fits spectra as a nonnegative combination of NV- and NV0 reference spectra, and plots NV-/NV0 ratios versus beam current.

### `lindblad-model/`

This folder contains the theoretical model and figure-generation notebooks for the Lindblad master-equation simulations.

- `feberi_model.py` defines `run_model(...)`, the main QuTiP simulation routine.
- `utils.py` provides helper functions to save and load named NumPy arrays with metadata.
- Timestamped folders such as `2025-07-17/07-53-38/` contain saved simulation outputs:
  - `data.npz`: compressed arrays.
  - `metadata.json`: names of stored arrays and sweep order.
- The stored arrays include:
  - `result_array`: driven spin expectation values.
  - `result_ref_array`: reference, no-drive evolution.
  - `gamma1_array`, `gamma2_array`: relaxation/dephasing rates.
  - `omega_rabi_array`: electron-beam-induced drive rates.
  - `fwhm_array`: inhomogeneous broadening values.
  - `current_array`: beam-current sweep.
  - `tlist`: simulation times.
  - `contrast`, `int_contrast`, `max_contrast`: derived contrast metrics.
  - `T1_array`, `T2_array`, `T2star_array`, `FWHMf_array`: converted coherence parameters.

The model uses a two-level spin system, samples inhomogeneous detunings with Gaussian weights, solves the Lindblad dynamics with QuTiP `mesolve`, and saves both driven and reference trajectories.

## Python dependencies

The notebooks and scripts use libraries in requirements.txt 
Example setup:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
## Suggested citation

If you use this data or code, please cite our work. 
