# Backlog Cải tiến Bộ Kit Second Brain

Các hạng mục dưới đây được ghi nhận để giữ phạm vi hiện tại gọn nhẹ và sẽ triển khai ở vòng tiếp theo khi có nhu cầu thực tế:

## BL-1 — Skill `decision` (So sánh phương án & Mini-ADR)
- **Mục tiêu:** Đọc bối cảnh các trang liên quan trong `20-wiki/`, lập bảng so sánh ưu/nhược điểm và rủi ro ngân hàng (*idempotency, rollback, hiệu năng, vận hành*) giữa 2–3 phương án kỹ thuật/nghiệp vụ, rồi lưu thành trang chuẩn trong `20-wiki/decisions/` kèm cập nhật `superseded_by` cho quyết định cũ.
- **Tạm thời dùng thay thế:** Dùng `brain-ingest` hoặc `brain-incident` (Mode B) để ghi quyết định vào `20-wiki/decisions/`.

## BL-2 — Skill & Scanner `pending` (Theo dõi câu hỏi mở liên phòng ban)
- **Mục tiêu:** Bổ sung hàm Python stdlib quét toàn bộ các mục `- [ ]` và nhãn `PENDING` đang mở trong `20-wiki/projects/` và `30-daily/` để xuất bảng *"Đang chờ ai – từ ngày nào – thuộc dự án nào"*, nối thẳng sang `to-questionnaire` khi cần nhắc lại BA/Risk/Ops/DBA.
- **Tạm thời dùng thay thế:** Dùng `brain-briefing` (Pre-Meeting mode) hoặc tìm chuỗi `PENDING` qua `brain_search`.

## BL-3 — Chốt đổi tên thương hiệu bộ kit (cân nhắc `memo`)
- **Mục tiêu:** Khi người dùng chốt tên cuối cùng (hiện đang cân nhắc tiền tố `memo` thay cho `brain`), đổi tên đồng bộ thư mục kit, prefix skills (`<prefix>-*`), agents (`<prefix>-librarian`, `<prefix>-advisor`), MCP server và unit tests trong một lượt.
