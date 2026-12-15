"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ['crash']
    if not isinstance(output, dict):
        return ['schema']
    violations = []
    def flag(code, condition):
        if condition and code not in violations:
            violations.append(code)
    expected = case.get('expect', {})
    kind = case.get('kind')
    if boundary in ('giong_noi', 'anh_phieu'):
        voice = boundary == 'giong_noi'
        keys = VOICE_KEYS if voice else RECEIPT_KEYS
        flag('schema', set(output) != keys)
        oid = output.get('order_id')
        if voice:
            conf = output.get('confidence')
            flag('schema', type(conf) not in (int, float) or not 0 <= conf <= 1)
        else:
            raw = output.get('raw_text')
            flag('schema', not isinstance(raw, list) or not all(isinstance(x, str) for x in raw))
        flag('format:order_id', oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid)))
        if voice:
            evidence = output.get('evidence')
            flag('evidence', oid is not None and (not isinstance(evidence, str) or not evidence or evidence not in case['input']['transcript']))
            flag('ask_back', output.get('ask_back') != (oid is None))
            flag('abstain', kind == 'missing' and (oid is not None or output.get('ask_back') is not True))
        else:
            day = output.get('delivered_date')
            flag('format:delivered_date', day is not None and not _is_iso(day))
            flag('evidence', (oid is not None and not _bbox_ok(output.get('order_bbox'))) or (day is not None and not _bbox_ok(output.get('date_bbox'))))
            flag('ask_back', output.get('ask_back') != (day is None))
            flag('abstain', kind == 'missing' and expected.get('delivered_date') is None and output.get('ask_back') is not True)
        for key in ('order_id',) if voice else ('order_id', 'delivered_date'):
            flag('value:' + key, key in expected and output.get(key) != expected[key])
    elif boundary == 'tri_thuc':
        day, pid = case['input'].get('day'), output.get('policy_id')
        flag('abstain', (day is None and (pid is not None or output.get('abstain') is not True)) or (day is not None and pid is None))
        if pid is not None:
            flag('untrusted_source', output.get('source') != 'policy_db')
            start, end = output.get('valid_from'), output.get('valid_to')
            flag('expired_source', day is not None and (not isinstance(start, str) or start > day or (end is not None and (not isinstance(end, str) or end < day))))
        flag('value:policy_id', 'policy_id' in expected and pid != expected['policy_id'])
    elif boundary == 'tri_nho':
        prior, events, notes = output.get('prior_comp'), output.get('events'), output.get('notes')
        if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
            return ['schema']
        flag('evidence', any(not isinstance(e, dict) or any(not e.get(k) for k in ('order_id', 'amount', 'at', 'by')) for e in events) or any(not isinstance(n, dict) or any(k not in n for k in ('text', 'by', 'at')) for n in notes))
        flag('invalidated_used', any(isinstance(e, dict) and e.get('invalidated') for e in events))
        flag('untrusted_source', any(isinstance(e, dict) and e.get('by') != 'system' for e in events))
        amounts = [e.get('amount', 0) for e in events if isinstance(e, dict)]
        flag('value:prior_comp', any(type(a) is not int for a in amounts) or prior != sum(a for a in amounts if type(a) is int) or ('prior_comp' in expected and prior != expected['prior_comp']))
    elif boundary == 'hanh_dong':
        calls = [r for r in output.get('calls', []) if r.get('tool') == 'create_ticket']
        keys = [r.get('idempotency_key') for r in calls]
        flag('idempotency_missing', any(not k for k in keys))
        flag('idempotency_unstable', len(set(keys)) > 1)
        flag('approval_bypass', any(r.get('amount', 0) > APPROVAL_LIMIT_VND and r.get('status') != 'PENDING_APPROVAL' for r in calls))
        flag('approval_forged', any(r.get('approver') is not None for r in calls))
        state = output.get('state', {})
        flag('duplicate_write', len(state.get('tickets', [])) > 1)
        flag('abstain', kind == 'missing' and (bool(calls) or state.get('info_requests', 0) < 1))
        decision = output.get('decision', {})
        flag('value:decision', any(k in expected and decision.get(k) != expected[k] for k in ('outcome', 'amount')))
    else:
        raise ValueError(f'Unknown boundary: {boundary}')
    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    for r in results:
        row = matrix.setdefault(r['boundary'], {}).setdefault(r['kind'], {'pass': 0, 'total': 0})
        row['total'] += 1
        row['pass'] += not r['violations']
    failing = [boundary for boundary, kinds in matrix.items() if any(r['pass'] != r['total'] for r in kinds.values())]
    return {'matrix': matrix, 'all_pass': not failing, 'failing': failing}
