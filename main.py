"""Single public entry point for the SLDCT and RMSF executables."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def matlab_string(value):
    return "'" + str(value).replace("'", "''") + "'"


def existing_dir(value):
    p = Path(value).expanduser().resolve()
    if not p.is_dir():
        raise argparse.ArgumentTypeError(f"Directory not found: {p}")
    return p


def existing_file(value):
    p = Path(value).expanduser().resolve()
    if not p.is_file():
        raise argparse.ArgumentTypeError(f"File not found: {p}")
    return p


def output_path(value):
    return Path(value).expanduser().resolve()


def sldct(args):
    exe = shutil.which(args.matlab)
    if exe is None:
        raise FileNotFoundError("MATLAB not found; use --matlab with the full executable path.")
    paths = [args.input_dir, args.hour_dir, args.day_dir]
    if len(set(paths)) != 3:
        raise ValueError("Input, hourly, and daily directories must all differ.")
    if not (HERE / 'SLDCT_core.p').is_file():
        raise FileNotFoundError("SLDCT_core.p is missing beside main.py.")
    call = (
        f"addpath({matlab_string(HERE)}); "
        f"SLDCT_core({matlab_string(paths[0])},{matlab_string(paths[1])},"
        f"{matlab_string(paths[2])},{args.year},{matlab_string(args.product)});"
    )
    subprocess.run([exe, "-batch", call], cwd=HERE, check=True)


def train(args):
    from RMSF_core import train_model
    train_model(args.train_data, args.model_file)


def predict(args):
    from RMSF_core import predict_model
    predict_model(args.input_dir, args.output_dir, args.model_file)


def load_mat_array(path, key):
    import scipy.io
    import h5py

    if h5py.is_hdf5(path):
        with h5py.File(path) as f:
            return f[key][:]
    return scipy.io.loadmat(path, variable_names=[key])[key]


def compare(args):
    """Check corresponding MAT arrays, reporting differences rather than hiding them."""
    import numpy as np

    if args.atol < 0 or args.rtol < 0:
        raise ValueError("Tolerances must be nonnegative.")
    a = args.reference_dir
    b = args.candidate_dir
    names_a = {p.name for p in a.glob('*.mat') if p.is_file()}
    names_b = {p.name for p in b.glob('*.mat') if p.is_file()}
    if not names_a:
        raise ValueError("No reference MAT files.")
    missing = names_a - names_b
    extra = names_b - names_a
    if missing or extra:
        print("Missing files:", sorted(missing))
        print("Extra files:", sorted(extra))
    failures = len(missing) + len(extra)
    max_abs = 0.0
    for name in sorted(names_a & names_b):
        x = load_mat_array(a / name, args.key)
        y = load_mat_array(b / name, args.key)
        if x.shape != y.shape:
            print("SHAPE MISMATCH", name, x.shape, y.shape)
            failures += 1
            continue
        finite_x = np.isfinite(x)
        finite_y = np.isfinite(y)
        masks_match = (
            np.array_equal(finite_x, finite_y)
            and np.array_equal(np.isnan(x), np.isnan(y))
            and np.array_equal(np.isposinf(x), np.isposinf(y))
            and np.array_equal(np.isneginf(x), np.isneginf(y))
        )
        if masks_match and finite_x.any():
            diff = float(np.max(np.abs(x[finite_x] - y[finite_x])))
            max_abs = max(max_abs, diff)
        if not masks_match or not np.allclose(x, y, atol=args.atol, rtol=args.rtol, equal_nan=True):
            print("VALUE/MASK MISMATCH", name)
            failures += 1
    print(f"Compared {len(names_a & names_b)} matched files; failures={failures}; max finite abs diff={max_abs:.17g}")
    if failures:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="task", required=True)

    s = sub.add_parser("sldct", help="Run short- and long-term MATLAB reconstruction.")
    s.add_argument("--input-dir", type=existing_dir, required=True)
    s.add_argument("--hour-dir", type=output_path, required=True, help="Short-term output directory.")
    s.add_argument("--day-dir", type=output_path, required=True, help="Long-term output directory.")
    s.add_argument("--year", type=int, required=True)
    s.add_argument("--product", choices=["trop", "total"], required=True)
    s.add_argument("--matlab", default="matlab")
    s.set_defaults(func=sldct)

    t = sub.add_parser("train", help="Train RMSF using prepared training samples.")
    t.add_argument("--train-data", type=existing_file, required=True)
    t.add_argument("--model-file", type=output_path, required=True)
    t.set_defaults(func=train)

    p = sub.add_parser("predict", help="Predict using a trusted archived RMSF model.")
    p.add_argument("--input-dir", type=existing_dir, required=True)
    p.add_argument("--output-dir", type=output_path, required=True)
    p.add_argument("--model-file", type=existing_file, required=True)
    p.set_defaults(func=predict)

    v = sub.add_parser("compare", help="Compare original and new MAT output directories.")
    v.add_argument("--reference-dir", type=existing_dir, required=True)
    v.add_argument("--candidate-dir", type=existing_dir, required=True)
    v.add_argument("--key", choices=["Data", "output"], required=True)
    v.add_argument("--atol", type=float, default=0.0)
    v.add_argument("--rtol", type=float, default=0.0)
    v.set_defaults(func=compare)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
