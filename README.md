# DGX Spark inference benchmarks

Independent, single-device comparison of local Qwen inference through Ollama and Strata, with direct API and Hermes end-to-end workloads. Measurements dated 2026-11-24.

| Study | Configurations | Runs |
|---|---|---:|
| [Qwen3.6 Q8_0](reports/qwen3.6/README.md) | Ollama 0.32.15; Strata 4/2 slots | 45 |
| [Flash-Next UD-Q2_K_XL](reports/flash-next/README.md) | Ollama 0.40.18; Strata DFlash2 | 30 |

Key finding: faster direct decode does not necessarily yield faster agent task completion. Qwen3.6 and Flash-Next are separate studies; do not pool results as an engine ranking.

[Russian overview](README_RU.md) · [Methodology](methodology/README.md) · [All 75 measurements](measurements.csv) · [Evidence status](EVIDENCE.md) · [Publication drafts](community/README.md)
## PDK-001 v1.1 — experimental dataset: Tokenomics of Digital Companies

[`datasets/pdk-001/`](datasets/pdk-001/) — the open reproducibility kit for the PDK-001 configuration study: 19 included benchmark runs (15 complete, 4 partial) of Qwen3.8-Flash-Next on a single NVIDIA DGX Spark under a frozen 29-task digital-company agent battery with 8 concurrent workers. The kit ships task-level results (`runs.csv`, 2,695 records), task definitions (`tasks.csv`), telemetry, full model answers (`benchmark.jsonl`), the metric-recomputation script, manifest and CC BY 4.0 license. See [`datasets/pdk-001/README.md`](datasets/pdk-001/README.md).

Release: [`pdk-001-v1.1`](https://github.com/kdesyatkin-code/dgx-spark-inference-benchmarks/releases/tag/pdk-001-v1.1) (archive of the approved dataset).

Zenodo dataset record (versioned DOI): [10.5281/zenodo.24907705](https://doi.org/10.5281/zenodo.24907705).  
Companion scientific article (preprint, one DOI for the English and Russian editions): [10.5281/zenodo.24912498](https://doi.org/10.5281/zenodo.24912498).

*Russian edition of this dataset section:* [README_RU.md](README_RU.md).


**v1.0:** both Flash-Next exports included; all 15 Ollama wall measurements and fixture hashes verified against the original export. No statistical significance claim. The planned IQ4 series is not included.

## Citation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24739671.svg)](https://doi.org/10.5281/zenodo.24739671)

> Desyatkin, K. (2026). *Independent NVIDIA DGX Spark Inference Benchmarks — Strata vs Ollama (75 measurements)* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24739671 (CC BY 4.0)
