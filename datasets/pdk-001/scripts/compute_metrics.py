#!/usr/bin/env python3
"""ПДК-001 вычислитель метрик открытого набора.

Читает ТОЛЬКО runs.csv открытого комплекта,
лежащие рядом (на уровень выше каталога scripts/). Выводит метки §9:
пропускную способность, токены, распределение вердиктов, холодный/тёплый ρ.

Методики (совпадают с методикой волн, см. README):
  * wall_серии = max(finished_ts) - min(started_ts) по непрерывному сегменту
    (разрыв > SEGMENT_GAP_s делит серию на сегменты; wall = сумма сегментов).
    Для exp16 (одноканальный) timestamps нет в P5-формате — wall = сумма
    wall_s (client-время) при одной активной сессии.
  * S = N_задач / wall_серии (задач/час); C — выводимых токенов/час;
    P = верных ответов/час; N = отказов/час (вердикт != ПРАВИЛЬНО).
  * ρ (доля переиспользования контекста) = tokens_cache_read / tokens_input
    (tokens_input включает кэшированную часть — определение программы E2.3);
    медиана индивидуальных долей по (серия, повтор), затем медиана этих медиан.
    Повторы 2+ — последующие, не обязательно достигшие плато.
"""
import csv, json, os, statistics, sys
from collections import defaultdict, Counter
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEGMENT_GAP_S = 600.0

def parse_ts(s):
    s = (s or '').strip()
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None

def num(x, cast=float, dflt=0.0):
    try: return cast(x)
    except (TypeError, ValueError): return dflt

def main():
    with open(os.path.join(ROOT, 'runs.csv'), newline='', encoding='utf-8') as f:
        runs = list(csv.DictReader(f))

    # ---- wall по сегментам времени (P5) ----
    by_exp = defaultdict(list)
    for r in runs:
        by_exp[r['exp_id']].append(r)

    out = {}
    for exp, rs in sorted(by_exp.items()):
        pts = sorted((p for p in ((parse_ts(r['started_ts']), parse_ts(r['finished_ts']))
                                  for r in rs) if p[0] and p[1]))
        wall = 0.0
        method = 'ts-segments'
        if exp == "u2_134408":
            # Smoke attempt: one timestamp pair cannot describe the whole run.
            method = "not-measured (smoke)"
        elif pts:
            seg_start, seg_max = pts[0]
            for s, e in pts[1:]:
                if s - seg_max > SEGMENT_GAP_S:
                    wall += seg_max - seg_start
                    seg_start, seg_max = s, e
                else:
                    seg_max = max(seg_max, e)
            wall += seg_max - seg_start
        else:
            # одноканальная серия: wall = сумма стен повторов (repeat_wall_s)
            rw = {}
            for r in rs:
                v = num(r.get('repeat_wall_s'))
                if v: rw[r['repeat']] = v
            if rw:
                method = 'sum-repeat-wall (single-lane)'
                wall = sum(rw.values())
            else:
                method = 'sum-client-s (single-lane)'
                wall = sum(num(r['wall_s']) for r in rs)
        n = len(rs)
        # A partial run with incomplete timestamps is an estimate, not a fully measured series.
        if method == 'ts-segments' and len(pts) < n:
            method = 'ts-segments (partial coverage; estimate)'
        tok_out = sum(num(r['tokens_output'], int) for r in rs)
        correct = sum(1 for r in rs if r['task_complete'] in ('True', 'true', '1'))
        rejects = sum(1 for r in rs if r['verdict'] and r['verdict'] != 'ПРАВИЛЬНО')
        h = wall / 3600.0
        out[exp] = {
            'n_tasks': n, 'timestamp_pairs': len(pts), 'measured_client_wall_count': sum(bool(r['wall_s']) for r in rs),
            'wall_h': round(h, 4), 'wall_method': method,
            'S_tasks_per_h': round(n / h, 2) if h > 0 else None,
            'C_tok_out_per_h': round(tok_out / h, 1) if h > 0 else None,
            'P_correct_per_h': round(correct / h, 2) if h > 0 else None,
            'N_reject_per_h': round(rejects / h, 2) if h > 0 else None,
            'tokens_output_total': int(tok_out),
            'tokens_output_per_task': round(tok_out / n, 1) if n else None,
            'tokens_output_per_correct': round(tok_out / correct, 1) if correct else None,
            'tokens_output_per_reject': round(tok_out / rejects, 1) if rejects else None,
        }
    print('=== Метрики пропускной способности по сериям (из runs.csv) ===')
    print(json.dumps(out, ensure_ascii=False, indent=1))

    # ---- S(8)/S(1) ----
    s8 = out.get('15', {}).get('S_tasks_per_h')
    s1 = out.get('16', {}).get('S_tasks_per_h')
    if s8 and s1:
        print('\n=== Ф-3: S(8)/S(1) ===')
        print('S(exp15, 8 каналов)=%.2f  S(exp16, 1 канал)=%.2f  отношение=%.3f' % (s8, s1, s8 / s1))

    # ---- вердикты ----
    print('\n=== Распределение вердиктов (все серии) ===')
    c = Counter(r['verdict'] for r in runs)
    print(json.dumps(dict(c), ensure_ascii=False))

    # ---- отказы по конфигурациям ----
    rej = defaultdict(lambda: [0, 0])
    for r in runs:
        if r['verdict']:
            rej[r['exp_id']][1] += 1
            if r['verdict'] != 'ПРАВИЛЬНО':
                rej[r['exp_id']][0] += 1
    print('\n=== Отказы (вердикт != ПРАВИЛЬНО) по конфигурациям ===')
    print(json.dumps({k: {'rejects': v[0], 'total': v[1],
                          'pct': round(100.0 * v[0] / v[1], 2)}
                      for k, v in sorted(rej.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99)},
                     ensure_ascii=False))

    # ---- холодный/тёплый ρ ----
    rho = defaultdict(list)
    for r in runs:
        cr = num(r['tokens_cache_read'], int); ti = num(r['tokens_input'], int)
        if ti > 0:
            rho[(r['exp_id'], r['repeat'])].append(100.0 * cr / ti)
    print('\n=== ρ (доля переиспользования), медиана индивидуальных долей % по (серия, повтор) ===')
    med = {f'{e}r{p}': round(statistics.median(v), 2) for (e, p), v in sorted(rho.items())}
    print(json.dumps(med, ensure_ascii=False, indent=1))
    r1 = [statistics.median(v) for (e, p), v in rho.items() if p in ('1', 1)]
    warm = [statistics.median(v) for (e, p), v in rho.items() if p not in ('1', 1)]
    if r1 and warm:
        print('медиана r1 (холодный старт): %.2f  медиана последующих повторов 2+ (не обязательно плато): %.2f  разрыв: %.2f п.п.' %
              (statistics.median(r1), statistics.median(warm), statistics.median(warm) - statistics.median(r1)))

    # ---- качество по классам ----
    cl = defaultdict(lambda: [0, 0])
    for r in runs:
        if r['task_complete']:
            cl[r['case_class']][1] += 1
            if r['task_complete'] in ('True', 'true', '1'):
                cl[r['case_class']][0] += 1
    print('\n=== Доля верно выполненных задач по классам ===')
    print(json.dumps({k: {'correct': v[0], 'total': v[1],
                          'pct': round(100.0 * v[0] / v[1], 2)} for k, v in cl.items()},
                     ensure_ascii=False))

if __name__ == '__main__':
    main()
