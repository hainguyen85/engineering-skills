---
inclusion: fileMatch
fileMatchPattern: ["20-wiki/**/*.md"]
---

# Chuẩn Schema & Mẫu Trang Wiki (`20-wiki/`)

Mọi file trong `20-wiki/` (trừ `_index.md`) bắt buộc có YAML frontmatter chuẩn để hỗ trợ cả đọc nhanh, bấm link trong Kiro IDE lẫn lập chỉ mục Knowledge Graph:

```yaml
---
id: <loai>-<slug-khong-dau>      # VD: proj-qr-t0, sys-payment-core, dec-2027-01-idempotency
type: project                    # project | domain | system | person-team | decision | concept
title: <Tiêu đề tiếng Việt ngắn gọn>
status: active                   # active | waiting | done | superseded
domain: [thanh-toan]             # Danh sách domain kebab-case
systems: [systems/sys-example]   # Đường dẫn tương đối từ 20-wiki/ hoặc id node
teams: [people-teams/team-example]
updated: YYYY-MM-DD
sources: [10-raw/YYYY-MM-DD-nguon]
---
```

Trong nội dung Markdown, luôn dùng link tương đối chuẩn như `[Core Payment](../systems/sys-payment-core.md)` để bấm mở trực tiếp trong Kiro IDE và Offline HTML Portal.

## Cấu trúc thân trang theo từng `type`

- **`project` (`20-wiki/projects/proj-*.md`):** `## Mục tiêu & Phạm vi`, `## Trạng thái hiện tại`, `## Quyết định đã chốt`, `## Rủi ro & PENDING`, `## Nhật ký cập nhật`.
- **`domain` (`20-wiki/domains/*.md`):** `## Khái niệm cốt lõi`, `## Luồng nghiệp vụ & Bất biến` (idempotency, cut-off, hạch toán, hoàn trả), `## Hệ thống liên quan`, `## Nguồn tham chiếu`.
- **`system` (`20-wiki/systems/sys-*.md`):** `## Vai trò logic`, `## Luồng tích hợp & Topic/API khái niệm`, `## Lỗi thường gặp & Hướng xử lý`, `## Team phụ trách`.
- **`person-team` (`20-wiki/people-teams/team-*.md`):** `## Phạm vi sở hữu`, `## Hệ thống/Nghiệp vụ phụ trách`, `## Kênh phối hợp & Lưu ý` (không ghi thông tin cá nhân nhạy cảm).
- **`decision` (`20-wiki/decisions/dec-*.md`):** `## Bối cảnh`, `## Quyết định`, `## Phương án đã cân nhắc & Đánh đổi`, `## Hệ quả / Thay thế cho` (`superseded_by` nếu đã lỗi thời).
- **`concept` (`20-wiki/concepts/*.md`):** `## Tóm tắt 3 câu`, `## Chi tiết cốt lõi`, `## Áp dụng thực tế`, `## Liên kết mở rộng`.
