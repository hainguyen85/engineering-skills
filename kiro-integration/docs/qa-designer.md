# Thiết kế Đề xuất: Custom Agent `qa-designer` (Chờ Khảo sát Bộ phận QA)

> **Trạng thái:** Thiết kế đề xuất (`v0.4`) — **chưa tạo `agents/qa-designer.md`**. Tài liệu này chốt kiến trúc và luồng đề xuất trước để dùng làm nền khảo sát thực tế quy trình và nhu cầu thật của bộ phận QA trước khi quyết định triển khai.

- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [`code-reviewer.md`](./code-reviewer.md) · [`release-cab.md`](./release-cab.md) · [tổng quan `kiro-integration/README.md`](../README.md).

---

## 1. Kiến trúc đề xuất & ranh giới quyền

```mermaid
flowchart TB
    subgraph IN["Nguồn đầu vào chỉ đọc"]
        STORY["story-slug.md\n(EARS + INV-N từ bmad-planner)"]
        SPEC["Kiro Spec\n.kiro/specs/slug/{requirements,bugfix,design}.md"]
        GLOSS["GLOSSARY.md\n(thuật ngữ nghiệp vụ chuẩn)"]
        HANDOFF["## QA Handoff Notes\n(từ code-reviewer sau khi code xong)"]
        QAKB["(Tuỳ chọn) knowledgeBase\nchuẩn test / checklist QA nội bộ"]
    end

    subgraph QA["Custom Agent đề xuất: qa-designer"]
        PERM["tools: read, write, shell (tuỳ chọn)\nfs_write CHỈ: docs/qa/** (hoặc tests/e2e/** nếu có auto)\nKHÔNG sửa src/ và KHÔNG sửa .kiro/specs/"]
        ROLE["Vai trò: phân tích độ phủ kiểm thử,\nthiết kế kịch bản SIT/UAT & dữ liệu giả lập"]
        PERM --> ROLE
    end

    subgraph OUT["Đầu ra đề xuất"]
        MAT["UAT Test Matrix\n(REQ-ID <-> TC-ID, Markdown/CSV)"]
        DATA["Synthetic Test Data Plan\n(0 PII / CIF / PAN thật)"]
        REG["Regression & Cut-off Impact Map\n(nối sang release-cab)"]
    end

    IN --> QA
    QA --> MAT
    QA --> DATA
    QA --> REG
```

**Nguyên tắc cốt lõi:** `qa-designer` **không** được sửa code sản phẩm (`src/**`) hay tự thay đổi spec (`.kiro/specs/**`). Nếu phát hiện requirement thiếu/không kiểm thử được, agent đánh dấu `GAP` / `PENDING` để PO hoặc Techlead quay lại Kiro `Spec` Agent xử lý.

---

## 2. Luồng phối hợp 2 điểm chạm (Shift-Left + Pre-UAT)

```mermaid
sequenceDiagram
    actor PO as PO / Techlead
    actor DEV as DEV (Spec Agent)
    actor CR as code-reviewer
    actor QD as qa-designer (Đề xuất)
    actor QA as Bộ phận QA (SIT / UAT)

    Note over PO,QA: Điểm chạm 1 — Shift-Left (song song lúc DEV code)
    PO->>QD: 1. Đưa .kiro/specs/slug/requirements.md (đã qua Analyze Requirements) + GLOSSARY.md
    QD-->>QA: 2. Rà tính kiểm thử được (testability) + phác khung UAT Test Matrix sớm
    QD-->>PO: Báo cáo GAP nếu có AC mơ hồ / thiếu edge case

    Note over DEV,CR: DEV triển khai trong Kiro Spec Agent -> Review
    DEV->>CR: 3. Chạy code-reviewer (Standards / Spec / Security & Banking Gate)
    CR-->>QD: 4. Chuyển diff summary + ## QA Handoff Notes

    Note over QD,QA: Điểm chạm 2 — Pre-UAT (chốt bộ test trước khi nhận build)
    QD-->>QA: 5. Cập nhật Test Matrix (phủ auto vs test tay) + Synthetic Data Plan + Regression Map
    QA-->>PO: 6. Chạy SIT/UAT, đính kèm kết quả sign-off sang release-cab
```

---

