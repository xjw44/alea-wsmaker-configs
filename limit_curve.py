import os
import yaml
import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats
from copy import deepcopy

import matplotlib as mpl
from alea import Runner
from alea.utils import load_yaml
from inference_interface import toyfiles_to_numpy

mpl.rcParams["figure.dpi"] = 200
mpl.rcParams["figure.figsize"] = [5, 4]
mpl.rcParams["font.family"] = "serif"
mpl.rcParams["font.size"] = 9
mpl.rcParams["mathtext.fontset"] = "dejavuserif"

# ── configuration ────────────────────────────────────────────────────────────
_REPO = os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH     = os.path.join(_REPO, "configs", "unbinned_wimp_statistical_model_simple_scdms_0.5_wimp_mat.yaml")
TEMPLATE_FOLDER = os.path.join(_REPO, "templates")

REF_XSEC = 1e-39   # cm^2; wimp_rate_multiplier=1 corresponds to this cross-section
N_MC     = 100     # toy experiments per mass point
CL       = 0.9

# WIMP masses [GeV/c^2] — must have a matching wimp{mass:d}gev_template.ii.h5 in templates/
WIMP_MASSES = [0.5, 1, 2, 3, 4, 5]

# ── loop over masses ──────────────────────────────────────────────────────────
base_config = load_yaml(CONFIG_PATH)
base_config["likelihood_config"]["template_folder"] = TEMPLATE_FOLDER

median_uls  = []   # median upper limit on wimp_rate_multiplier
band_1sigma = []   # (low, high) 1σ band
band_2sigma = []   # (low, high) 2σ band
masses_done = []

for mass in WIMP_MASSES:
    mass_str = f"{mass:g}"
    template_file = os.path.join(TEMPLATE_FOLDER, f"wimp_template_mass_{mass_str}_xsec_-39_ph_res_0_payload_cut.ii.h5")
    if not os.path.exists(template_file):
        print(f"Skipping {mass} GeV — template not found: {template_file}")
        continue

    print(f"Running {mass} GeV ...")

    # Deep-copy config and set this mass
    model_config = deepcopy(base_config)
    model_config["parameter_definition"]["wimp_mass"]["nominal_value"] = mass
    for source in model_config["likelihood_config"]["likelihood_terms"][0]["sources"]:
        if source["name"] == "wimp":
            source["template_filename"] = f"wimp_template_mass_{mass_str}_xsec_-39_ph_res_0_payload_cut.ii.h5"

    output_file = f"out_wimp{mass_str}gev.ii.h5"

    os.makedirs("configs/run", exist_ok=True)
    config_out = f"configs/run/config_wimp{mass_str}gev.yaml"
    with open(config_out, "w") as f:
        yaml.dump(model_config, f, default_flow_style=False)
    print(f"Saved config to {config_out}")

    runner = Runner(
        statistical_model="alea.models.blueice_extended_model.BlueiceExtendedModel",
        poi="wimp_rate_multiplier",
        hypotheses=["free"],
        n_mc=N_MC,
        generate_values={"wimp_rate_multiplier": 0.0},   # background-only toys
        compute_confidence_interval=True,
        toydata_mode="generate",
        output_filename=output_file,
        **model_config,
    )
    runner.run()

    results = toyfiles_to_numpy(output_file)
    uls = results["free"]["ul"] * REF_XSEC   # convert multiplier → cm^2

    median_uls.append(np.quantile(uls, stats.norm().sf(0)))
    band_1sigma.append((
        np.quantile(uls, stats.norm().sf(-1)),
        np.quantile(uls, stats.norm().sf(1)),
    ))
    band_2sigma.append((
        np.quantile(uls, stats.norm().sf(-2)),
        np.quantile(uls, stats.norm().sf(2)),
    ))
    masses_done.append(mass)

# ── plot ──────────────────────────────────────────────────────────────────────
masses_done = np.array(masses_done)
median_uls  = np.array(median_uls)
band_1sigma = np.array(band_1sigma)
band_2sigma = np.array(band_2sigma)

fig, ax = plt.subplots()

ax.fill_between(masses_done, band_2sigma[:, 0], band_2sigma[:, 1],
                color="gold", label=r"95% expected band")
ax.fill_between(masses_done, band_1sigma[:, 0], band_1sigma[:, 1],
                color="limegreen", label=r"68% expected band")
ax.plot(masses_done, median_uls, "k--", label="Median expected limit")

ax.set_xlabel(r"WIMP mass [GeV/$c^2$]")
ax.set_ylabel(r"WIMP-nucleon cross-section [cm$^2$]")
ax.set_xscale("log")
ax.set_yscale("log")
ax.legend(loc="upper left")
ax.set_title(f"90% CL sensitivity ({N_MC} toys per mass point)")

fig.tight_layout()
fig.savefig("limit_curve.png", dpi=300, bbox_inches="tight")
print("Saved limit_curve.png")
