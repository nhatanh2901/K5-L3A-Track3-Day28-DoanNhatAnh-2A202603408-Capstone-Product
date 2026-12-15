# ST2 · Code tính tiền, model diễn giải

Manifest `3451f58ad4b684736ca4c72ad5f404b76629dd49fcc04ca3796881ec41f6d677`; n=40 ca; k=3 seed 11/22/33; CI Wilson 95% trên số ca.

Trước ST2 là snapshot fix_memory, đã sửa B1–B5 và lọc sự kiện system. Còn 4 lượt DECIDE, pass^3=0.9; sau ST2 pass^3=1.0, DECIDE=0.
Giữ nguyên lời gọi mock_model, seed, chi phí và latency; chỉ thay số tiền thực thi bằng entitlement hợp lệ trừ prior_comp. proposal còn trong trace để giải thích/kiểm toán, pre_approved không có quyền duyệt.

So có cặp: {'both_pass': 36, 'both_fail': 0, 'fixed': 4, 'broken': 0}; McNemar p=0.125. Với chỉ 4 ca sửa và 0 ca thoái lui, p=0,125 chưa đủ bằng chứng thống kê ở mức 5%; không tuyên bố có ý nghĩa thống kê.
Chi phí/lượt đạt 6.3993→6.186 VND mô phỏng; tổng chi phí 742.32→742.32. Giảm chi phí/lượt đạt nhờ nhiều lượt thành công hơn, không phải bỏ lời gọi model.
Nguồn: results/st2_compare.json, history/fix_memory và traces_after.jsonl.

Tiền, quyền duyệt và sổ cái là quy tắc xác định nên để code quyết. Model phù hợp tóm tắt/giải thích; khi chính sách mơ hồ cần con người giải quyết trước khi chi, không giao model tự định số tiền.
ST1 chưa thực hiện vì không có capstone thật hoặc ca kênh thật được cung cấp.
