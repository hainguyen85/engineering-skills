---
inclusion: fileMatch
fileMatchPattern: ["**/migrations/**", "**/migration/**", "**/db/changelog/**", "**/*liquibase*", "**/*flyway*", "**/*.sql"]
---

# An toàn DB Migration trong Ngân hàng (Zero-Downtime & Rollback)

Khi tạo hoặc sửa file SQL / Liquibase / Flyway / migration, bắt buộc tuân thủ:

- **Expand-and-Contract (tương thích rolling deploy):**
  - Không xoá cột, đổi tên cột, thu hẹp kiểu dữ liệu hay thêm `NOT NULL` không có giá trị mặc định trong cùng một đợt deploy với code ứng dụng.
  - Tách thành các đợt an toàn: **Expand** (thêm cột/bảng nullable, dual-write) → **Batched Backfill** → **Switch Read** → **Contract** (xoá cột cũ ở release sau).
- **An toàn khoá bảng & lưu lượng T+0:**
  - Tránh DDL gây lock bảng nóng trong giờ giao dịch (ví dụ trên Postgres dùng `CREATE INDEX CONCURRENTLY`, thêm constraint với `NOT VALID` rồi `VALIDATE CONSTRAINT`; trên MySQL/Oracle kiểm tra tuỳ chọn online/inplace DDL tương ứng).
  - Backfill dữ liệu lớn phải chia batch nhỏ có điểm dừng, tránh phình transaction log/undo log và replica lag.
- **Rollback & phân loại One-Way / Two-Way Door:**
  - Ghi rõ mỗi migration là **two-way** (có script rollback an toàn) hay **one-way** (bắt buộc kèm kế hoạch *forward-fix*).
  - **Không viết rollback làm mất dữ liệu giao dịch tài chính** đã phát sinh sau thời điểm Go-Live.
- **Đối soát, Index & Bảo mật dữ liệu:**
  - Kiểm tra index phục vụ truy vấn đối soát (T+0/T+1), cut-off và khoá ngoại.
  - File migration phải có version tất định, idempotent nếu tool hỗ trợ; tuyệt đối **không chèn PII / dữ liệu khách hàng thật** vào seed/fixture SQL.
