# Thiết kế Đề xuất: Custom Agent `ba-analyst` (Chờ Khảo sát Bộ phận BA)

> **Trạng thái:** Thiết kế đề xuất (`v0.4`) — **chưa tạo `agents/ba-analyst.md`** (nhưng **`bmad-agent-analyst` (Mary)**, **`bmad-customize`** và **`prototype`** đã được đóng gói sẵn trong bộ kit để sẵn sàng dựng agent ngay sau khi khảo sát thực tế đội BA). Tài liệu này chốt kiến trúc, luồng làm việc và định hướng tách gói cài đặt theo từng vai trò (hướng tới ứng dụng AI mức độ 4–5 trong ngân hàng).

- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [`kiro-custom-agents.md`](./kiro-custom-agents.md) · [`bmad-planner.md`](./bmad-planner.md) · [`code-reviewer.md`](./code-reviewer.md) · [`qa-designer.md`](./qa-designer.md) · [`release-cab.md`](./release-cab.md) · [ví dụ giả lập `01-ba-analyst-examples.md`](../examples/01-ba-analyst-examples.md) · [tổng quan `kiro-integration/README.md`](../README.md).

---

## 1. Vị trí của `ba-analyst` trong chuỗi AI-Native khép kín (hướng tới AI Level 4–5)

Trong ngân hàng, hầu hết sản phẩm, tính năng và CR đều bắt đầu từ **yêu cầu nghiệp vụ** (ý tưởng kinh doanh hoặc đề bài từ Khối Kinh doanh / KHDN). Khi mọi bộ phận cùng đi trên một trục tài liệu và một chuỗi mã truy vết, chi phí làm rõ lại giữa BA – PO – Techlead – DEV – QA – Ops giảm mạnh:

```mermaid
flowchart LR
    BA["1. ba-analyst\n(Đề xuất)\nBR-N / RULE-N / BRD"]
    PL["2. bmad-planner\n(PM / PO / Architect)\nAD-n / INV-N / EARS"]
    SP["3. Kiro Spec / Bug Fix\n(Trục thực thi duy nhất)\n.kiro/specs/slug/"]
    CR["4. code-reviewer\n(Chỉ đọc, 3 trục)\nQA Handoff Notes"]
    QA["5. qa-designer\n(Đề xuất)\nTC-ID / UAT Matrix"]
    RC["6. release-cab\n(Hồ sơ CAB & RCA)\nRollback Runbook"]

    BA -->|"CR lớn / liên hệ thống"| PL
    BA -->|"CR nhỏ / rõ phạm vi"| SP
    PL --> SP
    SP --> CR
    CR --> QA
    QA --> RC
```

**Xương sống truy vết xuyên suốt:** `BR-N / RULE-N` (BRD của BA) → `AD-n / INV-N / story-<slug>.md` (EARS của `bmad-planner`) → `.kiro/specs/<slug>/` (Kiro `Spec` Agent) → `TC-ID` (`qa-designer` / UAT) → `Release CAB` (`release-cab`).

---

## 2. Kiến trúc đề xuất & ranh giới quyền

```mermaid
flowchart TB
    subgraph IN["Nguồn đầu vào chỉ đọc"]
        IDEA["Ý tưởng KD / đề bài KHDN\nbiên bản họp, email, yêu cầu CR"]
        TPL["Mẫu tài liệu cắm rời (pluggable)\nTemplate BRD chuẩn & Template CR nhỏ"]
        GLOSS["GLOSSARY.md\n(thuật ngữ nghiệp vụ chuẩn)"]
        KB["knowledgeBase (indexType: fast)\nkho BRD/CR cũ, danh mục sản phẩm, quy định"]
    end

    subgraph BA["Custom Agent đề xuất: ba-analyst"]
        PERM["tools: read, write, shell\nfs_write CHỈ: docs/brd/**, docs/cr/**, docs/business/**,\nGLOSSARY.md, to-questionnaire-*.md, _bmad-output/**\nKHÔNG sửa src/ và KHÔNG sửa .kiro/specs/"]
        SKILL["Skill dự kiến (đã đóng gói sẵn trong kit):\nbmad-forge-idea · bmad-distill · bmad-shard-pro · bmad-agent-analyst (Mary)\nbmad-facilitate (nạp template BRD chuẩn / CR nhỏ qua bmad-customize)\nbmad-party-mode · bmad-advanced-elicitation · domain-modeling\nto-questionnaire · prototype (dựng preview UI/logic giả lập)"]
        PERM --> SKILL
    end

    subgraph OUT["Đầu ra bàn giao (2 luồng tách biệt)"]
        BRD["BRD chuẩn (docs/brd/)\ndự án, tính năng mới, CR lớn"]
        CR["Phiếu CR nhỏ riêng (docs/cr/)\nFast-Track delta As-Is -> To-Be"]
        QUEST["Bảng hỏi to-questionnaire-*.md\n(gửi Khối KD, Risk, Pháp chế, Kế toán)"]
    end

    IN --> BA
    BA --> BRD
    BA --> CR
    BA --> QUEST
```

