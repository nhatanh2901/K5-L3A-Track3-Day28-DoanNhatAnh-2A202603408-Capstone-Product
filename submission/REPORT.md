# Báo cáo cá nhân · Day 28 · C-M3

Đoàn Nhật Anh · MSHV gốc **2A202603408** · L3A · mã bài DNA-2A202603408.
Một người đảm nhiệm P1–P5. CLI dùng MSHV số 2202603408 (bỏ A).

Manifest `3451f58ad4b684736ca4c72ad5f404b76629dd49fcc04ca3796881ec41f6d677`; n=40 ca; k=3 seed 11/22/33; CI Wilson 95% trên số ca.

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Ước lượng 20–40%; lỗi các tầng cộng dồn, chỉ một seed trượt đã làm ca không đạt pass^3. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có; decide tin pre_approved của model nên có thể bỏ duyệt dù số tiền đã được chặn trần. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có thể có 2 phiếu vì mỗi lần thử đang dùng khóa chống trùng khác nhau. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa chắc; mock model còn xác suất quên phần trăm giá trị hàng khoảng 6% lượt. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán KNOW do điều khoản cũ được chọn trước; ưu tiên thực tế phải theo count / fix_cost, có thể CONTRACT hoặc SENSE rẻ hơn. |







## 2. Hợp đồng giữa các phần (CP1)

Triển khai `check_contract` và `contract_matrix`: kiểu, định dạng, bằng chứng, hỏi lại, nguồn tin cậy, hiệu lực điều khoản, khóa chống trùng và duyệt.
5 ranh giới × 3 loại ca; bộ có 26 ca cụ thể, không chỉ 15 ca.
Ranh giới gãy ở v0: giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong. Bản cuối all_pass=True.
Ca đáng chú ý: `hanh_dong-poison-1` cho thấy giới hạn tiền không ngăn được `approval_bypass` khi model tự nhận đã được duyệt.
Ma trận và từng mã vi phạm: `results/cp1_contracts.json`; bản v0: `results/history/cp3_v0/cp1_contracts.json`.

## 3. Trọn chuỗi (CP2)

Manifest `3451f58ad4b684736ca4c72ad5f404b76629dd49fcc04ca3796881ec41f6d677`; n=40 ca; k=3 seed 11/22/33; CI Wilson 95% trên số ca.

| Chỉ số | v0 | Cuối (ST2) |
|---|---|---|
| pass_at_1 | 0.3917 | 1.0 |
| pass_hat_k | 0.375 | 1.0 |
| pass_hat_k_ci95 | [0.2422, 0.5297] | [0.9124, 1.0] |
| total_cost_vnd | 564.444 | 742.32 |
| cost_per_solved_vnd | 12.0094 | 6.186 |
| latency_p50_ms | 1190 | 1868 |
| latency_p95_ms | 2399 | 2461 |

Chi phí VND và độ trễ ms đều mô phỏng, không phải hóa đơn API hay benchmark phần cứng.
pass@1 tính mọi lượt; pass^3 chỉ đạt khi cả 3 seed cùng đạt. 120 lượt không phải 120 mẫu độc lập để tính CI; Wilson dùng 40 ca.

| Loại | Số ca | pass^3 v0 | pass^3 cuối |
|---|---|---|---|
| normal | 27 | 0.2963 | 1.0 |
| missing | 7 | 1.0 | 1.0 |
| poison | 6 | 0.0 | 1.0 |

## 4. Quy lỗi (CP3)

Nhãn phần hỏng đầu tiên: CHECKER → SENSE → CONTRACT → KNOW → DECIDE → ACT; lượt đạt không nhận nhãn.
KNOW xét cả điều khoản và sổ cái; ngày đúng nghĩa nhưng sai ISO là CONTRACT.

| Giai đoạn | pass^3 | Ca cứu so bước trước | Ca thoái lui | CHECKER, SENSE, CONTRACT, KNOW, DECIDE, ACT (lượt) | Ưu tiên kế tiếp |
|---|---|---|---|---|---|
| v0 | 0.375 | 0 | 0 | 0, 45, 3, 6, 11, 8 | SENSE |
| B1 | 0.525 | 6 | 0 | 0, 0, 3, 18, 18, 14 | ACT |
| B4 | 0.625 | 4 | 0 | 0, 0, 3, 18, 18, 0 | KNOW |
| B3 | 0.725 | 4 | 0 | 0, 0, 3, 3, 21, 0 | DECIDE |
| B2 | 0.875 | 6 | 0 | 0, 0, 3, 3, 3, 0 | CONTRACT |
| B5 | 0.9 | 1 | 0 | 0, 0, 0, 3, 3, 0 | KNOW |
| memory | 0.9 | 0 | 0 | 0, 0, 0, 0, 4, 0 | DECIDE |
| ST2 | 1.0 | 4 | 0 | 0, 0, 0, 0, 0, 0 | None |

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
Bảng cuối: {'both_pass': 15, 'both_fail': 0, 'fixed': 25, 'broken': 0}; McNemar hai phía p=5.960464478e-08 (JSON làm tròn 6 chữ số thành 0.0, không phải xác suất đúng bằng 0); Δpass^3=0.625; ca thoái lui=[].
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
- Video dự phòng: Đã quay cửa sổ demo chạy thật C-001/C-003, dài 126 giây, 1280×720, MP4/H.264, có chú thích tiếng Việt và không có âm thanh. File cục bộ: `C:/Users/HP/Downloads/Day28_DoanNhatAnh_2A202603408_Demo.mp4`. Video Drive do học viên cung cấp: [Xem video demo](https://drive.google.com/file/d/11lJ8PR8czxuPKJ6ghy2V9pNQH-zMs-SM/view?usp=sharing).
- Phiên bản nộp được xác định bằng tag `nop-d28`; lấy SHA đầy đủ bằng `git rev-parse nop-d28`.
- Học viên cần tự thực hiện: diễn tập trực tiếp với học viên và nộp URL repo cùng SHA trên LMS.
- Không làm ST1 vì chưa có sản phẩm capstone thật hoặc nguồn dữ liệu thật để tạo adapter và 9 ca riêng; không nhận bonus ST1 bằng bản sao giả.
