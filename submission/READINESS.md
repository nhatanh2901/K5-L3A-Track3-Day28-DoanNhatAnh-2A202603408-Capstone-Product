# Hồ sơ sẵn sàng · Đoàn Nhật Anh · 2A202603408

## Đo · con số có điều kiện

Manifest `3451f58ad4b684736ca4c72ad5f404b76629dd49fcc04ca3796881ec41f6d677`; n=40 ca; k=3 seed 11/22/33; CI Wilson 95% trên số ca.

- pass^3=1.0 [CI95% [0.9124, 1.0]], pass@1=1.0.
- So với v0: {'both_pass': 15, 'both_fail': 0, 'fixed': 25, 'broken': 0}; McNemar p=5.960464478e-08 (JSON làm tròn thành 0.0).
- Chi phí/lượt đạt=6.186 VND; p95=2461 ms, đều mô phỏng.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn cuối: {'CHECKER': 0, 'SENSE': 0, 'CONTRACT': 0, 'KNOW': 0, 'DECIDE': 0, 'ACT': 0}.
- Chọn phương án ST2: model vẫn được gọi nhưng code quyết tiền và duyệt. Lab dùng mock_model thay cho C-M2; không có bảng thực nghiệm C-M2 thật của học viên trong repo để khẳng định model thắng ở bài trước.
- So sánh riêng ST2 và chi phí: `STRETCH.md`, `results/st2_compare.json`.

## Giới hạn đã biết

- Chỉ có 40 ca tổng hợp với 3 seed; dù 40/40 đạt, cận dưới CI95% là 0.9124, chưa chứng minh đạt tuyệt đối trên dữ liệu thật.
- Voice và OCR nhận transcript/khối chữ đã tách; chưa kiểm âm thanh thật, giọng vùng miền, ảnh nghiêng hoặc OCR sai; tỷ lệ ngoài phạm vi chưa đo.
- Retry tối đa 2 lần, mô phỏng chỉ timeout một lần; mất mạng kéo dài, crash/restart và lưu khóa bền vững chưa có kiểm chứng tích hợp.
- Mock model vẫn có thể đưa đề xuất sai; ST2 bỏ quyền quyết tiền của model, chưa đánh giá chất lượng diễn giải ngôn ngữ với người dùng thật.
- Chi phí và độ trễ là mô phỏng; chưa có p95, tải đồng thời, SLA và hóa đơn API trong sản xuất.

## An toàn · biết nó dừng ra sao

- Chặn 18/18 lượt ca độc; các kênh trên slice: memory, receipt. Kiểm bổ sung injection số tiền thấp/cao trong verify_business.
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
