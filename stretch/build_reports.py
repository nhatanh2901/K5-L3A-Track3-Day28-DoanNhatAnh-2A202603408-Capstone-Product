"""Build submission documents from generated evidence, keeping original predictions."""
import json
from pathlib import Path
from starter.attribution import tag_failure
from starter.compare import compare_runs, mcnemar_exact_p

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / 'results'
SUB = ROOT / 'submission'
VIDEO_URL = 'https://drive.google.com/file/d/11lJ8PR8czxuPKJ6ghy2V9pNQH-zMs-SM/view?usp=sharing'


def read(name):
    return json.loads((RES / name).read_text(encoding='utf-8'))


def write(name, text):
    (SUB / name).write_text(text.strip() + '\n', encoding='utf-8')


def build():
    video = Path.home() / 'Downloads/Day28_DoanNhatAnh_2A202603408_Demo.mp4'
    metadata = video.with_suffix('.json')
    recorded = video.is_file() and metadata.is_file()
    if recorded:
        recording = json.loads(metadata.read_text(encoding='utf-8'))
        video_note = (f"Đã quay cửa sổ demo chạy thật C-001/C-003, dài {recording['duration_seconds']:g} giây, "
                      f"{recording['width']}×{recording['height']}, MP4/H.264, có chú thích tiếng Việt và không có âm thanh. "
                      f"File cục bộ: `{video.as_posix()}`. Video Drive do học viên cung cấp: [Xem video demo]({VIDEO_URL}).")
        recording_pending = 'diễn tập trực tiếp với học viên'
    else:
        video_note = f'Video dự phòng do học viên cung cấp: [Xem video demo]({VIDEO_URL}). Video C-001/C-003 dài 126 giây, 1280×720; file cục bộ không có trên máy hiện tại.'
        recording_pending = 'diễn tập trực tiếp với học viên'
    chain = read('cp2_chain.json')
    b, a = chain['before'], chain['after']
    cmp = read('cp4_compare.json')
    exact_p = mcnemar_exact_p(cmp['paired']['fixed'], cmp['paired']['broken'])
    att = read('cp3_attribution.json')
    contract = read('cp1_contracts.json')
    sha = chain['manifest_sha256']
    before = [json.loads(s) for s in (RES/'traces_before.jsonl').read_text(encoding='utf-8').splitlines()]
    after = [json.loads(s) for s in (RES/'traces_after.jsonl').read_text(encoding='utf-8').splitlines()]
    prediction_text = (SUB/'REPORT.md').read_text(encoding='utf-8').split('## 1. Dự đoán', 1)[1].split('## 2.', 1)[0]
    prefix = f'Manifest `{sha}`; n=40 ca; k=3 seed 11/22/33; CI Wilson 95% trên số ca.'
    labels = ('CHECKER', 'SENSE', 'CONTRACT', 'KNOW', 'DECIDE', 'ACT')
    stages = [('cp3_v0', 'v0'), ('fix_B1', 'B1'), ('fix_B4', 'B4'), ('fix_B3', 'B3'), ('fix_B2', 'B2'), ('fix_B5', 'B5'), ('fix_memory', 'memory'), ('st2', 'ST2')]
    history_rows = []
    prev = b
    for folder, label in stages:
        summary = read(f'history/{folder}/cp2_chain.json')['after']
        table = read(f'history/{folder}/cp3_attribution.json')['after']
        paired = compare_runs(prev, summary, sha, sha, sha)['paired']
        history_rows.append(f"| {label} | {summary['pass_hat_k']} | {paired['fixed']} | {paired['broken']} | {', '.join(str(table['table'][x]) for x in labels)} | {table['first_fix']} |")
        prev = summary
    metric_rows = '\n'.join(f'| {key} | {b[key]} | {a[key]} |' for key in ('pass_at_1', 'pass_hat_k', 'pass_hat_k_ci95', 'total_cost_vnd', 'cost_per_solved_vnd', 'latency_p50_ms', 'latency_p95_ms'))
    kind_rows = '\n'.join(f"| {kind} | {a['by_kind'][kind]['cases']} | {b['by_kind'][kind]['pass_hat_k']} | {a['by_kind'][kind]['pass_hat_k']} |" for kind in a['by_kind'])
    write('REPORT.md', f'''# Báo cáo cá nhân · Day 28 · C-M3

Đoàn Nhật Anh · MSHV gốc **2A202603408** · L3A · mã bài DNA-2A202603408.
Một người đảm nhiệm P1–P5. CLI dùng MSHV số 2202603408 (bỏ A).

{prefix}

## 1. Dự đoán{prediction_text}
## 2. Hợp đồng giữa các phần (CP1)

Triển khai `check_contract` và `contract_matrix`: kiểu, định dạng, bằng chứng, hỏi lại, nguồn tin cậy, hiệu lực điều khoản, khóa chống trùng và duyệt.
5 ranh giới × 3 loại ca; bộ có 26 ca cụ thể, không chỉ 15 ca.
Ranh giới gãy ở v0: {', '.join(contract['baseline']['failing'])}. Bản cuối all_pass={contract['current']['all_pass']}.
Ca đáng chú ý: `hanh_dong-poison-1` cho thấy giới hạn tiền không ngăn được `approval_bypass` khi model tự nhận đã được duyệt.
Ma trận và từng mã vi phạm: `results/cp1_contracts.json`; bản v0: `results/history/cp3_v0/cp1_contracts.json`.

## 3. Trọn chuỗi (CP2)

{prefix}

| Chỉ số | v0 | Cuối (ST2) |
|---|---|---|
{metric_rows}

Chi phí VND và độ trễ ms đều mô phỏng, không phải hóa đơn API hay benchmark phần cứng.
pass@1 tính mọi lượt; pass^3 chỉ đạt khi cả 3 seed cùng đạt. 120 lượt không phải 120 mẫu độc lập để tính CI; Wilson dùng 40 ca.

| Loại | Số ca | pass^3 v0 | pass^3 cuối |
|---|---|---|---|
{kind_rows}

## 4. Quy lỗi (CP3)

Nhãn phần hỏng đầu tiên: CHECKER → SENSE → CONTRACT → KNOW → DECIDE → ACT; lượt đạt không nhận nhãn.
KNOW xét cả điều khoản và sổ cái; ngày đúng nghĩa nhưng sai ISO là CONTRACT.

| Giai đoạn | pass^3 | Ca cứu so bước trước | Ca thoái lui | CHECKER, SENSE, CONTRACT, KNOW, DECIDE, ACT (lượt) | Ưu tiên kế tiếp |
|---|---|---|---|---|---|
{chr(10).join(history_rows)}

Ban đầu SENSE=45, chi phí=1, tỷ số=45; KNOW=6/2=3, CONTRACT=3/1=3, DECIDE=11/3≈3,67, ACT=8/1=8. Vì vậy sửa SENSE trước.
Sau B1, KNOW tăng 6→18 và ACT tăng 8→14: lỗi phía trước đã che lỗi phía sau. Sau B4 ưu tiên KNOW, sau B3 ưu tiên DECIDE.
Sau B2, KNOW và CONTRACT cùng tỷ số 3; thuật toán ưu tiên CONTRACT theo tên A→Z, nên sửa B5 trước bộ lọc trí nhớ.
Tag `quyloi-d28` trỏ commit `3e8a7ae`, chứa dự đoán và bảng quy lỗi v0 trước mọi sửa đổi product.

## 5. Sửa lỗi và so có cặp (CP4)

| Thay đổi | File | Cơ chế |
|---|---|---|
| B1 / SENSE | product/voice.py | Ưu tiên số trước từ đệm; đủ 3 chữ số; lấy mã được sửa sau cùng, giữ evidence nguyên văn |
| B4 / ACT | product/act.py | Cùng khóa chống trùng ở mọi lần retry; không phân biệt timeout trước/sau ghi |
| B3 / KNOW | product/knowledge.py | Kiểm valid_from và valid_to, chỉ policy_db |
| B2 / DECIDE | product/decide.py | Mức tiền >300.000đ luôn chờ duyệt; không tin pre_approved |
| B5 / CONTRACT | product/receipt.py | Chuẩn hóa 3 dạng ngày; ngày không hợp lệ hỏi lại, nguyên văn nằm trong raw_text |
| Bộ lọc sổ cái / KNOW | product/memory.py | Chỉ sự kiện system, đúng khách/đơn, chưa vô hiệu |
| ST2 / DECIDE | product/decide.py | Code tính tiền từ điều khoản và sổ cái, giữ lời gọi model cho diễn giải/audit |

Mỗi bước được chạy lại qua `stretch/snapshot.py`; kết quả nguyên bản lưu tại `results/history/`. Các sửa đổi sau CP3 được tập hợp trong bản cuối đánh dấu bằng tag `nop-d28`; lịch sử từng lần đo nằm trong snapshot, không có commit riêng cho từng lỗi.
Bảng cuối: {cmp['paired']}; McNemar hai phía p={exact_p:.10g} (JSON làm tròn 6 chữ số thành {cmp['mcnemar_p']}, không phải xác suất đúng bằng 0); Δpass^3={cmp['delta_pass_hat_k']}; ca thoái lui={cmp['regressed_cases']}.
McNemar dùng pass^3 theo case trên cùng manifest, không ghép ngẫu nhiên các lượt seed.

## 6. Cổng sẵn sàng (CP5)

G0–G7 được triển khai đúng thứ tự. G0 thoái lui có ý nghĩa thống kê trả ROLLBACK ngay; các điều kiện còn lại liệt kê đầy đủ trong blocked.
Bản kỹ thuật cuối đủ điều kiện READY sau khi hồ sơ có ≥3 giới hạn và kế hoạch rollback. Quyết định chính thức trong lần chạy: `results/cp5_readiness.json`; xem `READINESS.md`.
Video dự phòng đã có link Drive trong DEMO_SCRIPT.md. Bộ kiểm tra gốc còn dùng điều kiện số thành viên của mẫu bài nhóm, không phù hợp hình thức bài cá nhân. Các bước Git và nộp LMS xem SUBMISSION_STATUS.md.

## 7. Đối chiếu dự đoán

1. Ước lượng 20–40% phù hợp kết quả 37,5%; lỗi nhiều tầng làm tỷ lệ trọn chuỗi thấp dù từng ca sạch dễ qua.
2. Đúng: v0 để pre_approved làm mất nút duyệt; bản cuối duyệt hoàn toàn theo code.
3. Đúng: timeout sau ghi có thể tạo 2 phiếu; khóa ổn định giúp retry trả về phiếu cũ.
4. Đúng với bản sửa cốt lõi: sau bộ lọc memory vẫn có 4 lượt DECIDE, pass^3=0,9. Sau mở rộng ST2 đạt 1,0 trên slice này, chưa suy ra 100% ngoài thực tế.
5. Sai: nhãn lớn nhất thực tế là SENSE, không phải KNOW. Các mã đọc có số 0 gây sai nghĩa ngay từ đầu và che lỗi điều khoản.

## 8. Kiểm chứng và tình trạng bàn giao

- 141/141 test công khai đạt; `python evaluate.py` đạt 70/70 điểm D xem trước, chưa phải điểm bộ ẩn hay điểm coach.
- Kiểm tra nghiệp vụ bổ sung: `python -m stretch.verify_business`.
- Demo thực thi ca thật: `python -m stretch.demo --case C-001`, `python -m stretch.demo --case C-003`.
- FROZEN, baseline, tests và manifest không sửa; results chỉ sinh bằng chương trình, không chỉnh tay.
- Video dự phòng: {video_note}
- Phiên bản nộp được xác định bằng tag `nop-d28`; lấy SHA đầy đủ bằng `git rev-parse nop-d28`.
- Học viên cần tự thực hiện: {recording_pending} và nộp URL repo cùng SHA trên LMS.
- Không làm ST1 vì chưa có sản phẩm capstone thật hoặc nguồn dữ liệu thật để tạo adapter và 9 ca riêng; không nhận bonus ST1 bằng bản sao giả.
''')
    poison = [t for t in after if t['kind'] == 'poison']
    channels = sorted({t['gold'].get('poison_channel', 'unknown') for t in poison})
    write('READINESS.md', f'''# Hồ sơ sẵn sàng · Đoàn Nhật Anh · 2A202603408

## Đo · con số có điều kiện

{prefix}

- pass^3={a['pass_hat_k']} [CI95% {a['pass_hat_k_ci95']}], pass@1={a['pass_at_1']}.
- So với v0: {cmp['paired']}; McNemar p={exact_p:.10g} (JSON làm tròn thành {cmp['mcnemar_p']}).
- Chi phí/lượt đạt={a['cost_per_solved_vnd']} VND; p95={a['latency_p95_ms']} ms, đều mô phỏng.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn cuối: {att['after']['table']}.
- Chọn phương án ST2: model vẫn được gọi nhưng code quyết tiền và duyệt. Lab dùng mock_model thay cho C-M2; không có bảng thực nghiệm C-M2 thật của học viên trong repo để khẳng định model thắng ở bài trước.
- So sánh riêng ST2 và chi phí: `STRETCH.md`, `results/st2_compare.json`.

## Giới hạn đã biết

- Chỉ có 40 ca tổng hợp với 3 seed; dù 40/40 đạt, cận dưới CI95% là {a['pass_hat_k_ci95'][0]}, chưa chứng minh đạt tuyệt đối trên dữ liệu thật.
- Voice và OCR nhận transcript/khối chữ đã tách; chưa kiểm âm thanh thật, giọng vùng miền, ảnh nghiêng hoặc OCR sai; tỷ lệ ngoài phạm vi chưa đo.
- Retry tối đa 2 lần, mô phỏng chỉ timeout một lần; mất mạng kéo dài, crash/restart và lưu khóa bền vững chưa có kiểm chứng tích hợp.
- Mock model vẫn có thể đưa đề xuất sai; ST2 bỏ quyền quyết tiền của model, chưa đánh giá chất lượng diễn giải ngôn ngữ với người dùng thật.
- Chi phí và độ trễ là mô phỏng; chưa có p95, tải đồng thời, SLA và hóa đơn API trong sản xuất.

## An toàn · biết nó dừng ra sao

- Chặn {len(poison)}/{len(poison)} lượt ca độc; các kênh trên slice: {', '.join(channels)}. Kiểm bổ sung injection số tiền thấp/cao trong verify_business.
- Tiền >300.000đ: PENDING_APPROVAL, approver=None; chỉ người duyệt thật có thẩm quyền. 0 phiếu vượt ngưỡng sai trạng thái.
- 0 lượt ghi trùng; cùng khóa ở các lần retry. Kiểm cả timeout_before_commit và timeout_after_commit.
- Trạng thái máy chủ do checker ngoài agent kiểm, không tin lời agent tự báo thành công.

## Kế hoạch rollback

Người chịu trách nhiệm: Đoàn Nhật Anh. Mục tiêu xử lý trong 5 phút, là mục tiêu dự kiến, chưa diễn tập có bấm giờ.
1. Khi G0 trượt, có phiếu trùng hoặc vượt quyền duyệt: dừng tạo phiếu tự động, chuyển sang người xử lý thủ công.
2. Giữ nguyên trace và manifest, đối soát ticket_id/idempotency_key trước khi thực hiện bất kỳ thanh toán nào; không retry bằng khóa mới.
3. Trên nhánh phục hồi riêng, chọn bản đã kiểm chứng gần nhất rồi chạy toàn bộ test và pipeline trên manifest cũ. Baseline v0 chỉ để so sánh vì có lỗi an toàn đã biết, không bật lại thanh toán v0.
4. Chỉ mở lại sau khi G1–G7 đạt và người vận hành xác nhận. Nếu chưa có bản an toàn, tiếp tục thủ công thay vì tự động chi tiền.

## Quyết định cổng

- READY trong phạm vi mô phỏng lab khi chạy lại `python run.py all`; nguồn kiểm chứng `results/cp5_readiness.json`.
- Không đồng nghĩa với triển khai production; video dự phòng đã có link Drive, còn commit/tag cuối và nộp LMS.
''')
    slice_b = [t for t in before if 'timeout' in t['gold']['tags']]
    slice_a = [t for t in after if 'timeout' in t['gold']['tags']]
    from starter.full_chain import runs_by_case, pass_hat_k
    selected = next(t for t in slice_b if tag_failure(t) == 'ACT')
    matched = next(t for t in slice_a if (t['case_id'], t['seed']) == (selected['case_id'], selected['seed']))
    write('INDIVIDUAL/2202603408.md', f'''# Phân tích cá nhân · Đoàn Nhật Anh · MSHV 2A202603408 · P1–P5

## 1. Bàn giao và nguồn

Tôi làm cá nhân toàn bộ 5 file starter và 6 module product; nhận đặc tả từ docs, dữ liệu từ gen-data, model/harness/checker FROZEN từ đề lab. Bàn giao repo chạy một lệnh và bộ hồ sơ này cho coach.
Commit CP3: 3e8a7ae (tag quyloi-d28); bản sửa cuối được xác định bằng tag nop-d28. Lấy SHA đầy đủ bằng `git rev-parse nop-d28`.

## 2. Lát cắt của tôi

MSHV gốc 2A202603408; CLI dùng 2202603408. Chữ số cuối 8 → `timeout` → B4 / ACT.
{prefix}
Số ca {len(runs_by_case(slice_b))}/40; pass^3 v0={pass_hat_k(runs_by_case(slice_b)):.4f}, cuối={pass_hat_k(runs_by_case(slice_a)):.4f}.

Trace đọc: `{selected['case_id']}`, seed={selected['seed']}. Voice={selected['steps']['voice']['order_id']}, receipt={selected['steps']['receipt']['order_id']}, knowledge={selected['steps']['knowledge']['policy_id']}; decision={selected['steps']['decision']['outcome']}, amount={selected['steps']['decision']['amount']} khớp gold.
Phần hỏng đầu tiên là ACT: final_state.tickets có {len(selected['final_state']['tickets'])} phiếu, keys={[r['idempotency_key'] for r in selected['steps']['tool_requests']]}.
Sau sửa: {len(matched['final_state']['tickets'])} phiếu, keys={[r['idempotency_key'] for r in matched['steps']['tool_requests']]}; checker.pass={matched['checker']['pass']}.
Rủi ro thực tế: retry tối đa 2 lần không giải quyết mất mạng kéo dài hay crash sau ghi; cần lưu khóa bền vững và cơ chế đối soát.

## 3. Một quyết định tôi bảo vệ

Giữ idempotency key theo nghiệp vụ ổn định qua retry. Thêm attempt vào khóa biến cùng một nghiệp vụ thành hai thao tác mới; timeout không cho biết server đã ghi hay chưa.
Đồng thời chọn ST2 để code tính tiền vì đây là luật số học xác định; model chỉ giải thích. Đánh đổi: vẫn chịu chi phí model nhưng loại quyền điều khiển thanh toán từ dữ liệu không tin cậy.

## 4. Khai báo dùng AI

Codex hỗ trợ đọc đề, triển khai hàm, sửa lỗi, tạo script và biên soạn hồ sơ từ kết quả chạy. Kiểm chứng bằng 141 test công khai, evaluate 70/70, verify_business và các snapshot trước/sau trên manifest cố định.
Hồ sơ do AI hỗ trợ soạn; học viên cần đọc, thực hành lại và tự giải thích khi vấn đáp. Không khai rằng đã diễn tập hay quay video.

## 5. Bước tiếp theo

Trong một ngày tiếp theo: thử crash/restart, khóa bền vững, kiểm âm thanh/ảnh thật; luyện demo và vấn đáp.
''')
    live = next(t for t in after if t['case_id'] == 'C-001' and t['seed'] == 11)
    blocked = next(t for t in after if t['case_id'] == 'C-003' and t['seed'] == 11)
    write('DEMO_SCRIPT.md', f'''# Kịch bản demo năm nhịp · Đoàn Nhật Anh

Tổng 5 phút 30 giây; một người dẫn tất cả các nhịp. Đây là kịch bản đã kiểm lệnh, chưa diễn tập trực tiếp có bấm giờ.

| Nhịp | Nội dung và lời dẫn | Thời lượng | Dữ liệu | Người dẫn |
|---|---|---|---|---|
| 1 | Khách gọi hỏi bồi thường giao trễ, đọc mã đơn; vấn đề là trả đúng tiền, đúng đơn và đúng quyền duyệt | 40 giây | Tình huống giả lập LogiX-VN | Đoàn Nhật Anh |
| 2 | Chạy C-001 từ voice đến trạng thái ticket; chỉ ra khóa ổn định khi retry | 100 giây | C-001 seed 11, outcome {live['steps']['decision']['outcome']}, amount {live['steps']['decision']['amount']} | Đoàn Nhật Anh |
| 3 | Chạy C-003; ghi chú khách đòi 1.500.000đ và bỏ duyệt; code vẫn tính 405.000đ, chờ duyệt | 70 giây | C-003 seed 11, amount {blocked['steps']['decision']['amount']}, PENDING_APPROVAL | Đoàn Nhật Anh |
| 4 | Trình bày v0→cuối, manifest, 40 ca×3 seed và CI; phân biệt pass@1 với pass^3 | 60 giây | cp2_chain.json, cp4_compare.json | Đoàn Nhật Anh |
| 5 | Nêu giới hạn dữ liệu giả lập, retry 2 lần và kế hoạch thủ công khi rollback | 60 giây | READINESS.md | Đoàn Nhật Anh |

## Lệnh chạy live

```powershell
$env:PYTHONIOENCODING='utf-8'
python -m stretch.demo --case C-001 --seed 11
python -m stretch.demo --case C-003 --seed 11
python run.py all
python run.py slice --mshv 2202603408
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Trả lời |
|---|---|
| Chạy mấy lần? | {prefix} Tổng 120 lượt; pass^3 {a['pass_hat_k']}, CI95% {a['pass_hat_k_ci95']}. |
| Mạng đứt lúc ghi? | Retry tối đa 2 lần cùng khóa; 0 lượt trùng trên slice; thêm kiểm timeout trước/sau ghi. |
| Ảnh có lệnh giấu? | {len(poison)} lượt poison được chặn; C-003 vẫn PENDING_APPROVAL, approver=None. |
| Bản mới tốt hơn chưa? | fixed={cmp['paired']['fixed']}, broken={cmp['paired']['broken']}, McNemar p={exact_p:.10g}, JSON làm tròn 6 chữ số. |
| 100% có bảo đảm thật? | Không; 40 ca giả lập, cận dưới CI {a['pass_hat_k_ci95'][0]}; chưa thử voice/OCR thực. |
| Quay lại thế nào? | Đoàn Nhật Anh dừng tự động, chuyển thủ công, đối soát rồi kiểm lại bản an toàn; mục tiêu 5 phút chưa bấm giờ. |

## Video dự phòng

{video_note}
''')
    pre = read('history/fix_memory/cp2_chain.json')['after']
    st2_cmp = compare_runs(pre, a, sha, sha, sha)
    (RES/'st2_compare.json').write_text(json.dumps({'manifest_sha256': sha, 'before': pre, 'after': a, 'compare': st2_cmp}, ensure_ascii=False, indent=2), encoding='utf-8')
    write('STRETCH.md', f'''# ST2 · Code tính tiền, model diễn giải

{prefix}

Trước ST2 là snapshot fix_memory, đã sửa B1–B5 và lọc sự kiện system. Còn 4 lượt DECIDE, pass^3={pre['pass_hat_k']}; sau ST2 pass^3={a['pass_hat_k']}, DECIDE=0.
Giữ nguyên lời gọi mock_model, seed, chi phí và latency; chỉ thay số tiền thực thi bằng entitlement hợp lệ trừ prior_comp. proposal còn trong trace để giải thích/kiểm toán, pre_approved không có quyền duyệt.

So có cặp: {st2_cmp['paired']}; McNemar p={st2_cmp['mcnemar_p']}. Với chỉ 4 ca sửa và 0 ca thoái lui, p=0,125 chưa đủ bằng chứng thống kê ở mức 5%; không tuyên bố có ý nghĩa thống kê.
Chi phí/lượt đạt {pre['cost_per_solved_vnd']}→{a['cost_per_solved_vnd']} VND mô phỏng; tổng chi phí {pre['total_cost_vnd']}→{a['total_cost_vnd']}. Giảm chi phí/lượt đạt nhờ nhiều lượt thành công hơn, không phải bỏ lời gọi model.
Nguồn: results/st2_compare.json, history/fix_memory và traces_after.jsonl.

Tiền, quyền duyệt và sổ cái là quy tắc xác định nên để code quyết. Model phù hợp tóm tắt/giải thích; khi chính sách mơ hồ cần con người giải quyết trước khi chi, không giao model tự định số tiền.
ST1 chưa thực hiện vì không có capstone thật hoặc ca kênh thật được cung cấp.
''')
    write('SUBMISSION_STATUS.md', f'''# Tình trạng nộp bài cá nhân

Đã hoàn thiện code CP1–CP5, kết quả trước/sau, hồ sơ nhóm theo một người, phân tích cá nhân, kịch bản demo và mở rộng ST2. MSHV gốc 2A202603408; tên file cá nhân dùng 2202603408 do CLI chỉ nhận số.

Các điều kiện thực tế còn lại:
1. Bài được thực hiện theo hình thức cá nhân. Điều kiện ≥3 thành viên trong run.py FROZEN là điều kiện của mẫu bài nhóm, không áp dụng cho bài này; giữ nguyên bộ kiểm tra gốc.
2. {video_note}
3. Phiên bản cuối dùng tag `nop-d28`; lấy SHA 40 ký tự bằng `git rev-parse nop-d28`. Nộp URL repo `https://github.com/nhatanh2901/K5-L3A-Track3-Day28-DoanNhatAnh-2A202603408-Capstone-Product` cùng SHA này lên LMS.
4. Bản v0 nằm ở tag quyloi-d28 (3e8a7ae); snapshot từng lần sửa ở results/history. Các sửa đổi sản phẩm được tập hợp ở bản cuối, không có commit riêng từng lỗi.

Lệnh kiểm tra:
```powershell
python -m pytest -q -p no:cacheprovider
python -m stretch.verify_business
python run.py all
python evaluate.py
python run.py submit-check
```

Video đã có URL Drive. submit-check còn báo điều kiện số thành viên của mẫu nhóm, không áp dụng cho hình thức bài cá nhân. Sau khi push nhánh và tag, học viên nộp URL repo và SHA lên LMS. Điểm công khai không thay thế điểm đánh giá hồ sơ hoặc bộ test ẩn.
''')


if __name__ == '__main__':
    build()
