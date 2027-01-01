---
inclusion: always
---

# An toàn Dữ liệu & Bất biến Nghiệp vụ Ngân hàng

- **Không đưa dữ liệu thật vào ngữ cảnh AI, spec, test hay tài liệu:** luôn ẩn/thay bằng dữ liệu giả lập cho PII, CIF, PAN/số thẻ, số tài khoản thật, secret, token, khoá ký và hostname production (ghi `<REDACTED>` khi trích dẫn log).
- **Bất biến giao dịch tài chính:** khi thiết kế hoặc sửa luồng thanh toán, hạch toán, đối soát hay tính phí, luôn kiểm tra rõ:
  - **Idempotency** (gọi lại/retry không sinh giao dịch trùng).
  - **Nhất quán số dư & bút toán** (tổng ghi nợ = tổng ghi có, quy tắc làm tròn tiền tệ, xử lý cut-off time).
  - **Audit trail** (truy vết ai, khi nào, lý do, trạng thái trước/sau).
  - **Rollback rõ ràng** cho thay đổi schema DB hoặc cấu hình triển khai.
- **Kỷ luật Git:** agent không tự chạy `git push`, `git reset --hard`, `git clean -f` hay `git branch -D`. Dev kiểm soát commit và tự tạo MR.
