# Kiến trúc & Hướng dẫn Sử dụng Custom Agent `code-reviewer`

Tài liệu thiết kế và vận hành cho Kiro Custom Agent chỉ đọc **[`.kiro/agents/code-reviewer.md`](../agents/code-reviewer.md)** — phục vụ 2 cổng kiểm soát chất lượng quan trọng nhất của vai Techlead / Architect: **(1) duyệt Spec & Tasks trước khi giao Implement**, và **(2) duyệt code/MR trước khi bàn giao QA test**.

- **Trạng thái:** Đã triển khai từ **`v0.3`** tại [`agents/code-reviewer.md`](../agents/code-reviewer.md).
- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [sổ tay `playbooks.md`](./playbooks.md) · [tài liệu `bmad-planner.md`](./bmad-planner.md) · [tổng quan `kiro-integration/README.md`](../README.md).

---

## 1. Kiến trúc chỉ đọc & vị trí trong chu trình 4 chặng

```mermaid
flowchart TB
    subgraph FLOW["Chu trình 4 chặng của Techlead / Architect"]
        S1["1. Kiến trúc & Giải pháp\n(bmad-planner)"]
        S2["2. Review Spec & Tasks\n(Kiro Spec + code-reviewer chế độ 2)"]
        S3["3. Implement\n(DEV khác hoặc tự làm qua Spec / Bug Fix)"]
        S4["4. Review code trước QA\n(code-reviewer chế độ 1 + bmad-walkthrough)"]
        S1 --> S2 --> S3 --> S4
    end

    subgraph AGENT["Custom Agent: code-reviewer (.kiro/agents/code-reviewer.md)"]
        PERM["Chỉ đọc: tools = ['read', 'shell']\nKHÔNG có 'write' / fs_write\nshell: git status/diff/log/rev-parse/ls-files, uv run"]
        RES["Nạp sẵn:\nAGENTS.md · GLOSSARY.md · banking-security.md\nskill://code-review · skill://bmad-walkthrough"]
        OUT["Đầu ra tách trục:\nStandards | Spec | Security & Banking | QA Handoff Notes"]
        PERM --> RES --> OUT
    end

    S2 -.->|"Soát .kiro/specs/slug/"| AGENT
    S4 -.->|"Soát diff / MR"| AGENT
```

**Vì sao phải tách thành Custom Agent chỉ đọc thay vì review ngay trong `Default` hoặc `Spec` agent?**

1. **Không bao giờ lén sửa code hay spec:** `tools: ["read", "shell"]` (không có `write`) ép agent chỉ báo cáo phát hiện và đề xuất hướng sửa — mọi thay đổi phải quay lại `Default` hoặc `Spec` agent.
2. **Ngữ cảnh tươi, không thiên vị người code:** phiên review không dính lịch sử thử-sai lúc implement.
3. **Bắt buộc tách 3 trục báo cáo:** tránh tình trạng code sạch đẹp (Standards pass) che lấp việc làm sai spec (Spec fail) hoặc lộ dữ liệu nhạy cảm (Security fail).

---

## 2. Luồng review code trước khi bàn giao QA

```mermaid
sequenceDiagram
    actor TL as Techlead / Reviewer
    participant CR as code-reviewer (Read-only)
    participant DEV as DEV (Default / Spec Agent)
    participant QA as QA / UAT

    TL->>CR: 1. Chuyển sang code-reviewer (Agent Picker / /agent swap code-reviewer)
    TL->>CR: 2. Yêu cầu review MR / diff + #spec:slug
    opt MR lớn hoặc chạm module legacy
        CR->>CR: Gọi /bmad-walkthrough dẫn đường đọc file trọng yếu
    end
    CR->>CR: 3. Đọc CODING_STANDARDS.md, REVIEW.md, GLOSSARY.md, spec và git diff
    CR-->>TL: 4. Báo cáo tách riêng: Standards / Spec / Security & Banking + QA Handoff Notes
    alt Có finding chặn
        TL-->>DEV: 5a. Gửi danh sách finding để sửa trên Default / Spec Agent
        DEV-->>TL: Cập nhật MR → quay lại bước 2
    else Đạt chuẩn bàn giao
        TL->>QA: 5b. Dùng /pr (Evidence + Merge Danger) + QA Handoff Notes để đẩy QA test
    end
```

---

## 3. Ba trục báo cáo tách biệt + `QA Handoff Notes`

