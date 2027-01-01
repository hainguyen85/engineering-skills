# Kiến trúc & Hướng dẫn Sử dụng Custom Agent `release-cab`

Tài liệu thiết kế và vận hành cho Kiro Custom Agent **[`.kiro/agents/release-cab.md`](../agents/release-cab.md)** — chuyên tổng hợp **nhiều MR thành 1 hồ sơ Release / CAB** hoàn chỉnh (thay vì làm tay sau `/pr` từng MR) và soạn nháp **Postmortem / RCA** khi có sự cố sản xuất.

- **Trạng thái:** Đã triển khai từ **`v0.4`** tại [`agents/release-cab.md`](../agents/release-cab.md).
- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [sổ tay `playbooks.md`](./playbooks.md) · [steering `db-migration-safety.md`](../steering/db-migration-safety.md) · [tổng quan `kiro-integration/README.md`](../README.md).

---

## 1. Kiến trúc & ranh giới quyền

```mermaid
flowchart TB
    subgraph IN["Nguồn đầu vào chỉ đọc"]
        GIT["git log / diff / tag\n(từ tag release trước đến HEAD)"]
        SPEC["Kiro Specs\n.kiro/specs/slug/"]
        MIG["Script migration & config diff\n(đối chiếu db-migration-safety.md)"]
        LOG["Log sự cố đã ẩn PII\n(chỉ cho chế độ Postmortem)"]
    end

    subgraph AGENT["Custom Agent: release-cab (.kiro/agents/release-cab.md)"]
        PERM["tools: read, write, shell\nshell: git status/diff/log/tag/rev-parse/show\nfs_write CHỈ: docs/releases/**, docs/postmortems/**\nKHÔNG sửa src/, .kiro/specs/, migration"]
        RES["Nạp sẵn:\nAGENTS.md · GLOSSARY.md\nbanking-security.md · db-migration-safety.md\nskill://.kiro/skills/pr/SKILL.md"]
        PERM --> RES
    end

    subgraph OUT["Đầu ra chuẩn"]
        CAB["docs/releases/release-ver.md\n(5 phần hồ sơ CAB + runbook rollback)"]
        PM["docs/postmortems/YYYY-MM-DD-slug.md\n(timeline, RCA không đổ lỗi, action items)"]
    end

    IN --> AGENT
    AGENT --> CAB
    AGENT --> PM
```

**Vì sao tách riêng thay vì dùng `/pr`?** `/pr` tối ưu cho **1 MR đơn lẻ** (*Summary, Evidence, Merge Danger*). Đợt release ngân hàng gom nhiều MR, nhiều migration và thay đổi config liên service — cần một agent có **ranh giới ghi khoá chặt vào `docs/releases/` & `docs/postmortems/`** và tự đối chiếu `db-migration-safety.md`.

---

## 2. Luồng lập hồ sơ Release / CAB

```mermaid
sequenceDiagram
    actor TL as Techlead / Release Lead
    participant RC as release-cab (Custom Agent)
    participant GIT as Git & .kiro/specs/
    participant CAB as Hội đồng CAB / Ops

    TL->>RC: 1. Chuyển sang release-cab (Agent Picker / /agent swap release-cab)
    TL->>RC: 2. Đưa mốc tag trước -> HEAD (hoặc danh sách MR) + bằng chứng UAT
    RC->>GIT: 3. Quét git log/diff, migration, config/flag và .kiro/specs/ liên quan
    RC-->>TL: 4. Xuất docs/releases/release-ver.md (đủ 5 phần, thiếu dữ kiện gắn PENDING)
    TL->>RC: 5. Bổ sung bằng chứng test / xác nhận thứ tự deploy liên service
    RC-->>TL: 6. Chốt runbook rollback & checklist smoke test sau Go-Live
    TL->>CAB: 7. Đính kèm hồ sơ vào ticket CAB / release
```

---

## 3. Hai chế độ hoạt động

### Chế độ 1 — Hồ sơ Release / CAB (`docs/releases/release-<version-or-date>.md`)

| Phần bắt buộc | Nội dung chính |
|---|---|
| **1. Scope & Traceability** | Bảng MR/commit ↔ `.kiro/specs/<slug>/` / story ↔ thay đổi nghiệp vụ. |
| **2. DB Migration & Lock/Rollback** | Phân loại theo [`db-migration-safety.md`](../steering/db-migration-safety.md): expand/contract, nguy cơ lock bảng nóng T+0, `two-way` vs `one-way`, hướng rollback / forward-fix. |
| **3. Config, Flags & Thứ tự Deploy** | Danh sách env/config/feature flag (ẩn giá trị secret), phụ thuộc liên service, thứ tự triển khai. |
| **4. Bằng chứng Test & Smoke Test** | Tổng hợp test evidence (phần thiếu gắn `PENDING`), checklist healthcheck/smoke test sau Go-Live. |
| **5. Rủi ro & Runbook Rollback** | `Door` (`one-way` / `two-way`), `Blast Radius`, ngưỡng kích hoạt rollback và các bước rollback theo thứ tự ngược. |

### Chế độ 2 — Nháp Postmortem / RCA (`docs/postmortems/<YYYY-MM-DD>-<slug>.md`)

Gồm: tóm tắt sự cố & tác động (gồm cả kiểm tra có cần đối soát bù không), timeline theo mốc giờ, root cause tập trung vào hệ thống/quy trình (không đổ lỗi cá nhân), và action items ưu tiên hook/automated check/monitoring.

---

## 4. Prompt mẫu

```text
# Chế độ 1 — Lập hồ sơ Release / CAB
Lập hồ sơ Release/CAB tại docs/releases/release-v2.4.0.md cho phạm vi v2.3.0..HEAD.
Đối chiếu các file trong .kiro/specs/, script migration và diff config.
Ghi PENDING cho mọi bằng chứng UAT hoặc cấu hình chưa thấy trong repo; ẩn PII/secret bằng <REDACTED>.

# Chế độ 2 — Nháp Postmortem / RCA
Soạn nháp Postmortem tại docs/postmortems/2027-01-15-timeout-settlement.md
dựa trên timeline và log đã ẩn PII mình dán dưới đây, kèm git log liên quan.
Không suy diễn nguyên nhân chưa có bằng chứng.
```

## 5. Lưu ý kiểm chứng thực địa

1. Không dùng `release-cab` thay cho hệ thống quản lý change chính thức — nó tạo bản tổng hợp chuẩn để Techlead rà nhanh rồi đưa vào ticket CAB.
2. Không đặt rule chặn web trong `release-cab.md` (allow-list mạng doanh nghiệp đã lọc URL ở tầng hạ tầng).
3. Kiểm chứng trên máy làm việc: xác nhận `fs_write` chỉ cho phép ghi `docs/releases/**` và `docs/postmortems/**`, không cho sửa `src/` hay migration (xem [`case-studies/01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md)).
