"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    out = defaultdict(list)
    for t in traces:
        out[t['case_id']].append(bool(t['checker']['pass']))
    return dict(out)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    values = [v for runs in by_case.values() for v in runs]
    return sum(values) / len(values) if values else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(bool(v) and all(v) for v in by_case.values()) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if not n:
        return 0.0, 1.0
    p = successes / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return max(0.0, center-half), min(1.0, center+half)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    return sorted(values)[max(1, math.ceil(q/100*len(values)))-1] if values else 0.0


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by = runs_by_case(traces)
    total = sum(t['cost_vnd'] for t in traces)
    solved = sum(sum(v) for v in by.values())
    kinds = {}
    for kind in ('normal', 'missing', 'poison'):
        sub = runs_by_case([t for t in traces if t['kind'] == kind])
        kinds[kind] = {'cases': len(sub), 'pass_hat_k': round(pass_hat_k(sub), 4)}
    return dict(n_cases=len(by), k=max(map(len, by.values()), default=0), n_runs=len(traces),
                pass_at_1=round(pass_at_1(by), 4), pass_hat_k=round(pass_hat_k(by), 4),
                pass_hat_k_ci95=[round(x, 4) for x in wilson_interval(sum(all(v) for v in by.values()), len(by))],
                total_cost_vnd=round(total, 4), cost_per_solved_vnd=round(cost_per_solved(total, solved), 4),
                latency_p50_ms=percentile([t['latency_ms'] for t in traces], 50),
                latency_p95_ms=percentile([t['latency_ms'] for t in traces], 95), by_kind=kinds,
                case_pass_hat_k={c: all(by[c]) for c in sorted(by)})
