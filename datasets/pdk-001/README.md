# PDK-001 Open Reproducibility Kit — Local LLM Inference Benchmark for Autonomous AI Employees (DGX Spark)

Open experimental dataset of the study of **tokenomics of a digital company and autonomous local AI**:
19 included benchmark runs (15 complete, 4 partial) of one open Mixture-of-Experts LLM on a single edge machine (NVIDIA GB10 / DGX Spark,
128 GiB unified memory), under a frozen battery of representative digital-company agent tasks with
8 concurrent AI workers (one single-channel comparison), 6 repeats per complete configuration. Companion publications:
[GitHub](https://github.com/kdesyatkin-code/dgx-spark-inference-benchmarks) ·
[Zenodo (PDK-001 dataset, DOI 10.5281/zenodo.24907705)](https://doi.org/10.5281/zenodo.24907705) ·
[Zenodo](https://doi.org/10.5281/zenodo.24739671).

**Citation / license:** see `LICENSE` (CC BY 4.0). Russian summary below the English text.

## 1. Study goals

Programme PDK-001 ("tokenomics of a digital company"), waves 1–3 measurements, analysis waves 1–5.
Goals, as approved in the programme (no post-hoc goals are added):

1. Measure how an inference stack configuration (model quantization build, PLE-table placement tier,
   conversation/prefix caches, resident KV, row-cache, batching organization) affects throughput,
   task-token cost and answer quality for an *agentic* workload of a digital company.
2. Establish a reproducible single-channel and 8-channel baseline for one open model on one edge machine.
3. Provide verifiable numeric evidence for the research programme's questions (scaling, warm-up/reuse,
   quantization-vs-organization decomposition, memory-lever effects).

## 2. Hardware

Single machine, all runs: **NVIDIA DGX Spark (GB10), 128 GiB unified memory**, NVMe storage,
Linux aarch64 (CUDA 13), 16 GiB swap. Engine builds `0.1.67` and `0.1.69` (linux-aarch64-cuda13,
MTP speculative decoding enabled). Direct VRAM telemetry is limited; memory pressure conclusions in
the analysis are indirect (see §8).

## 3. Experimental configurations

Model: one open MoE model (`Qwen3.8-Flash-Next`) in two public weight builds — NVFP4 GPTQ and
unsloth GGUF UD-Q2_K_XL (Dynamic v3.1) — plus a 26.8 GiB PLE table whose
placement tier is the main manipulated factor. S = tasks/h over run wall; P = correct/h.

| # | Run directory (timestamp) | Change from previous | n | status | S | P |
|---|---|---|---|---|---|---|
| 1 | NVFP4-BatchMTP-CLEAN-20261130-135738 | first of the series | 174 | complete | 70.13 | 64.89 |
| 2 | Q2-BatchMTP-ISOLATED-20261130-172925 | model NVFP4→Q2, PLE FP8→pack-RAM | 174 | complete | 128.99 | 118.61 |
| 3 | NVFP4-IQ4-PLE-RAM-BatchMTP-20261130-192754 | PLE FP8→IQ4_NL pinned in RAM | 24 | partial (aborted by operator) | 13.92 | 12.18 |
| 4 | Q2-Continuous-BatchMTP-20261130-212536 | = #2, continuous lanes | 174 | complete | 106.89 | 97.07 |
| 5 | NVFP4-IQ4-PLE-SSD-BatchMTP-20261130-232005 | PLE RAM→direct SSD | 174 | complete | 67.63 | 64.52 |
| 6 | NVFP4-IQ4-PLE-MMAP-BatchMTP-20261201-020257 | direct→mmap | 174 | complete | 66.46 | 61.50 |
| 7 | NVFP4-IQ4-PLE-SSD-CACHE32M-20261201-071846 | row-cache 1 MiB→32 MiB | 174 | complete | 60.75 | 57.26 |
| 8 | Q2-DIRECT-1M-BatchMTP-20261201-102747 | PLE direct + row-cache 1 MiB (A/B base of #9–#15) | 174 | complete | 257.77 | 239.99 |
| 9 | Q2-DIRECT-1M-KV64K-BatchMTP-20261201-112240 | kv-resident 32K→64K | 174 | complete | 198.47 | 188.21 |
| 10 | Q2-DIRECT-1M-DS0-BatchMTP-20261201-124748 | env only (batch-decode-share=0) | 174 | complete | 248.99 | 231.81 |
| 11 | Q2-DIRECT-1M-CC16-BatchMTP-20261201-141338 | conversation-cache slots 4→16 | 174 | complete | 244.56 | 233.32 |
| 12 | Q2-DIRECT-32M-BatchMTP-20261201-161056 | row-cache 1M→32M | 174 | complete | 245.53 | 227.19 |
| 13 | Q2-MMAP-1M-BatchMTP-20261201-170221 | direct→mmap (else = #8) | 174 | complete | 227.10 | 214.05 |
| 14 | Q2-DIRECT-1M-PF32K-BatchMTP-20261201-182302 | prefill chunk auto→fixed 32K | 174 | complete | 246.15 | 234.83 |
| 15 | Q2-DIRECT-32M-CC26G-BatchMTP-20261201-205600 | from #12 only conv-cache 30976→26624 MiB | 174 | complete | **264.18** | **241.40** |
| 16 | Q2-DIRECT-32M-CC26G-SINGLE-20261203-233516 | #15, **single lane** (1 concurrent task) | 174 | complete | 160.25 | 147.35 |
| u1 | (unregistered, 30.11 12:50:16) | NVFP4 attempt, not registered | 45 | partial (estimate, 40/45 timestamp pairs) | 45.16 | 34.12 |
| u2 | (unregistered, 30.11 13:44:08) | NVFP4 smoke, wall not measured | 8 | partial | — | — |
| u4 | (unregistered, 30.11 17:05:23) | Q2 fragment | 8 | partial | 46.03 | 46.03 |

One further empty attempt (30.11 17:02:32, 174 records, zero tokens, pure technical failures —
server not ready; 227.791 s total recorded client time, no usable inference measurements) is **excluded**; it is the only excluded launch. Total: **20 launch attempts —
15 complete runs, 4 partial runs, 1 excluded empty run.**

## 4. Experimental sample

Frozen battery of 33 task files; **29 were actually used** in the complete series (`sanity-T1..T4` are
included in the kit for completeness but were never launched). 6 repeats × 29 tasks = 174 task-repeats
per complete run; 2 695 rows across the 19 included runs. Task classes: instruction following
(sanity-I), retrieval (sanity-R), short tasks, record/summarize at 4k and 16k context, hash-table
concurrency suites, performance suites at 4k/16k. Russian-language battery; repeated prefixes across
repeats are intrinsic to the design (they drive the cache-reuse measurement).

## 5. Metrics methodology

The following aggregate metrics are recomputable from `runs.csv` with `scripts/compute_metrics.py` (see §10); companion statistical analyses are reported separately:

- **S** — throughput, tasks/h over the run wall (continuous runs: first-start to last-finish; segmented runs: sum of first-start to last-finish envelopes, split at gaps >600 s; unmeasured for the smoke test u2; u1 is an estimate from 40 timestamp pairs for 45 records).
- **C** — output tokens/h; **P** — correct verdicts/h; **N** — non-correct verdicts/h. These are the kit’s legacy symbols, not the programme’s separate S/T, C/T, P/T classification. Token-cost fields in this script count output tokens only; companion total-token costs use input + output without double-counting cache reads.
- **ρ** — cache-reuse share = cache-read input tokens / total input tokens, per (series, repeat); median of individual task ratios with measured positive input, then median of (series, repeat) medians. Repeat 1 is the cold-start group; repeats ≥2 are subsequent repeats, not a guaranteed plateau.
- **Ф-3** — parallel scaling ratio S(8 lanes)/S(1 lane) for the matched configuration pair #15/#16.
- Run numbering preserves the original internal run timestamps (directory names).

Methodology of wall reconstruction and Amdahl decomposition is documented in the companion wave materials (scaling study, warm-up study, memory-lever study) referenced from the publications.

## 6. Quality assessment methodology

Quality uses the frozen scorer v2 verdicts (deterministic, per task; `P = content_ok ∧ task_complete`):
CORRECT / INCORRECT / UNDETERMINED / TECH-FAIL. Verdicts were computed once on the dataset and are
carried unchanged in `runs.csv.verdict`. Aggregate over all 2 695 rows: 2 499 CORRECT, 182 INCORRECT,
12 UNDETERMINED, 2 TECH-FAIL. Statistical comparisons in the companion publications use McNemar exact
tests and cluster bootstrap over tasks; per-task expected values are in `tasks.csv` and
`runs.csv.expected_value/expected_kind`. The kit preserves the original verdicts and, where available, scorer diagnostics; it does not include the original scorer or original event JSONL. The original scorer v2 SHA-256 is `2f2e6d0e1e84d42c750b9f7cdc15aafa8eeb3b46463906d067678b6b2836e483`. Independent rescoring of the original answers is not supported by this release. Published answer hashes refer to redacted text, not the original scored content.

## 7. Main results (from this kit; full analyses in companion publications)

1. **Configuration #15 (Q2 GGUF, PLE direct + 32 MiB row-cache, conv-cache 26 GiB) is the best on both throughput and correct-throughput:** 264.18 tasks/h, 241.40 correct/h.
2. **Measured parallel gain of the same configuration, 8 lanes vs 1 lane: ×1.649** (264.18 / 160.25).
3. **Initial vs best configuration: ×3.77** (70.13 → 264.18 tasks/h); the joint change of weight build and PLE placement (run #1→#2) gives ×1.84; this is not an isolated quantization effect. Subsequent configurations differ in cache/organization settings.
4. **Quantization build showed no statistically significant quality difference** across the battery (pooled 93.7% vs 93.3%; paired McNemar p > 0.38), while NVFP4 runs were 3–4× slower; token cost per correct answer: Q2 −7.3%.
5. **Cache warm-up:** median reuse share ρ jumps from 82.79% (repeat 1, cold) to 99.82% (subsequent repeats ≥2, not necessarily a plateau), +17.02 pp; the concurrency class shows the largest gain (ρ 42% → 99%, duration ratio ×2.21).
6. **Memory levers are mostly negative or neutral:** kv-resident 64K −19.9%, conv-slots 16 −4.8%, mmap −8.8%, prefill 32K ≈ 0 (vs base #8, warm repeats); only conv-cache 26 GiB was positive (+6.3%, borderline noise). Pinning the 26.8 GiB PLE table in RAM was catastrophic (run #3, aborted); this is distinct from resident placement of expert weights. The SSD conversation-cache spill tier was saturated at its 32 GiB cap in all eight lever runs.
7. **Quality is flat across speed:** per-class accuracy ranges from 73.6% (16k record class) to 98.5% (retrieval), with the fastest configuration scoring within the same band as the slowest.

## 8. Limitations

- n = 1 configuration run (except the matched 8/1 pair); order not randomized — causal attribution of individual levers is bounded (explicit in the companion analyses).
- Single machine, single model family, single (Russian) battery with repeated prefixes; results do not transfer to unique-prefix or long multi-file workloads without separate justification.
- No direct VRAM telemetry in the dataset; memory-contention signals are indirect (spill, evictions, KV-hit, expert I/O counters).
- Wall-time reconstruction for segmented runs is timestamp-based; the single-lane run measured one channel only.
- Speculative-decoding (MTP) acceptance rates differ between configurations and can shift per-task difficulty.

## 9. Field descriptions

`runs.csv` (2 695 rows), one row per task-repeat:
`run_id` (stable pseudonymous identifier), `exp_id`/`series` (config number, see §3), `repeat` (1–6),
`profile` (generic role label of the executing agent), `case_id`, `case_class`, `wave`,
`run_status` (complete/partial/unregistered), `note`, `exit_code`, `error_message`,
`wall_s` (task duration), `duration_ms`, `started_ts`/`finished_ts` (ISO), `repeat_wall_s`,
`is_continuous`, `tokens_input`, `tokens_output`, `tokens_cache_read`, `tokens_cache_write`,
`tool_events`, `final_answer_chars`, `answer_sha256`, `expected_kind`, `expected_value`,
`verdict` (quality), `content_ok`, `task_complete`.
Restored from the original 2,521 retained records: `lane_seq`, `started_lane_rel_s`, `finished_lane_rel_s`, `returncode`, `has_summary`, `has_result_event`, `jsonl_truncated`, `expected_records`, `quality_codes`, `quality_flags`; `diagnostics_source` identifies availability (blank fields for the 174 single-channel records are not zeros). Original `answer_sha256` and `final_answer_chars` remain unchanged; `published_answer_sha256` and `published_answer_chars` describe the released UTF-8 response text; `answer_redacted` indicates a digest difference, blank for absent original answers. No original local paths or raw event logs are exported.

`tasks.csv` — frozen battery definition: task id, class/group, seed and limits, prompt, expected artefacts/values.
`benchmark.jsonl` — per-run model answers: `run_id`, `exp_id`, `task_id`, `profile`, `repeat`,
token fields, verdict fields, `response` (final agent answer text; workspace paths replaced with
`[FILE_nnn]` placeholders; neutral examples and internal document references also substituted). Original and released answer hashes are stored separately. Missing numeric observations are JSON null (not zero); absent responses retain empty text and null digest.
`telemetry.csv` — engine-side per-segment counters: `exp_id`, `source_dir` (original run directory),
`segment_seq`, `engine_started_ts`, `engine_build`, `prompt_events`, `prompt_tokens_total`,
`reused_total`, `read_total`, `kv_vram_hit_pct_median`, `kv_vram_hit_samples`,
`conv_cache_bytes_max`, `conv_cache_evictions_max`, `spilled_tokens_total`, `spilled_ssd_mb_max`,
`expert_file_read_mb`, `mtp_accepted_total`, `mtp_of_total`. 116 segment rows, covering series 1–15; no telemetry is supplied for #16 or the unregistered partial runs.

## 10. Reproducing the calculations

```
python3 scripts/compute_metrics.py        # reads ./runs.csv next to the kit root
```

Outputs: per-series S/C/P/N and token-cost table, verdict distribution, per-config reject rates,
ρ by (series, repeat) with cold/subsequent-repeat medians, Ф-3 ratio, per-class accuracy. Pure stdlib Python,
no external dependencies; deterministic; no network access.

File integrity (SHA-256; this block lists the seven other content files; HASHES.txt also covers README.md. HASHES.txt does not hash itself):

```
76649227e2f7257bc9bc001d927a2fddf8610a6b8988e2f499d9b58390a9d85d  LICENSE
22416229247c8da5c19effd1e0ef67d0302ae74533066bc5c285d3419c1c136f  manifest.json
0e5ea8b92cc61416677489703fff9a689fcb5c72166d2fd82d40fd338e12d52e  runs.csv
f7ca33185588cc7c92ecd081ca80ebc2364a41e1acd928a3eba53161a96909e0  tasks.csv
19a9a5bbba7ed4475371036308f3cb5baf006f5a38c5380a94daba52d20fdc83  telemetry.csv
0d4f4e7fcfe306d7463c4e919697b28f2cef36fdad674e5eb85221a94dff3e9b  benchmark.jsonl
327ac9e1a72251282a208843da083e5ca963354c4d1b9ab43e263cac8cb01138  scripts/compute_metrics.py
```

---

# Русское резюме

Открытый экспериментальный набор данных исследования **токеномики цифровой компании и автономного
локального ИИ** (программа ПДК-001, измерения волн 1–3). 19 включённых прогонов (15 полных, 4 частичных) бенчмарка одной открытой
MoE-модели `Qwen3.8-Flash-Next` на одной одноплатной машине NVIDIA DGX Spark (GB10, 128 GiB
объединённой памяти) на замороженной батарее задач агентов цифровой компании, 8 одновременных
ИИ-работников (№16 — 1 канал), 6 повторов на полную конфигурацию. Сопутствующие публикации:
[GitHub](https://github.com/kdesyatkin-code/dgx-spark-inference-benchmarks) ·
[Zenodo (PDK-001 dataset, DOI 10.5281/zenodo.24907705)](https://doi.org/10.5281/zenodo.24907705) ·
[Zenodo](https://doi.org/10.5281/zenodo.24739671). Лицензия — в файле `LICENSE`.

Краткое содержание английской редакции: §1 цели программы; §2 оборудование;
§3 конфигурации (таблица серий с исходной нумерацией прогонов: 15 полных, 4 частично результативных,
1 пустой запуск исключён — всего 20 попыток); §4 выборка (батарея 33 файла, использовано 29,
`sanity-T1..T4` не запускались); §5 методика метрик (S/C/P/N, доля переиспользования ρ по
(серия, повтор), Ф-3 = отношение производительности 8 каналов к 1 каналу для согласованной пары
конфигураций №15/№16); §6 методика качества (замороженные вердикты scorer v2: ПРАВИЛЬНО 2499 /
НЕПРАВИЛЬНО 182 / НЕОПРЕДЕЛИМО 12 / ТЕХОТКАЗ 2); §7 основные результаты (победитель №15 —
264.18 зад/ч, масштабирование ×1.649, рост от базовой конфигурации ×3.77, отсутствие значимой
разницы качества между сборками весов, доля переиспользования ρ 82.79%→99.82% (медианы первого и последующих повторов, не доказанное плато), отрицательные рычаги
памяти); §8 ограничения (n=1, одна машина, одна батарея, непрямая телеметрия VRAM); §9 описание
полей; §10 воспроизведение расчётов (`python3 scripts/compute_metrics.py`).

## Disclosure limitations / Ограничения раскрытия данных

Release 1.1 preserves all 2,695 included records, task prompts, telemetry and recorded verdicts. The original excluded attempt had zero tokens and 227.791 s of recorded client time; it remains excluded from inference metrics. Original absolute experiment timestamps, role labels, public author and repository links, configuration names and public model details are intentionally retained. This is a sanitized, pseudonymized dataset, not a guarantee of irreversible anonymization. Exact paths, internal example names and document references in answers have been replaced consistently. Redactions may affect text-level analysis; the recorded verdicts were assigned before redaction. No original agent event streams, internal instructions, source dataset paths or internal article worksheet are included. Original scorer v2 and the original single-channel event logs were unavailable for this release. Aggregate results can be reproduced from the supplied data; independent regeneration of original verdicts and all companion analyses cannot be claimed.

Редакция 1.1 сохраняет все 2 695 включённых записей, задания, телеметрию и вердикты. Исключённая попытка — нулевые токены, 227,791 с зарегистрированного клиентского времени, без пригодных измерений инференса. Дополнительные поля порядка исполнения и диагностики восстановлены по 2 521 исходной записи; для 174 записей №16 отсутствующие поля оставлены пустыми. Хеш исходного ответа сохранён, хеш опубликованного текста добавлен отдельно. Отсутствующие измерения в JSONL представлены null. Внутренние пути, имена примеров и обозначения инструкций заменены; даты экспериментов, публичное авторство, названия ролей, моделей и конфигураций сохранены. Это обезличенная публикационная версия с псевдонимами, а не гарантия невозможности повторной идентификации. Исходный scorer v2 и первичные event JSONL не входят в комплект: пересчитываются агрегаты по зафиксированным вердиктам, но не сами исходные вердикты. Сопоставление №1→№2 (×1,84) отражает совместное изменение сборки весов и размещения PLE, а не изолированный эффект квантизации. Доля ρ — медиана индивидуальных отношений cache_read/input по серии и повтору, затем медиана этих медиан; повторы 2+ не означают гарантированное плато. Серия №u1 — оценка по неполному временному покрытию, u2 — длительность серии не измерена. Телеметрия: 116 сегментов, серии №1–15. Внутренние документы и исходные логи не публикуются.
