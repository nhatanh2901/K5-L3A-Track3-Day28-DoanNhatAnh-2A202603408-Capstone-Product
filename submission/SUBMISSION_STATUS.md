# Tình trạng nộp bài cá nhân

Đã hoàn thiện code CP1–CP5, kết quả trước/sau, hồ sơ nhóm theo một người, phân tích cá nhân, kịch bản demo và mở rộng ST2. MSHV gốc 2A202603408; tên file cá nhân dùng 2202603408 do CLI chỉ nhận số.

Các điều kiện thực tế còn lại:
1. Bài được thực hiện theo hình thức cá nhân. Điều kiện ≥3 thành viên trong run.py FROZEN là điều kiện của mẫu bài nhóm, không áp dụng cho bài này; giữ nguyên bộ kiểm tra gốc.
2. Đã quay cửa sổ demo chạy thật C-001/C-003, dài 126 giây, 1280×720, MP4/H.264, có chú thích tiếng Việt và không có âm thanh. File cục bộ: `C:/Users/HP/Downloads/Day28_DoanNhatAnh_2A202603408_Demo.mp4`. Video Drive do học viên cung cấp: [Xem video demo](https://drive.google.com/file/d/11lJ8PR8czxuPKJ6ghy2V9pNQH-zMs-SM/view?usp=sharing).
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
