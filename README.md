
# Rare-Node-Guided Side-Channel Framework for Hardware Trojan Detection

Source code, experimental scripts and reproducibility resources for the paper
**"An Automated Rare-Node-Guided Side-Channel Framework for Hardware Trojan Detection"**.

The framework provides a set of scripts and Jupyter notebooks to process
gate-level ISCAS'85 Verilog netlists. The conversion and subsequent
experimental steps are performed through individual scripts and notebooks:

1. Converts the Verilog netlist into a Python simulator using
   `ver_py_conv.ipynb` and `verilog_to_python_sim.py`.
2. Generates evaluation code using `verilog_eval.ipynb` and
   `verilog_to_eval.py`.
3. Generates target C code using `ver-to-c-seq.py`.
4. Generates random input vectors and computes node activation probabilities.
5. Selects test vectors using the rare-node coverage score.
6. Generates Hardware Trojan triggers, payloads, and circuit variants.
7. Builds and captures power traces using the ChipWhisperer-Lite
   with an XMEGA target.
8. Trains supervised and unsupervised machine-learning detectors
   using the captured power traces.

Ten circuits are used: c17, c432, c499, c880, c1908, c2670, c3540, c5315, c6288, c7552.
Each circuit has a Trojan-free version (`orig`) and three Trojan-inserted versions (`ht`, `ht1`, `ht2`).

## Data (hosted on Zenodo)

The power traces and the machine-learning datasets are too large for GitHub:

Zenodo: https://doi.org/10.5281/zenodo.25046759 (ML_Datasets_Reduced)

Zenodo: https://doi.org/10.5281/zenodo.25065172 (ML_Datasets_Random)

| Zenodo file | Contents | Used by |
|---|---|---|
| `ML_Datasets_Reduced.zip` | 40 CSV files, 108,384 samples x 2,000 features (3 of 20 repetitions per input vector) | `ML_Analysis/ht_ml_eval.ipynb`, `Ablation.ipynb`, `random_vs_guided_ml.ipynb` |
| `ML_Datasets_Random.zip` | Reduced datasets captured with random input vectors (baseline) | `ML_Analysis/random_vs_guided_ml.ipynb` |



File names are `cXXX_ml_dataset.csv` (Trojan-free), `cXXX_ml_ht_dataset.csv`, `cXXX_ml_ht1_dataset.csv`, `cXXX_ml_ht2_dataset.csv`.
Each CSV contains one row per measurement with columns `s0 ... s1999` (the 2,000 power samples) and the input vector (`input_bin`, `input_dec` or `input_hex`).

## Repository structure

| Folder / file | Contents |
|---|---|
| `benchmarks/` | ISCAS'85 gate-level Verilog netlists (`cXXX.v`) |
| `sim_files/` | Python simulators generated from the netlists (`cXXX_sim.py`) |
| `Random Vectors/` | 100,000 random input vectors per circuit (seed 42); c17 uses all 32 vectors |
| `Rare Nodes/` | Activation probability of every node (`cXXX_rare_nodes.csv`); the r lowest form the rare set |
| `Coverage Report and Coverage Vectors/` | Coverage-score report and the top-1,000 selected vectors per circuit |
| `trojan_library.py` | Trojan types used to build the variants |
| `HT_Variants/` | Trojan triggers, payloads and variants per circuit (`cXXX_recommended_triggers.csv`, `cXXX_recommended_payloads.csv`, `cXXX_ht_variants.csv`) |
| `Firmware Files/` | ChipWhisperer firmware per circuit: `cXXX_main.c`, `cXXX_ht*_main.c`, matching `.hex` files, `Makefile` |
| `IO/` | Inputs sent to the board and outputs read back (`cXXX_*_inputs.npy`, `cXXX_*_outputs.npy`) |
| `Notebooks/` | Trace-capture notebooks per circuit: `cXXX_ht`, `cXXX_ht1`, `cXXX_ht2` (Trojan variants) and `cXXX_htf` (Trojan-free design) |
| `Dataset_Reduced/` | `Create_100k_Subset.ipynb`, which builds the reduced datasets from the original ones |
| `ML_Analysis/ht_ml_eval.ipynb` | All eight models, grouped 80:20 split, seeds 42–47 (main results) |
| `ML_Analysis/random_capture.ipynb` | Captures traces for random input vectors (baseline) |
| `ML_Analysis/random_vs_guided_ml.ipynb` | Rare-node-guided vs random vectors |
| `ML_Analysis/Ablation.ipynb` | Ablations (K, PCA components, trigger size, Trojan type, variants) |
| `ML_Analysis/Results_seed_42/` | Result tables, figures and environment file produced by the notebooks |
| `ver_py_conv.ipynb`, `verilog_to_python_sim.py` | Verilog netlist to Python simulator |
| `verilog_eval.ipynb`, `verilog_to_eval.py` | Verilog netlist to evaluation code |
| `ver-to-c-seq.py` | Verilog netlist to C code for the target |

## Pipeline

