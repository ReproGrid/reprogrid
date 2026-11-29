# Data attribution

Anna Büttner and Hans Würfel, *Complex-Phase, Data-Driven Identification of Grid-Forming Inverter Dynamics*, version 1, 5 September 2024. [Zenodo record](https://doi.org/10.5281/zenodo.13693388) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The record identifies Creative Commons Attribution 4.0 International as its license. ReproGrid selected ten electrical signal columns from five public test cases, converted the CSV values to compressed floating-point NumPy arrays, and extracted parameter vectors for the published discrete models from the repository's HDF5 files. The inputs in this directory and the measured channels of the numerical results retain the upstream data license. Predictions and diagnostics are computed by ReproGrid.

Column order in each signals array is t, v_d, v_q, i_d, i_q, P_ref, Q_ref, Δν, ΔP, ΔQ. The manifest contains checksums of the transformed inputs. The upstream ZIP MD5 is f70725209f1b3d639168f100a403a559. The software license notice from the original deposit is retained in UPSTREAM-LICENSE.txt.
