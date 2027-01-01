# Case study & kiểm chứng thực địa

Thư mục này ghi lại kết quả kiểm chứng thực địa (đối chiếu [checklist mục 6.2](../docs/ket-hop-kiro-bmad-matt-pocock.md#62-checklist-kiểm-chứng-thực-địa-trên-máy-ngân-hàng)) và các tình huống áp dụng thật mô hình kết hợp Kiro + BMAD v7.3 + Matt Pocock để làm đầu vào cho các vòng tinh chỉnh tiếp theo.

| # | Tình huống / Thử nghiệm | Vòng tinh chỉnh |
|---|---|---|
| [01](01-kiem-chung-thuc-dia.md) | Kiểm chứng thực địa bộ `kiro-integration` trên máy làm việc (Khối A–E) | `v0.4` |

## Mẫu ghi lại thực tế

```md
### YYYY-MM-DD: <tóm tắt một dòng>

**Phiên bản tài liệu:** `v0.x` · **Phiên bản Kiro:** <IDE/CLI> · **BMAD / Matt:** <version / commit>

- **Bối cảnh:** đầu vào có gì, muốn kiểm chứng hoặc đạt gì.
- **Đã làm:** cấu hình `.kiro/`, skill/agent đã gọi, thứ tự bước; chỗ nào làm khác tài liệu hiện hành.
- **Kết quả & điểm vướng:** phần nào chạy tốt, phần nào lỗi/lệch kỳ vọng (ví dụ xung đột mô tả, hook, `uv`, TLS, context usage).
- **Điều chỉnh cần đưa về `docs/`:** đề xuất sửa mục nào trong `ket-hop-kiro-bmad-matt-pocock.md` (và ghi vào Changelog ở `kiro-integration/README.md`).
```

## Không ghi

Tên ngân hàng, tên khách hàng, mã nguồn nội bộ, dữ liệu thật (PII, CIF, PAN, số tài khoản), secret hay hostname nội bộ. Mô tả ở dạng tổng quát.
