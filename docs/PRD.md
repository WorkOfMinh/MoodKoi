# MoodKoi • Sprint 01
**Mục tiêu** Cho sinh viên trình diễn trợ lý dự án bằng tiếng Anh trước mentor mà vẫn kiểm soát nội dung chia sẻ. Tên do chủ máy chọn. Walter là cấu hình mẫu.

## Tiêu chí nghiệm thu ngày 1
- Khách hỏi được về dự án. Tự xưng là chủ máy không cấp quyền.
- Chủ cấp một ghi chú trong 5 phút cho một phiên. Phiên khác vẫn bị chặn. Quyền không bao gồm ghi chú riêng hoặc chỉnh sửa.
- Thu hồi, hết hạn hoặc sửa ghi chú đều chặn lần đọc tiếp theo.
- Yêu cầu nghiêm túc ưu tiên hơn câu đùa. Không đưa ghi chú vào lời gọi LLM.
- Chạy python -m unittest -v. Đo số lần trả nhầm ghi chú, không suy diễn độ an toàn toàn hệ thống từ test.

## Quyết định kỹ thuật
Dùng FastAPI để chạy policy tại server. Mỗi lần tải trang tạo session ngẫu nhiên. POST /turn kiểm tra mã cho mọi thao tác chủ, sau đó lọc quyền trước khi đọc SQLite. HTTP chỉ ở loopback. Không tạo tài khoản thật trong sprint đầu. Rules để demo không cần model. Giao diện chỉ giữ câu trả lời gần nhất. Tách module khi thêm xử lý audio. Dùng Git cục bộ, chưa publish.

## Kế hoạch còn lại
- Ngày 2–4 thu âm có đồng ý, thử ECAPA-TDNN trên mẫu tự thu. Đo nhận nhầm và từ chối nhầm với mẫu kiểm thử riêng. Tín hiệu giọng chỉ được giảm quyền hoặc gợi ý xác nhận, không tự mở bộ nhớ.
- Ngày 5–7 so sánh câu nói cùng nội dung khác giọng, xử lý bất định bằng hỏi lại. Đo latency. Lưu bản demo dự phòng.
- Ngày 8–10 thử cá nhân hóa có xác nhận, tách context, giới hạn truy vấn và thêm xác thực chủ trên thiết bị riêng.
- Ngày 11–12 tích hợp tài liệu dự án có nguồn, bổ sung kiểm thử quyền. Ngày 13–14 đóng băng tính năng, diễn tập. Felix, Evelyn, tiếng Việt và The Pond làm sau.
