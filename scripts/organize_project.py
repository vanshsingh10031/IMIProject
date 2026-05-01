"""
organize_project.py
-------------------
Run this ONCE from your project folder:
    python organize_project.py

It will create a clean folder structure and move all existing
files into the right places without deleting anything.
"""

import os
import shutil
from pathlib import Path

# ── folder structure to create ────────────────────────────────────────────────
FOLDERS = [
    "data/raw",           # original CSVs
    "data/processed",     # merged, split CSVs
    "models",             # .pkl model files
    "notebooks",          # .ipynb files
    "plots/eda",          # plots 01-07
    "plots/models",       # plots 08-14
    "results",            # model_results.csv, predictions
    "scripts",            # standalone .py scripts
]

# ── file routing rules  {filename_pattern: destination} ──────────────────────
ROUTING = {
    # raw data
    "DataSet-1.csv":                    "data/raw",
    "DataSet-1.xlsx":                   "data/raw",

    # processed data
    "merged_features.csv":              "data/processed",
    "merged_features.xlsx":             "data/processed",
    "engineered_features.csv":          "data/processed",
    "engineered_features.xlsx":         "data/processed",
    "split_train.csv":                  "data/processed",
    "split_val.csv":                    "data/processed",
    "split_test.csv":                   "data/processed",

    # models
    "best_model_XGBoost.pkl":           "models",
    "best_model_Random_Forest.pkl":     "models",
    "best_model_LightGBM.pkl":          "models",
    "best_model_SVR.pkl":               "models",
    "best_model_MLP_DNN.pkl":           "models",

    # notebooks
    "DataPre.ipynb":                    "notebooks",
    "EDA_Merge.ipynb":                  "notebooks",
    "Model_Training.ipynb":             "notebooks",
    "Predict.ipynb":                    "notebooks",

    # EDA plots
    "plot_01_uts_distribution.png":     "plots/eda",
    "plot_02_uts_bins.png":             "plots/eda",
    "plot_03_element_frequency.png":    "plots/eda",
    "plot_04_correlation_heatmap.png":  "plots/eda",
    "plot_05_scatter_grid.png":         "plots/eda",
    "plot_06_outliers.png":             "plots/eda",
    "plot_07_descriptor_distributions.png": "plots/eda",

    # model plots
    "plot_08_model_comparison.png":     "plots/models",
    "plot_09_pred_vs_actual.png":       "plots/models",
    "plot_10_residuals.png":            "plots/models",
    "plot_11_feature_importance.png":   "plots/models",
    "plot_12_cv_scores.png":            "plots/models",
    "plot_13_shap_summary.png":         "plots/models",
    "plot_14_shap_bar.png":             "plots/models",
    "prediction_results.png":          "plots/models",

    # results
    "model_results.csv":                "results",

    # scripts
    "feature_engineering.py":          "scripts",
    "organize_project.py":             "scripts",
}

def organize(base: Path):
    print(f"\nOrganizing project at: {base.resolve()}\n")

    # 1. create folders
    for folder in FOLDERS:
        (base / folder).mkdir(parents=True, exist_ok=True)
        print(f"  [+] {folder}/")

    print()

    # 2. move files
    moved, skipped, missing = [], [], []

    for filename, dest_folder in ROUTING.items():
        src  = base / filename
        dest = base / dest_folder / filename

        if src.exists():
            if dest.exists():
                skipped.append(filename)
                print(f"  [=] already in place : {dest_folder}/{filename}")
            else:
                shutil.move(str(src), str(dest))
                moved.append(filename)
                print(f"  [→] moved : {filename}  →  {dest_folder}/")
        else:
            # check if already in destination
            if dest.exists():
                skipped.append(filename)
            else:
                missing.append(filename)

    # 3. handle any remaining .pkl files (auto-named models)
    for pkl in base.glob("best_model_*.pkl"):
        dest = base / "models" / pkl.name
        if not dest.exists():
            shutil.move(str(pkl), str(dest))
            moved.append(pkl.name)
            print(f"  [→] moved : {pkl.name}  →  models/")

    # 4. write README
    readme = base / "README.md"
    if not readme.exists():
        readme.write_text(README_TEXT)
        print(f"\n  [+] README.md written")

    # 5. summary
    print(f"\n{'='*55}")
    print(f"  Done.  Moved: {len(moved)}   Already placed: {len(skipped)}")
    if missing:
        not_critical = {"organize_project.py", "feature_engineering.py",
                        "prediction_results.png", "plot_14_shap_bar.png"}
        real_missing = [f for f in missing if f not in not_critical]
        if real_missing:
            print(f"\n  Files not found (will be created later):")
            for f in real_missing:
                print(f"    - {f}")
    print(f"{'='*55}\n")
    print_tree(base)


def print_tree(base: Path):
    print("\n  Project structure:\n")
    for folder in FOLDERS:
        p = base / folder
        files = list(p.iterdir()) if p.exists() else []
        print(f"  {folder}/  ({len(files)} files)")
    print()


README_TEXT = """# ML Prediction of Mechanical Properties of Engineering Alloys

## Project structure

```
project/
├── data/
│   ├── raw/                  Original dataset (DataSet-1.csv)
│   └── processed/            Merged, engineered & split CSVs
├── models/                   Trained model .pkl files
├── notebooks/
│   ├── DataPre.ipynb         Initial data loading / exploration
│   ├── EDA_Merge.ipynb       EDA + matminer merge + train/val/test split
│   ├── Model_Training.ipynb  Train RF, XGBoost, LightGBM, SVR, MLP + SHAP
│   └── Predict.ipynb         Predict UTS for new alloy compositions
├── plots/
│   ├── eda/                  Distribution, heatmap, scatter plots (01-07)
│   └── models/               Model comparison, SHAP, residuals (08-14)
├── results/                  model_results.csv
└── scripts/                  feature_engineering.py
```

## Quick start

1. Run `EDA_Merge.ipynb` to produce the merged feature matrix and splits
2. Run `Model_Training.ipynb` to train and evaluate all models
3. Run `Predict.ipynb` to predict UTS for new compositions

## Target variable
- **UTS (psi)** — Ultimate Tensile Strength

## Feature tiers
| Tier | Description | Count |
|------|-------------|-------|
| 0    | Raw elemental wt% (30 elements) | 30 |
| 1    | Weighted mean & mismatch (r, EN, Tm, bulk, VE) | 10 |
| 2    | Hume-Rothery: VEC, EN_mismatch, r_mismatch | 3 |
| 3    | Domain: PREN, CE_IIW, refractory_sum, Fe_fraction, n_elements, liquidus | 7 |

## Models trained
Random Forest · XGBoost · LightGBM · SVR · MLP/DNN
"""


if __name__ == "__main__":
    # run from inside the project folder
    organize(Path("."))