| Step | What | Where |
|---|---|---|
| 1 | Convert each Verilog netlist to a simulator, evaluation code and C code | `ver_py_conv.ipynb`, `verilog_eval.ipynb`, `ver-to-c-seq.py` |
| 2 | Generate 100,000 random vectors, compute node activation probabilities (Eq. 9) and the rare set | `Random Vectors/`, `Rare Nodes/` |
| 3 | Score the vectors with the coverage score and keep the top K = 1,000 | `Coverage Report and Coverage Vectors/` |
| 4 | Generate Trojan triggers, payloads and variants (Algorithm 2) | `trojan_library.py`, `HT_Variants/` |
| 5 | Build and flash the firmware for the golden design and the Trojan variants | `Firmware Files/` |
| 6 | Capture power traces (each vector applied 20 times) | `Notebooks/cXXX/` |
| 7 | Reduce the datasets (3 of 20 repetitions per input vector) | `Dataset_Reduced/Create_100k_Subset.ipynb` |
| 8 | Train and evaluate the detectors | `ML_Analysis/` |

## Rerunning

### A. Reproduce the ML results (no hardware required)
1. `pip install -r requirements.txt`
2. Download `ML_Datasets_Reduced.zip` from Zenodo and unzip it so that the folder `ML_Datasets_Reduced/`
   sits in the folder from which you run the notebook (for example `ML_Analysis/ML_Datasets_Reduced/`).
3. Open `ML_Analysis/ht_ml_eval.ipynb` and run all cells. Make sure the quick-test switch is off
   (`QUICK = False`); otherwise the models use fewer trees/epochs and the numbers differ from the paper.
   It trains Linear SVM, Random Forest, Balanced Random Forest, XGBoost, Isolation Forest, OCSVM, PCA-OCSVM and
   an Autoencoder with a grouped 80:20 split (by circuit and input vector) for seeds 42-47, and writes
   mean +/- std tables, significance tests, ROC curves and the environment file to `Results_Revision/group/`.
   (The result files used in the paper are provided in `ML_Analysis/Results_seed_42/`.)
4. `random_vs_guided_ml.ipynb` needs `ML_Datasets_Random/` as well. `Ablation.ipynb` reruns the ablations.
   Trained models of the first seed are written to `Models_Revision/`.

### B. Rebuild the reduced datasets
Unzip `ML_Datasets.zip` into `ML_Datasets/` next to `Dataset_Reduced/Create_100k_Subset.ipynb` and run it.
It keeps 3 of the 20 repetitions of every input vector (random seed 42) and writes `ML_Datasets_Reduced/`.

### C. Regenerate vectors, rare nodes and Trojans (no hardware required)
1. Convert a netlist from `benchmarks/` with `ver_py_conv.ipynb` (creates `cXXX_sim.py`).
2. With `random.seed(42)`, apply 100,000 random vectors, compute the node activation probabilities and
   the coverage score, and keep the top 1,000 vectors. The stored results (`Random Vectors/`, `Rare Nodes/`,
   `Coverage Report and Coverage Vectors/`) can be used to check the outcome.
3. The Trojan tables in `HT_Variants/` follow the parameters given in the paper
   (rare-set size r, trigger sizes, top-M triggers, payload rule, `trojan_library.py`).

### D. Capture new traces (ChipWhisperer-Lite required)
1. Install ChipWhisperer ([installation guide](https://chipwhisperer.readthedocs.io); source code at
   [newaetech/chipwhisperer](https://github.com/newaetech/chipwhisperer)).
   Copy `Firmware Files/cXXX/` to `<chipwhisperer>/firmware/mcu/cXXX/` and put the notebooks next to the
   `firmware/` folder, because they build and flash the firmware from `../firmware/mcu/cXXX`
   (`make PLATFORM=CWLITEXMEGA CRYPTO_TARGET=NONE SS_VER=SS_VER_2_1`).
2. Flash a `.hex` file from `Firmware Files/cXXX/`. To rebuild from source, compile the `.c` file with the
   ChipWhisperer firmware framework (`simpleserial`, `hal`) using the supplied `Makefile` (target `CWLITEXMEGA`).
3. Run the circuit's notebook in `Notebooks/cXXX/`.
   Acquisition settings: target clock 7.38 MHz, ADC 29.54 MS/s (4x clock), gain 24.8 dB,
   rising-edge trigger, 2,000 samples per trace, 20 repetitions per input vector.
4. The notebooks write `cXXX_*_traces.npy` and `cXXX_ml_*_dataset.csv`.

## Experimental environment

Python 3.12.9, NumPy 2.4.6, pandas 2.2.3, scikit-learn 1.9.0, SciPy 1.15.2, XGBoost 3.3.0, TensorFlow 2.21.0.
CPU, RAM and seeds are stored in `ML_Analysis/Results_seed_42/group/environment.json`.
Trace acquisition: ChipWhisperer-Lite with an XMEGA target.

## License

Code: MIT License (see `LICENSE`). Data on Zenodo: CC BY 4.0.