## 3. Sáu nhóm kịch bản đặc thù ngân hàng nên phủ

| Nhóm kịch bản | Trọng tâm kiểm tra |
|---|---|
| **1. Truy vết EARS (`REQ-ID ↔ TC-ID`)** | Mọi mệnh đề `WHEN ... SHALL ...` và `SHALL CONTINUE TO` (với `Bugfix Spec`) đều có ít nhất 1 ca test dương và 1 ca âm. |
| **2. Boundary & Rounding** | Hạn mức 0 / sát trần / vượt trần, số tiền lẻ, quy tắc làm tròn tiền tệ, đa tiền tệ (nếu có). |
| **3. Negative & Auth / Permission** | Sai quyền, chéo tenant/khách hàng (IDOR), trạng thái tài khoản bị khoá/phong toả, payload sai định dạng hoặc thiếu trường bắt buộc. |
| **4. Concurrency & Idempotency** | Gửi trùng `idempotencyKey`, hai request rút/chuyển tiền đồng thời trên cùng số dư, timeout ở đối tác rồi retry. |
| **5. Cut-off Time & Reconciliation** | Giao dịch trước/đúng/sau giờ cut-off T+0/T+1, ngày nghỉ lễ/cuối tuần, lệch trạng thái giữa service nội bộ và hệ thống lõi. |
| **6. Synthetic Test Data** | Đề xuất bộ dữ liệu giả lập rõ ràng (số tài khoản/thẻ test hợp lệ theo format nhưng **không** dùng PII, CIF hay PAN thật). |

---

## 4. Bộ câu hỏi khảo sát thực tế bộ phận QA

Mang 4 nhóm câu hỏi dưới đây trao đổi với QA trước khi quyết định dựng `agents/qa-designer.md` (hay chỉ cần một template/playbook nhẹ):

### A. Công cụ & định dạng đầu ra
- QA hiện quản lý test case và thực thi ở đâu (Jira/Xray, Zephyr, TestRail, Excel/Google Sheet hay Markdown trong Git)?
- Định dạng import thuận tiện nhất là gì (CSV theo cột cố định, Gherkin `.feature`, bảng Markdown)?
- Có cần phân biệt cấu trúc test case giữa **SIT** và **UAT** không?

### B. Thời điểm tham gia & phân vai manual / automation
- QA thường nhận yêu cầu từ lúc nào (ngay khi chốt BRD/story — *Shift-Left*, hay sau khi DEV merge code)?
- Tỷ lệ kiểm thử thủ công vs tự động (API/E2E) hiện tại là bao nhiêu? QA có trực tiếp viết code test vào repo hay chỉ viết kịch bản?
- `## QA Handoff Notes` từ `code-reviewer` đã đủ thông tin chưa, hay QA muốn thêm trường nào (cURL mẫu, payload mẫu, SQL kiểm chứng kết quả)?

### C. Dữ liệu & môi trường SIT / UAT
- Dữ liệu test tạo bằng cách nào (tài khoản dựng sẵn cố định, script seed, hay phải nhờ Core/DBA chuẩn bị)?
- Các hệ thống ngoài/đối tác trên SIT/UAT được mock hay gọi sandbox thật? Có cần QA kiểm tra các kịch bản timeout/mã lỗi cụ thể?

### D. Log bug & cổng sign-off cho `release-cab`
- Mẫu log bug hiện tại cần trường nào (bước tái hiện, correlation ID, log đã ẩn PII, mức độ nghiêm trọng)?
- Bằng chứng QA sign-off nào bắt buộc phải đính kèm vào hồ sơ CAB (`release-cab`)?

---

## 5. Tiêu chí quyết định sau buổi khảo sát

- **Tạo Custom Agent `agents/qa-designer.md`** nếu QA thường xuyên nhận spec từ Kiro/BMAD và muốn AI sinh test matrix/kịch bản E2E theo chuẩn cố định hoặc có kho guideline QA nội bộ để gắn `knowledgeBase`.
- **Chỉ giữ 1 template nhẹ trong `playbooks.md`** nếu QA chủ yếu nhập tay trên công cụ ngoài (Jira/Excel) và chỉ thỉnh thoảng cần rà thiếu edge case từ `requirements.md`.