**Ghi chú kiến trúc:**
- `ba-analyst` có thể chạy trên **repo tài liệu/nghiệp vụ riêng** (không bắt buộc BA clone repo source code ứng dụng).
- **Template BRD và CR nhỏ thiết kế dạng cắm rời (*pluggable*):** `template-brd.md` của BMAD v7.3.0 (ở `.agents/skills/bmod-method/doc-templates/template-brd.md`) chỉ đóng vai trò **khung tham chiếu ban đầu**. Khi xin được mẫu chuẩn từ đội BA, sẽ thay thẳng bằng cơ chế override (`_bmad/custom/facilitate-templates/` hoặc file trong `docs/templates/`) mà không phải sửa lại kiến trúc agent.
- **Tách riêng đầu ra `docs/cr/` (CR nhỏ) và `docs/brd/` (BRD đầy đủ)** để CR nhỏ đi nhanh, không bị ép thủ tục nặng của BRD dự án.
- Chỉ dùng `indexType: fast` cho `knowledgeBase` để chạy 100% cục bộ trong vùng mạng allow-list doanh nghiệp.

---

## 3. Luồng làm việc tách 2 nhánh (CR nhỏ Fast-Track vs BRD đầy đủ)

```mermaid
sequenceDiagram
    actor BIZ as Khối KD / KHDN
    actor BA as BA (ba-analyst)
    participant KB as knowledgeBase (fast)
    participant SH as Risk / Pháp chế / Kế toán
    participant DEV as Team Phát triển (bmad-planner / Spec)

    BIZ->>BA: 1. Gửi ý tưởng / yêu cầu CR / biên bản họp
    BA->>KB: 2. Tra cứu nhanh sản phẩm hiện hữu, BRD/CR cũ & quy định
    Note over BA: Phân loại ngưỡng: CR nhỏ hay Dự án / CR lớn?

    alt Luồng A — CR nhỏ (Fast-Track, không làm full BRD)
        BA->>BA: Soạn Phiếu CR nhỏ (docs/cr/): Delta As-Is -> To-Be, Unchanged Behavior, RULE-N đổi, AC
        BA->>BA: domain-modeling (so khớp GLOSSARY.md, gắn PENDING nếu còn nhánh nhỏ)
        BA->>DEV: Bàn giao thẳng Kiro Built-in Spec Agent (kèm grilling nếu cần làm rõ thêm)
    else Luồng B — Sản phẩm mới / Dự án / CR lớn liên hệ thống (Full BRD)
        BA->>BA: bmad-forge-idea (hoàn thiện ý tưởng) + bmad-distill (nén nguồn gốc)
        BA->>BA: domain-modeling (so khớp GLOSSARY.md, gắn PENDING chỗ mơ hồ)
        BA->>SH: Xuất to-questionnaire-*.md hỏi ràng buộc KD / tuân thủ / hạch toán
        SH-->>BA: Phản hồi & chốt luật nghiệp vụ
        BA->>BA: Mary (bmad-agent-analyst) soạn BRD theo template chuẩn công ty
        opt Đề bài rủi ro cao / nhiều khối liên quan
            BA->>BA: bmad-party-mode phản biện chéo (KD, Risk, Ops, Pháp chế)
        end
        BA->>DEV: Bàn giao BRD + GLOSSARY.md sang bmad-planner -> Kiro Built-in Spec Agent
    end
```

---

## 4. Phân loại yêu cầu, định tuyến & khung đề xuất cho CR nhỏ

