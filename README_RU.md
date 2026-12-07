# Исследования локального инференса на DGX Spark

75 измерений: [Qwen3.6 Q8_0 (45)](reports/qwen3.6/README_RU.md) и [Flash-Next UD-Q2_K_XL (30)](reports/flash-next/README_RU.md). Главный вывод: высокая скорость токенов не гарантирует быстрое выполнение задачи Hermes.

[Таблица всех измерений](measurements.csv). Два исследования не объединяются в единый рейтинг движков.
## ПДК-001 v1.1 — экспериментальный датасет: токеномика цифровых компаний

[`datasets/pdk-001/`](datasets/pdk-001/) — открытый воспроизводимый комплект конфигурационного исследования ПДК-001: 19 включённых серий бенчмарка (15 полных, 4 частичных) модели Qwen3.8-Flash-Next на одном NVIDIA DGX Spark при замороженной батарее из 29 заданий цифрового агента с 8 одновременными исполнителями. Комплект содержит показовые результаты (`runs.csv`, 2695 записей), определения заданий (`tasks.csv`), телеметрию, полные ответы модели (`benchmark.jsonl`), скрипт пересчёта метрик, манифест и лицензию CC BY 4.0. См. [`datasets/pdk-001/README.md`](datasets/pdk-001/README.md).

Релиз: [`pdk-001-v1.1`](https://github.com/kdesyatkin-code/dgx-spark-inference-benchmarks/releases/tag/pdk-001-v1.1) (архив утверждённого датасета).

Запись датасета на Zenodo (DOI версии): [10.5281/zenodo.24907705](https://doi.org/10.5281/zenodo.24907705).  
Связанная научная статья (препринт, один DOI на английскую и русскую редакции): [10.5281/zenodo.24912498](https://doi.org/10.5281/zenodo.24912498).

*English edition:* [README.md](README.md).


Комплект v1.0: оба исходных архива Flash-Next включены; все 15 измерений времени Ollama и хеши заданий сверены. Новая серия IQ4 ещё не проведена.

## Цитирование

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24739671.svg)](https://doi.org/10.5281/zenodo.24739671)

> Десяткин К. Independent NVIDIA DGX Spark Inference Benchmarks — Strata vs Ollama (75 measurements) : данные исследования. — Zenodo, 2026. — DOI: 10.5281/zenodo.24739671. Лицензия CC BY 4.0.
