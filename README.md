# STSFN: Executable Research Package

This repository provides the executable implementation and pretrained models associated with our study entitled "Seamless Hourly Atmospheric NO₂ Reconstruction with a Spatiotemporal Self-Correlation Informed Deep Fusion Network".

`main.py` is the public entry point. The SLDCT and RMSF implementations are
distributed as MATLAB P-code and a Windows CPython extension, respectively.
The release requires a compatible MATLAB installation (including Image
Processing Toolbox and Parallel Computing Toolbox for the original algorithm
and parallel loops), the Python version/architecture matching the extension,
and the original RMSF dependencies, including PyTabKit, PyTorch, NumPy, SciPy,
h5py and scikit-learn. 

## Repository Contents

| File | Description |
| --- | --- |
| main.py | Main entry point for SLDCT and RMSF. |
| SLDCT_core.p | Executable MATLAB implementation of SLDCT. |
| RMSF_core.cp310-win_amd64.pyd | Compiled Python implementation of RMSF. |
| environment.txt | Information on the required computational environment and dependencies. |
| Resnet_total.model | Pretrained RMSF model for NO2 TotVCD (available in Releases). |
| Resnet_trop.model | Pretrained RMSF model for NO2 TroVCD (available in Releases). |

The pretrained models can be downloaded from
[GitHub Releases (v1.0.1)](https://github.com/liuduoduo2002-cyber/STSFN/releases/tag/v1.0.1).
After downloading, place the model files in a local directory named `models`.

## SLDCT

Use already gridded and quality-controlled GEMS files. Each input MATLAB
file contains a variable named `data`, with 1001 latitude rows and 1401
longitude columns; filenames must contain the date and UTC time
(`yyyymmdd_HHMM`). Provide distinct input, short-term, and long-term
directories. Use a fresh output directory to avoid mixing versions.

```powershell
python main.py sldct --input-dir "input" --hour-dir "hour_output" --day-dir "day_output" --year 2025 --product trop
```

Use `--product total` for the manuscript's TotVCD parameter preset. Use --product total for TotVCD and --product trop for TroVCD. The SLDCT outputs
contain `Data` in MAT v7.3 format. If MATLAB is not on PATH, pass `--matlab`
with the full path to `matlab.exe`.

## RMSF training and prediction

Training takes the prepared v7.3 MAT training file with variables
`x_train`, `y_train`, and `mask`, using the original transposition conventions.
Prediction takes prepared v7.3 MAT files containing `input`; each prediction
is saved to a correspondingly named MAT file, with variable `output`.
The complete preprocessing needed to go from raw data to these inputs is
not included in these executables. Feature order and other details must
match the original preparation procedure.

```powershell
python main.py train --train-data "trainData_trop.mat" --model-file "models/Resnet_trop_new.model"
python main.py predict --input-dir "input_trop" --output-dir "output_trop" --model-file "models/Resnet_trop.model"
```

For published-data verification, use the exact archived trained model, not a
newly trained model. The original training script randomly shuffled samples
without explicitly seeding NumPy. Retraining need not be bitwise identical.
Only load pickle-based models obtained from a trusted source.

## Numerical validation

Compare a separate reference directory and the executable-generated directory
for identical inputs and model. For SLDCT use `Data`, for RMSF use `output`.

```powershell
python main.py compare --reference-dir "D:\reference" --candidate-dir "D:\new_results" --key Data
```

The default tolerances are zero. If nonzero tolerances are scientifically
justified, report them along with measured differences. The command reports
nonmatching filenames, shapes, NaN/Inf masks and numerical values.

## Data Availability

The final fused NO2 products are available on Zenodo:

- NO2 TotVCD: https://doi.org/10.5281/zenodo.20388990
- NO2 TroVCD: https://doi.org/10.5281/zenodo.20411711