| Loại yêu cầu từ KD / KHDN | Mẫu tài liệu | Đầu ra bàn giao | Đường đi tiếp theo ở Team Phát triển |
|---|---|---|---|
| **CR nhỏ** *(phạm vi hẹp, 1 service, ít/không rủi ro tuân thủ)* | **Template CR nhỏ riêng** *(cắm rời; thay bằng mẫu công ty khi có)* | Phiếu CR ngắn gọn trong `docs/cr/` (tập trung delta thay đổi & hành vi giữ nguyên) | Đi thẳng vào **`grilling` (nếu cần) + Kiro Built-in `Spec` Agent** (`Requirements-First`) |
| **Tính năng mới / CR lớn liên hệ thống / có rủi ro tuân thủ** | **Template BRD chuẩn** *(tạm tham chiếu `template-brd.md`, thay bằng mẫu công ty khi có)* | BRD đầy đủ trong `docs/brd/` (`BR-N`, `RULE-N`, As-Is/To-Be, Traceability, Approval) | Chuyển qua **`bmad-planner`** (Winston + Sofia + `bmad-party-mode`) → **Kiro Built-in `Spec` Agent** |
| **Sáng kiến lớn / sản phẩm mới cần duyệt đầu tư** | `template-opportunity.md` / `template-business-case.md` → **Template BRD chuẩn** | Business Case + BRD tổng thể đã có chữ ký sponsor | Chuyển qua **`bmad-planner`** cắt theo giai đoạn (initiative/epic) → **Kiro Built-in `Spec` Agent** |

### Khung đề xuất tạm cho Phiếu CR nhỏ (`docs/cr/CR-<mã>-<slug>.md`)

*(Thiết kế tối giản dạng delta để khớp thẳng với Kiro `Spec` Agent và thay được bằng mẫu chính thức của công ty sau này:)*

1. **Thông tin định danh:** Mã CR (`CR-xxxx`), Người yêu cầu / Owner nghiệp vụ, Mức ưu tiên, Ngày mong muốn Go-Live.
2. **Delta thay đổi (`As-Is → To-Be`):** mô tả ngắn gọn hiện tại đang chạy thế nào và cần đổi đúng điểm nào.
3. **Phạm vi & Hành vi giữ nguyên (`Unchanged Behavior`):** liệt kê rõ phần nằm ngoài phạm vi và các luồng liên quan **bắt buộc không được đổi**.
4. **Luật nghiệp vụ thay đổi (`RULE-N`):** điều kiện, hạn mức, mức phí, trạng thái mới (dạng bảng quyết định nếu có nhiều nhánh).
5. **Tiêu chí chấp nhận (AC) kiểm thử được:** viết ngắn gọn để chuyển nhanh sang `.kiro/specs/<slug>/requirements.md` và `TC-ID` của QA.
6. **Xác nhận nhanh (`Approval`):** ai xác nhận nghiệp vụ / tuân thủ (nếu cần) trước khi DEV bắt đầu.

---

## 5. Bộ câu hỏi khảo sát thực tế bộ phận BA

Mang 4 nhóm câu hỏi dưới đây trao đổi với đội BA trước khi chốt cấu hình `agents/ba-analyst.md` và chép `bmad-agent-analyst` vào bộ kit:

### A. Mẫu BRD, mẫu CR nhỏ & tiêu chí phân ngưỡng
- Xin **bản mẫu BRD chuẩn hiện hành** (Word/Confluence/Google Docs) để map sang override thay cho `template-brd.md` mặc định của BMAD.
- Hiện công ty đã có **mẫu riêng cho CR nhỏ** chưa (hay dùng form ticket Jira/RFC)? Tiêu chí nào để phân ngưỡng khi nào chỉ làm **CR nhỏ** và khi nào bắt buộc viết **BRD đầy đủ**?
- Những khối nào bắt buộc ký duyệt/góp ý ở từng loại (Khối KD, Quản trị rủi ro, Pháp chế/Tuân thủ, Kế toán/Tài chính, Vận hành, ATTT)?

