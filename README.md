# alea-wsmaker
-------

`alea-wsmaker` is a blueice-based unbinned likelihood pipeline for SuperCDMS SNOLAB WIMP searches.

## Installation

### alea

Install [alea](https://github.com/XENONnT/alea) in a directory parallel to `alea-wsmaker`:

```
git clone https://github.com/XENONnT/alea.git
```

### alea-wsmaker

Requires a separate conda environment for compatibility with the NR signal generation tool [darklim](https://github.com/spice-herald/DarkLim). To install:

```
conda create -n darklim-py310 -c conda-forge python=3.10.19 numpy=1.26.4 pip
conda activate darklim-py310
python -m pip install darklim==0.1.3
python -m pip uninstall -y numpy
conda install -c conda-forge --force-reinstall "numpy=1.26.4"
python -c "import numpy, darklim; print(numpy.__version__)"
```

## Local configuration

Before running anything, edit `local_config.py` in the repo root and set `SIGNAL_MODELS_DIR` to the directory on your machine that contains the `WIMP_NuclearScattering/` and `SignalCommon/` packages:

```python
# local_config.py
SIGNAL_MODELS_DIR = "/path/to/your/supercdms/SignalModels"
```

Also place the required input files in an `inputs/` subdirectory of the repo (this folder is gitignored):

```
inputs/
  HV_disc_bkgSNOLAB_detSNOLAB_cons.mat   # MATLAB background/signal spectra
  GeHV_1_3.root                           # ROOT tritium background (optional)
```

The MATLAB `.mat` file is available on SDF at:

```
/sdf/data/supercdms/workarea/analysis/jxiong/workdir/share_root/matlab_files/HV_disc_bkgSNOLAB_detSNOLAB_cons.mat
```

To access SDF:

```
ssh username@s3dflogin-mfa.slac.stanford.edu
ssh -X cdms.sdf
```

More instructions are [here](https://confluence.slac.stanford.edu/spaces/CDMS/pages/388851034/Using+Singularity+Apptainer+Releases+on+SLAC).

## Workflow

Activate the environment first:

```
conda activate darklim-py310
```

**1. Generate templates**

Produces tritium (ER) and WIMP (NR) templates with resolution smearing and analysis cut applied:

```
bash gen_template.sh
```

This writes `.ii.h5` files to `templates/`. Edit the script to toggle which templates are generated (resolution variations, yield, cut, etc.).

**2. Plot templates**

Inspect the generated templates and verify the analysis threshold:

```
bash plot_template.sh
```

Plots are saved to `plots/`.

**3. Run statistical model (notebook)**

Open and run `main_limit.ipynb` to build the blueice model, generate toys, and compute upper limits for a single mass point.

**4. Generate the limit curve**

Loop over all WIMP masses and produce the 90% CL sensitivity band:

```
python limit_curve.py
```

Output is saved to `limit_curve.png`.

## MATLAB validation

### Input

The MATLAB validation path uses the spectra in:

```
/sdf/data/supercdms/workarea/analysis/jxiong/workdir/share_root/matlab_files/HV_disc_bkgSNOLAB_detSNOLAB_cons.mat
```

### Workflow

Generate the MATLAB-derived background and WIMP templates:

```
bash gen_template.sh
```

This creates `matlab-*_payload_cut.ii.h5` templates in `templates/`, including backgrounds and all 50 MATLAB WIMP mass indices.

Plot the MATLAB input spectra for cross-checks:

```
bash plot_matlab.sh
```

Use the MATLAB-specific notebooks to inspect the statistical model and a single mass-point limit:

```
nbs/main_model_matlab.ipynb
nbs/main_limit_matlab.ipynb
```

To run the full MATLAB-template limit curve over the mass grid:

```
python limit_curve_mat.py
```

The limit script writes per-mass toy outputs to `output/` and saves the curve to `limit_curve.png`.
