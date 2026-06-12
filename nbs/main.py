import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats
from copy import deepcopy

from alea import BlueiceExtendedModel

# Just some plotting settings
import matplotlib as mpl

from alea import Runner
from alea.utils import load_yaml
from inference_interface import toyfiles_to_numpy

mpl.rcParams["figure.dpi"] = 200
mpl.rcParams["figure.figsize"] = [4, 3]
mpl.rcParams["font.family"] = "serif"
mpl.rcParams["font.size"] = 9
mpl.rcParams["mathtext.fontset"] = "dejavuserif"

import os as _os
config_path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "configs", "unbinned_wimp_statistical_model_simple_scdms.yaml")
# model = BlueiceExtendedModel.from_config(config_path)

# print(model.parameters)

# data = model.generate_data()
# print(data.keys())
# print(data["det1"])
# print(data["det1"].dtype.names)
# source_name_list = model.get_source_name_list(likelihood_name="det1")
# print(source_name_list)

# for i, source_name in enumerate(source_name_list):
#     mask = data["det1"]["source"] == i
#     x = data["det1"]["e_ph"][mask]

#     edges = np.geomspace(10, 2000, 201)
#     counts, _ = np.histogram(x, bins=edges)

#     plt.stairs(counts, edges, label=source_name)

# plt.xlabel("e_ph [eV]")
# plt.ylabel("Counts / bin")
# plt.xscale("log")
# plt.legend()

# plt.savefig("plots/alea_e_ph_det1_hist.pdf", dpi=300, bbox_inches="tight")
# plt.clf()

# print(model.get_expectation_values())

# for i, source_name in enumerate(source_name_list):
#     mask = data["det1"]["source"] == i
#     print(f"Source {source_name} has {np.sum(mask)} events.")

# print(model.get_expectation_values(wimp_rate_multiplier=10.0))

# wimp_rich_data = model.generate_data(wimp_rate_multiplier=10.0)
# for i, source_name in enumerate(source_name_list):
#     mask = wimp_rich_data["det1"]["source"] == i
#     print(f"Source {source_name} has {np.sum(mask)} events.")

# for tritium_res_shift, c in zip([1, 0, -1], ["crimson", "k", "dodgerblue"]):
#     data = model.generate_data(tritium_res_shift=tritium_res_shift)
#     mask = data["det1"]["source"] == source_name_list.index("tritium")

#     x = data["det1"]["e_ph"][mask]
#     edges = np.geomspace(10, 2000, 201)
#     counts, _ = np.histogram(x, bins=edges)

#     plt.stairs(counts, edges, label=f"tritium_res_shift={tritium_res_shift}", color=c)
# plt.xlabel("e_ph [eV]")
# plt.ylabel("Counts / bin")
# plt.xscale("log")
# plt.legend()
# # Save figure
# plt.savefig("plots/tritium_res_shift_comparison.pdf", dpi=300, bbox_inches="tight")
# plt.clf()   # clear current figure

# print(model.parameters.tritium_res_shift.blueice_anchors)

# tritium_res_shift = 1.42
# data = model.generate_data(tritium_res_shift=tritium_res_shift)
# mask = data["det1"]["source"] == source_name_list.index("tritium")
# x = data["det1"]["e_ph"][mask]
# edges = np.geomspace(10, 2000, 201)
# counts, _ = np.histogram(x, bins=edges)

# plt.stairs(counts, edges, label=f"tritium_res_shift={tritium_res_shift}", color="mediumseagreen")
# plt.xlabel("e_ph [eV]")
# plt.ylabel("Counts / bin")
# plt.xscale("log")
# plt.legend()

# # Save figure
# plt.savefig("plots/tritium_res_shift_1p42.pdf", dpi=300, bbox_inches="tight")
# plt.clf()   # clear current figure

################################### limit part

# initialize
model = BlueiceExtendedModel.from_config(config_path)

# generate and assign data
data = model.generate_data()
model.data = data

best_fit, max_ll = model.fit()
print(best_fit)

print(model.get_expectation_values(**best_fit))

print(model.minuit_object)

print(model.parameters)

best_fit_c, max_ll_c = model.fit(wimp_rate_multiplier=0.0)
print(best_fit_c)
print(model.minuit_object)

print(model.get_expectation_values(**best_fit_c))

# copied_data = {}
# copied_data["det1"] = deepcopy(model.data["det1"])
# copied_data["ancillary"] = deepcopy(model.data["ancillary"])
# # Set ancillary measurement of er_rate_multiplier to nominal value
# nominal_er = model.parameters.er_rate_multiplier.nominal_value
# copied_data["ancillary"]["er_rate_multiplier"][0] = nominal_er

# # Assign data with nominal ancillary measurement
# model.data = copied_data

