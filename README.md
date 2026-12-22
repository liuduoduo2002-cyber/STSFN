# SLDCT and RMSF executable research package

`main.py` is the public entry point. The SLDCT and RMSF implementations are
distributed as MATLAB P-code and a Windows CPython extension, respectively.
The release requires a compatible MATLAB installation (including Image
Processing Toolbox and Parallel Computing Toolbox for the original algorithm
and parallel loops), the Python version/architecture matching the extension,
and the original RMSF dependencies, including PyTabKit, PyTorch, NumPy, SciPy,
h5py and scikit-learn. Consult the build manifest and MATLAB environment record.

## SLDCT

Use already gridded and quality-controlled GEMS files. Each input MATLAB
file contains a variable named `data`, with 1001 latitude rows and 1401
longitude columns; filenames must contain the date and UTC time
(`yyyymmdd_HHMM`). Provide distinct input, short-term, and long-term
directories. Use a fresh output directory to avoid mixing versions.

```powershell
python main.py sldct --input-dir "F:\GEMS_NO2\2025GridQA\trop" --hour-dir "F:\GEMS_NO2\2025DCT\Hour\trop" --day-dir "F:\GEMS_NO2\2025DCT\Day\trop" --year 2025 --product trop
```

Use `--product total` for the manuscript's TotVCD parameter preset. Its numerical
agreement with the original TotVCD production version must be verified before
this package is represented as the exact research release. The SLDCT outputs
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
python main.py train --train-data "F:\GEMS_NO2\trainData\trainData_trop_2324.mat" --model-file "D:\models\Resnet_trop.model"
python main.py predict --input-dir "F:\GEMS_NO2\2023ML\input\trop" --output-dir "F:\GEMS_NO2\2023ML\output" --model-file "D:\models\Resnet_trop.model"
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

The compiled package alone does not certify reproducibility. Before depositing
it as a formal release, verify the source and model provenance, exact output
agreement, dependency versions, and third-party license requirements.
