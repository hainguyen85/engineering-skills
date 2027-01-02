---
inclusion: always
---

# Kiến trúc LLM Wiki & Quy ước Vận hành Second Brain

Kho này là **Second Brain cá nhân** vận hành theo mô hình **LLM Wiki** trên máy tính làm việc (tách rời khỏi các repo code dự án):

- `00-inbox/`: đầu vào thô, ghi chú nhanh chưa gọt (`.md` hoặc `.txt`).
- `10-raw/`: tài liệu gốc đã làm sạch (`<REDACTED>`). **Bất biến:** chỉ đọc để trích dẫn và đối chiếu, không sửa nội dung gốc.
- `20-wiki/`: kho tri thức đã biên tập (`projects/`, `domains/`, `systems/`, `people-teams/`, `decisions/`, `concepts/`, `tech-debt.md`, `_index.md`).
- `30-daily/`: bảng việc cần làm trung tâm (`todo.md`), nhật ký theo ngày (`YYYY-MM-DD.md`) và tổng hợp tuần (`weekly-YYYY-Www.md`).
- `90-archive/`: dự án đã đóng hoặc ghi chú đã được thay thế (`superseded_by`).

## Kỷ luật biên tập & khai thác

- **Đọc mục lục hoặc dùng `brain-graph` MCP trước khi quét rộng:** luôn bắt đầu từ `20-wiki/_index.md` hoặc tool `brain_search` / `brain_context` để định vị đúng trang liên quan.
- **Tách rạch ròi sự thật vs giả định:** khi tổng hợp hoặc trả lời, trích dẫn rõ link Markdown `[Tên trang](duong-dan.md)` (có thể bấm trực tiếp trong Kiro IDE và Offline HTML Portal); nội dung chưa chốt gắn nhãn `PENDING` hoặc `[ASSUMPTION]`, không tự suy diễn quy định nghiệp vụ hay quyết định dự án.
- **Cập nhật tri thức tích lũy:** khi nạp nguồn mới đè lên quy định/quyết định cũ, cập nhật trang hiện hành trong `20-wiki/`, giữ dấu vết thay thế (`superseded`) và đồng bộ `20-wiki/_index.md` cùng `GLOSSARY.md` (qua `domain-modeling` khi xuất hiện thuật ngữ mới).
- **Quy ước tên file & liên kết:** dùng `kebab-case` tiếng Việt không dấu (ví dụ `proj-qr-doi-soat-t0.md`), nối giữa các trang bằng **link Markdown tương đối chuẩn** `[Tên hiển thị](../thu-muc/ten-file.md)` để bấm mở trực tiếp trong Kiro IDE mà không cần Obsidian (`brain-graph` vẫn hỗ trợ cả `[[wikilinks]]` nếu có).
