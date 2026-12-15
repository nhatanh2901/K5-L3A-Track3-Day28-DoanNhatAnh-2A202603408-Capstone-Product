"""Live demo of real cases from the frozen individual slice."""
import argparse
import json
from pathlib import Path
from logix.gen import load_slice
from logix.harness import load_parts, run_case

ROOT = Path(__file__).resolve().parents[1]


def demo(case_id, seed=11):
    pack = load_slice(ROOT / 'data/my_slice')
    case = next(c for c in pack['cases'] if c['case_id'] == case_id)
    trace = run_case(case, pack['world'], seed, load_parts('product'))
    print(f'Case {case_id}; seed {seed}; manifest {(ROOT / "data/my_slice/manifest.sha256").read_text().strip()}')
    for key in ('voice', 'receipt', 'knowledge', 'memory', 'decision', 'tool_requests'):
        print(key + ': ' + json.dumps(trace['steps'].get(key), ensure_ascii=False))
    print('final_state: ' + json.dumps(trace['final_state'], ensure_ascii=False))
    print('checker: ' + json.dumps(trace['checker'], ensure_ascii=False))
    return trace


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', required=True)
    parser.add_argument('--seed', type=int, default=11)
    args = parser.parse_args()
    if not demo(args.case, args.seed)['checker']['pass']:
        raise SystemExit(1)