### B. Đầu vào & điểm nghẽn khi bàn giao cho Team Phát triển
- Đầu vào từ KD/KHDN thường ở dạng nào (slide ý tưởng, email rời rạc, biên bản họp, yêu cầu đối thủ/thông tư)?
- Top 3 lý do Team Phát triển hay phải trả ngược BRD hoặc hỏi lại BA (thiếu ngoại lệ/edge case, thuật ngữ lẫn nghĩa, thiếu bảng luật tính phí/hạn mức, hay thiếu kịch bản cut-off/đối soát)?

### C. Môi trường & công cụ làm việc của BA
- BA có sẵn sàng dùng Kiro IDE/CLI trên repo tài liệu Git không, hay cần xuất file HTML / `.docx` / Markdown copy vào Confluence để trình ký?
- Kho quy định/sản phẩm cũ hiện nằm ở đâu để đánh giá khả năng gắn `knowledgeBase` (`indexType: fast`) an toàn (không chứa dữ liệu khách hàng thật)?

### D. Quy ước đánh mã & từ điển nghiệp vụ
- Quy ước mã hiện tại của công ty cho yêu cầu/CR là gì (`CR-xxxx`, `BR-N`, mã Jira…) để nối truy vết xuyên suốt sang `story-<slug>.md`, `.kiro/specs/<slug>/`, `TC-ID` và `release-cab`?
- Hiện có sẵn `GLOSSARY.md` hoặc bộ định nghĩa thuật ngữ dùng chung giữa BA và IT chưa?

---

## 6. Định hướng tách gói cài đặt theo từng Role (lộ trình Installer sau này)

Vì mỗi vai trò chỉ cần đúng tập tối thiểu (tránh choáng ngợp và hạn chế rủi ro phân quyền), khi xây script cài đặt tự động ở vòng sau sẽ tách theo **5 profile độc lập**:

| Role | Custom Agent | Skill / Skill-pack cài vào máy | Steering & Hooks | Runtime Python/`uv` |
|---|---|---|---|---|
| **BA** *(đề xuất)* | `ba-analyst` | `bmad-agent-analyst` (Mary), `bmad-forge-idea`, `bmad-distill`, `bmad-shard-pro`, `bmad-party-mode`, `bmad-advanced-elicitation`, `bmad-customize`, `bmad-facilitate`, `domain-modeling`, `to-questionnaire`, `prototype` (+ nền `bmad`, `bmod-*`) | `banking-security.md`, `glossary-pointer.md`, `kiroignore.sample`, `bmad-rules.sample.toml` | Có (≥ 3.11) |
| **PM / PO / Techlead** | `bmad-planner`, `code-reviewer`, `release-cab` | 16 skill DEV (`skills/`) + 16 thư mục BMAD (`skill-packs/upstream/`) | Đủ 5 steering + `banking-guardrails.json` + `bmad-rules.sample.toml` | Có (≥ 3.11) |
| **DEV** | `code-reviewer` *(chạy 0 Python)* | 16 skill Matt Pocock (`skills/`) *(bỏ `teach` nếu chỉ dùng trong repo dự án)* | Đủ 5 steering + `banking-guardrails.json` + `kiroignore.sample` | **Không (0 Python)** |
| **QA** *(đề xuất)* | `qa-designer` | Tập tối giản chốt sau khảo sát [`qa-designer.md`](./qa-designer.md) | `banking-security.md`, `glossary-pointer.md`, `testing-seams.md` | Theo kết quả khảo sát |
| **Release / Ops** | `release-cab` | `pr` (và `retro` nếu cần Postmortem) | `banking-security.md`, `db-migration-safety.md`, `kiroignore.sample` | **Không (0 Python)** |

---

## 7. Tiêu chí quyết định sau khảo sát thực tế

- **Triển khai `agents/ba-analyst.md` + đưa `bmad-agent-analyst` vào `skill-packs/ba/` (hoặc `upstream/`)** nếu BA dùng Kiro trực tiếp để hoàn thiện ý tưởng và soạn BRD theo chuẩn cố định (có thể tuỳ biến lại `template-brd.md` qua cơ chế override của BMAD theo đúng form công ty).
- **Chuyển sang quy trình PO/TL dùng `bmad-planner` tiếp nhận BRD ngoài** nếu đội BA chưa làm việc trên Kiro/Git; khi đó `bmad-distill` + `domain-modeling` + `to-questionnaire` ở phía `bmad-planner` đóng vai trò lớp chuyển đổi BRD thô sang chuẩn EARS.
