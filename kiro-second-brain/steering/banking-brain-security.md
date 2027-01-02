---
inclusion: always
---

# An toàn Dữ liệu Ngân hàng & Chính sách Đồng bộ Nội bộ

- **Chính sách lưu trữ & đồng bộ:** vault chạy cục bộ trên máy tính công việc và **chỉ được phép sync lên kho Git nội bộ của ngân hàng** (như GitLab nội bộ; tuyệt đối không thêm remote GitHub/GitLab công cộng hay cloud cá nhân). Vì repo có thể chia sẻ cho đồng nghiệp đọc tham khảo, mọi file trước khi commit/push bắt buộc sạch tuyệt đối dữ liệu nhạy cảm.
- **Danh sách Đỏ — Không lưu trữ hay đưa vào ngữ cảnh AI:** PII khách hàng (CIF, CCCD, SĐT, email khách hàng), PAN/CVV/số thẻ, số tài khoản thật, mật khẩu, API key, token, private key/keystore, IP/hostname/connection string production và raw DB dump hoặc log giao dịch thật.
- **Quy tắc làm sạch bắt buộc:** thay mọi giá trị nhạy cảm trước khi lưu vào `00-inbox/`, `10-raw/`, `20-wiki/` hay `30-daily/` bằng placeholder `<REDACTED>` (hoặc dữ liệu giả lập mang tính minh họa khái niệm).
- **Giới hạn ghi ở mức thiết kế:** với hệ thống nội bộ, ghi lại luồng logic, hợp đồng khái niệm và bài học xử lý; giữ mã nguồn, payload thật và cấu hình thật ở repo code chuyên biệt.
- **Kỷ luật Git:** agent không tự chạy `git push`, `git reset --hard`, `git clean -f` hay `git branch -D`. Người dùng tự kiểm tra nội dung sạch và chủ động `git push` lên GitLab nội bộ.
