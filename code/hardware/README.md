# Hardware experiments (IBM Quantum)

These scripts add a real experiment to the paper, so it is not simulation-only.

| Script | What it tests | QPU time |
|---|---|---|
| `run_qber.py` + `analyze_qber.py` | Exp. 1: does Eq. 1 (QBER = e + f/4·(1−2e)) hold on a real quantum computer, with real hardware noise? | under 1 min |
| `calibration_drift.py` + `fit_drift.py` | Exp. 2a: does the real device's noise drift, and how does it compare with the drift model (θ = 0.1, σ = 0.3μ)? Uses IBM's stored daily calibrations. | none |
| `track_drift.py` + `fit_drift.py` | Exp. 2b: the same, measured directly with BB84 circuits every few hours for about a week. | ~2–4 min in total |
| `make_hw_figures.py` | Fig. 5 (QBER vs f on hardware) and Fig. 6 (device noise over time). | none |

## One-time setup

1. Make a free account at https://quantum.cloud.ibm.com (the Open Plan gives 10 minutes of QPU time per month).
2. On the dashboard, create an API key and copy your instance's CRN.
3. Install the packages and save your account (this stores the key on your computer, not in the repo):

```bash
pip install -r requirements.txt
python -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; S.save_account(channel='ibm_quantum_platform', token='YOUR_API_KEY', instance='YOUR_CRN', set_as_default=True)"
```

Never commit your API key.

## Running (from the repo root)

```bash
# Optional: check everything works on a local simulator of a real IBM device first
python code/hardware/run_qber.py --fake FakeTorino --qubit 10
python code/hardware/analyze_qber.py results/hardware/qber_fake.json

# Experiment 1 on real hardware (pick any available device; keep the qubit number for later)
python code/hardware/run_qber.py --backend ibm_torino --qubit 10
python code/hardware/analyze_qber.py results/hardware/qber_hardware.json > results/hardware/qber_hardware_summary.txt

# Experiment 2a: past 90 days of calibration data
python code/hardware/calibration_drift.py --backend ibm_torino --days 90 --qubits 10
python code/hardware/fit_drift.py results/hardware/calibration_ibm_torino.csv readout_q10

# Experiment 2b: run every 6 hours for a week (e.g. with cron), then fit
python code/hardware/track_drift.py --backend ibm_torino --qubit 10
python code/hardware/fit_drift.py results/hardware/drift_track_ibm_torino.csv qber

python code/hardware/make_hw_figures.py
```

Replace `ibm_torino` with whatever device your plan can use (`run_qber.py` with no `--backend` picks the least busy one and prints its name).

## How Experiment 1 works

After sifting, only rounds where Alice and Bob used the same basis matter, which leaves 12 circuit types: Alice's bit (0/1) × basis (Z/X) × Eve (none, measures in Z, measures in X). Eve's measurement is a real mid-circuit measurement, so the qubit Bob receives is the one Eve collapsed. Each type is run 4000 times and every shot is saved. `analyze_qber.py` then builds BB84 rounds of 1024 and 4096 qubits by picking the random choices of the protocol and drawing a real hardware shot for each sifted qubit, so every bit in every round came from the quantum computer.

The tested prediction: QBER rises linearly with f, with intercept e (the hardware's own error rate) and slope (1 − 2e)/4.