| Phần báo cáo | Nội dung kiểm tra | Nguồn đối chiếu |
|---|---|---|
| **`## Standards`** | Vi phạm chuẩn đã tài liệu hoá của repo và 12 Fowler smells (*Mysterious Name, Duplicated Code, Feature Envy, Primitive Obsession, Shotgun Surgery…*). Bỏ qua lỗi formatter/linter đã tự động hoá. | `CODING_STANDARDS.md`, `REVIEW.md`, skill `code-review` |
| **`## Spec`** | Đối chiếu hành vi thực tế với spec: **(a)** yêu cầu thiếu/làm dở, **(b)** hành vi thừa (*scope creep*), **(c)** cài đặt sai so với yêu cầu. | `#spec:<slug>` hoặc `.kiro/specs/<slug>/{requirements,bugfix,design,tasks}.md` |
| **`## Security & Banking Gate`** | Rò rỉ PII/CIF/PAN/secret trong log/error/test, phân quyền/IDOR, SQLi/XSS/command injection, idempotency, bất biến số dư & làm tròn tiền tệ, race condition giao dịch, an toàn rollback khi có migration. | `.kiro/steering/banking-security.md`, diff code & migration |
| **`## QA Handoff Notes`** | **(1)** AC/edge case nào đã phủ test tự động vs cần QA test tay trên UAT; **(2)** dữ liệu/cấu hình môi trường cần chuẩn bị (flag, mock đối tác, cut-off time); **(3)** phạm vi ảnh hưởng hồi quy cần smoke test. | Test suite trong diff + `requirements.md` / `bugfix.md` |

---

## 4. Cơ chế `bmad-walkthrough` cho MR lớn & chế độ chạy 0 Python

- **Khi đã cài đủ `skill-packs/upstream/` + Python ≥ 3.11 / `uv`:** `code-reviewer` nạp `skill://.kiro/skill-packs/upstream/bmad-walkthrough/SKILL.md` và chạy được `/bmad-walkthrough` để dẫn Techlead đi từng bước qua một MR lớn, commit phức tạp hoặc module legacy.
- **Khi DEV chỉ copy gói 10 skill Matt (0 Python, chưa copy `upstream/`):** `code-reviewer` vẫn hoạt động đầy đủ cho 3 trục review + `QA Handoff Notes` (từ skill `code-review` thuần Markdown); nếu yêu cầu walkthrough MR lớn, agent tự lập lộ trình đọc theo file và luồng dữ liệu chính thay cho script `bmad-walkthrough`.

---

## 5. Chế độ 2 — Review Spec & Tasks trước khi giao Implement

Trước khi giao DEV hoặc bắt đầu code, chuyển sang `code-reviewer` để soát chéo **chỉ đọc** bộ `.kiro/specs/<slug>/{requirements,design,tasks}.md` đối chiếu với tài liệu kiến trúc/ADR thượng nguồn và `GLOSSARY.md`:

- `requirements.md` (EARS, `INV-N`, `GLOSSARY.md`, failure mode & concurrency)
- `design.md` (khớp `AD-n`, không *shallow module*, đúng seam/4 nhóm dependency theo `codebase-design`, idempotency/audit/rollback)
- `tasks.md` (*vertical slice*, kích thước vừa đủ, đặt characterization/seam test & PBT đúng chỗ)

Chi tiết checklist từng file và prompt mẫu nằm tại **[Playbook 6 trong `playbooks.md`](./playbooks.md#playbook-6-review-spec-và-tasks-trước-khi-giao-implement)**.

---

## 6. Lưu ý cấu hình & kiểm chứng thực địa

1. **`CODING_STANDARDS.md` và `REVIEW.md` không bắt buộc tồn tại sẵn:** `code-reviewer` kiểm tra nếu có thì đọc, không có thì vẫn dựa vào 12 Fowler smells và `.kiro/steering/banking-security.md`.
2. **Bảo vệ dữ liệu khi trích dẫn:** mọi chuỗi nghi là secret, token, khoá ký hoặc số tài khoản thật đều phải thay bằng `<REDACTED>` trong báo cáo review.
3. **Không cần rule chặn web trong `code-reviewer.md`:** allow-list mạng doanh nghiệp đã lọc URL ở tầng hạ tầng.
4. **Cần kiểm chứng trên máy làm việc:** xác nhận Kiro IDE/CLI thực sự chặn thao tác ghi file khi đang ở `code-reviewer`, và `/bmad-walkthrough` chạy trơn khi đã copy `skill-packs/upstream/` + cấu hình Python/`uv`.
