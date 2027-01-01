# Kiến trúc & Cơ chế `knowledgeBase` của Custom Agent `bmad-planner`

Tài liệu thiết kế chi tiết cho Kiro Custom Agent **`.kiro/agents/bmad-planner.md`** — dùng khi muốn **tách hẳn nhóm skill BMAD** ra khỏi `.kiro/skills/` trên cùng một repo code, giữ vùng làm việc của DEV hoàn toàn sạch và gắn `knowledgeBase` cục bộ cho pha phân tích/kiến trúc.

- **Trạng thái:** Đã triển khai từ **`v0.3`** — file cấu hình thật tại [`agents/bmad-planner.md`](../agents/bmad-planner.md) và gói skill cô lập tại [`skill-packs/upstream/`](../skill-packs/upstream/) (12 thư mục: 8 skill + 4 nền BMAD).
- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [`kiro-custom-agents.md`](./kiro-custom-agents.md) · [sổ tay `playbooks.md`](./playbooks.md) · [ví dụ giả lập `02-bmad-planner-example.md`](../examples/02-bmad-planner-example.md) · [tổng quan `kiro-integration/README.md`](../README.md).

---

## 1. Kiến trúc cô lập 2 vùng trên cùng 1 repo

```mermaid
flowchart TB
    subgraph UP["Vùng Thượng nguồn — Custom Agent: bmad-planner (.kiro/agents/bmad-planner.md)"]
        KB["Knowledge Bases (on-demand local index)\n./docs · ./contracts · tài liệu nội bộ sạch"]
        SK_UP["Skill BMAD cô lập\n.kiro/skill-packs/upstream/\n(8 skill gồm bmad-forge-idea + 4 nền)"]
        PLANNER["bmad-planner\nTools: read, write, shell\nfs_write CHỈ: _bmad-output/, GLOSSARY.md, docs/adr/, to-questionnaire-*.md\nKHÔNG sửa src/ và KHÔNG ghi .kiro/specs/"]
        KB --> PLANNER
        SK_UP --> PLANNER
    end

    subgraph OUT["Artifact bàn giao (Input chỉ đọc cho pha thực thi)"]
        ART["story-slug.md (EARS + INV-N)\narch-spine / solution-design / ADR\nGLOSSARY.md"]
    end

    subgraph EXEC["Vùng Thực thi — Built-in Agents: Spec / Bug Fix / Default"]
        SK_DEV["Skill DEV gọn nhẹ\n.kiro/skills/\n(chỉ 10 skill Matt Pocock — 0 Python)"]
        SPEC["Kiro Built-in Spec / Bug Fix Agent\n.kiro/specs/slug/\n(Requirements → Analyze → Design + PBT → Tasks Wave)"]
        CODE["Mã nguồn src/ & Test\n+ /code-review (#spec) + /pr"]
        SK_DEV --> SPEC
        SPEC --> CODE
    end

    PLANNER --> ART
    ART -->|"Handoff: Agent Picker → Spec\nhoặc /agent swap spec"| SPEC
```

**Ba lợi ích chính so với để chung 22 thư mục trong `.kiro/skills/`:**

1. **Cách ly nhiễu cho DEV:** `Spec`, `Bug Fix` và `Default` agent **chỉ nạp 10 skill Matt Pocock** trong `.kiro/skills/` (0 Python, không bị các skill BMAD chiếm ngữ cảnh hay tự kích hoạt nhầm).
2. **Khoá quyền ghi ở tầng hệ thống (`permissions.rules`):** `bmad-planner` không được phép sửa `src/**` hay viết tay vào `.kiro/specs/**`, ép buộc mọi luồng thực thi phải đi qua **Kiro Built-in `Spec` Agent**.
3. **Cô lập tải `knowledgeBase`:** chỉ `bmad-planner` gánh phần chỉ mục tài liệu BRD/ADR/OpenAPI lớn, giữ phiên code của DEV luôn gọn.

---

## 2. Luồng hoạt động & cầu nối `story-<slug>.md` → `.kiro/specs/<slug>/requirements.md`

```mermaid
sequenceDiagram
    actor U as Techlead / PO / Dev
    participant BP as bmad-planner (Custom Agent)
    participant KB as Kiro Local KnowledgeBase
    participant SP as Kiro Built-in Spec Agent

    U->>BP: 1. Chuyển sang bmad-planner (IDE Agent Picker / CLI: /agent swap bmad-planner)
    Note over BP,KB: Nạp AGENTS.md, GLOSSARY.md, skill://upstream/* và đồng bộ chỉ mục KB
    U->>BP: 2. Đưa BRD / CR hoặc bài toán kiến trúc
    BP->>KB: 3. Truy vấn on-demand (ADR cũ, OpenAPI, quy định nghiệp vụ liên quan)
    KB-->>BP: Trả về các đoạn khớp nhất (không nhồi cả thư mục docs/)
    BP->>BP: 4. Chạy bmad-forge-idea / distill / deep-recon / party-mode / John / Winston / Sofia
    BP-->>U: 5. Xuất _bmad-output/ (story-slug.md EARS + INV-N, design doc) và GLOSSARY.md
    BP-->>U: 6. Dừng lại (không sửa src/ hay .kiro/specs/) và xuất khối Handoff
    U->>SP: 7. Chuyển sang Spec Agent (IDE: Build with spec / CLI: /agent swap spec) + dán Handoff
    SP->>SP: 8. Tạo .kiro/specs/slug/requirements.md (từ story-slug.md) → Analyze → Design + PBT → Tasks Wave
```

### Trả lời câu hỏi 1: `story-<slug>.md` có phải input cho `Spec` Agent tạo `requirements.md` không?

**Đúng.** Đây chính là cầu nối cốt lõi giữa BMAD và Kiro:

| Chế độ Kiro `Spec` Agent | Input bàn giao từ `bmad-planner` | Cách Kiro sinh file trong `.kiro/specs/<slug>/` |
|---|---|---|
| **`Requirements-First`** *(nghiệp vụ dẫn đường)* | `#story-<slug>.md` (EARS + `INV-N`) + `#GLOSSARY.md` | Chuyển gần như **1-1** sang `.kiro/specs/<slug>/requirements.md` (vì cả Sofia lẫn Kiro đều dùng chuẩn **EARS**), sau đó chạy **`Analyze Requirements`** bắt mâu thuẫn chéo và sinh **Correctness PBT** từ chính `INV-N`. |
| **`Design-First`** *(NFR / kiến trúc dẫn đường)* | `#solution-design` / `#arch-spine` / `#api-design` / ADR + `#story-<slug>.md` | Nạp tài liệu kiến trúc của Winston vào `.kiro/specs/<slug>/design.md` trước, sau đó Kiro sinh ngược `requirements.md` khả thi theo ràng buộc và đối chiếu lại với `story-<slug>.md`. |

*(Lưu ý: `bmad-planner` không bao giờ tự tạo file trong `.kiro/specs/<slug>/` — việc tạo và quản lý bộ 3 file `requirements.md` / `design.md` / `tasks.md` thuộc hoàn toàn về Kiro Built-in `Spec` Agent.)*

---

## 3. Trả lời câu hỏi 2: Dùng `bmad-party-mode`, `bmad-forge-idea` khi đã cô lập vào `skill-packs/upstream/`

Khi cô lập các skill BMAD vào `.kiro/skill-packs/upstream/`, chúng sẽ **ẩn** khỏi `Default`, `Spec` và `Bug Fix` agent, nhưng **vẫn gọi bình thường bên trong `bmad-planner`**:

1. **Chuyển sang `bmad-planner`:**
   - **IDE:** `Agent Picker → bmad-planner`
   - **CLI:** `/agent swap bmad-planner` (hoặc `kiro-cli chat --agent bmad-planner`)
2. **Gọi thẳng skill cần dùng:** gõ `/bmad-party-mode` hoặc `/bmad-forge-idea` (đã có sẵn trong [`skill-packs/upstream/`](../skill-packs/upstream/)).
3. **Mở rộng không gây nhiễu DEV:** vì `bmad-planner.md` nạp bằng wildcard `skill://.kiro/skill-packs/upstream/*/SKILL.md`, nếu sau này cần bổ sung thêm skill BMAD thượng nguồn nào, chỉ cần chép vào `.kiro/skill-packs/upstream/` (và cập nhật `bmod.toml`) — DEV ở `.kiro/skills/` hoàn toàn không bị ảnh hưởng.

### Phân biệt 3 công cụ phản biện (tránh dùng lẫn)

| Công cụ | Vị trí | Khi nào dùng |
|---|---|---|
| `grilling` | `.kiro/skills/` *(DEV + `bmad-planner` đều thấy)* | Phỏng vấn 1-1 nhanh theo vòng frontier để chốt quyết định trước khi mở Kiro `Spec`. |
| `bmad-forge-idea` | `.kiro/skill-packs/upstream/` *(chỉ `bmad-planner`)* | Stress-test một ý tưởng còn non (`HARDENED` / `KILLED` / `CLARIFIED`) trước khi quyết định đầu tư làm hay bỏ. |
| `bmad-party-mode` | `.kiro/skill-packs/upstream/` *(chỉ `bmad-planner`)* | Hội đồng đa góc nhìn (Risk, Core Banking/DBA, Ops đối soát, QA) tranh luận các CR/quyết định rủi ro cao. |

---

## 4. Cơ chế gắn `knowledgeBase` trong Kiro

### 4.1. Khác biệt giữa `file://` và `type: knowledgeBase`

| Cách gắn | Cơ chế hoạt động | Tốn ngân sách context `always` (40k / 100k)? | Phù hợp cho |
|---|---|---|---|
| `file://GLOSSARY.md` | Nhồi **nguyên toàn bộ file** vào ngữ cảnh ngay từ lượt 1 | **Có** | File nhỏ, luôn cần (`AGENTS.md`, `GLOSSARY.md`, `banking-security.md`) |
| `type: knowledgeBase` | Đánh **chỉ mục cục bộ trên máy** (lưu trong app data của Kiro); agent chỉ **tìm kiếm on-demand** khi cần | **Không** (chỉ trả đoạn khớp) | Thư mục lớn: hàng chục/trăm file BRD, ADR, OpenAPI, hướng dẫn kiến trúc |

### 4.2. Cấu hình mẫu `.kiro/agents/bmad-planner.md`

```yaml
---
name: bmad-planner
description: Upstream banking discovery, BRD distillation, architecture design, and EARS story shaping (no code edits; hands off to Kiro Built-in Spec Agent).
tools: ["read", "write", "shell"]
resources:
  # 1. File nhỏ luôn nạp thẳng vào ngữ cảnh
  - file://AGENTS.md
  - file://GLOSSARY.md
  - file://.kiro/steering/banking-security.md

  # 2. Gói skill BMAD cô lập ngoài .kiro/skills/
  - skill://.kiro/skill-packs/upstream/*/SKILL.md

  # 3. Knowledge Base 1: tài liệu kỹ thuật, BRD, ADR trong repo
  - type: knowledgeBase
    source: file://./docs
    name: ServiceDocs
    description: Internal BRDs, ADRs, architecture guides, and design notes for this service
    indexType: fast
    autoUpdate: true

  # 4. Knowledge Base 2 (tuỳ chọn): hợp đồng API / schema tích hợp
  - type: knowledgeBase
    source: file://./contracts
    name: ApiContracts
    description: OpenAPI, Protobuf, and JSON schemas for internal and core banking integrations
    indexType: fast
    autoUpdate: true

permissions:
  rules:
    - capability: shell
      match: ["uv run *", "git status*", "git diff*", "git log*"]
      effect: allow
    - capability: fs_write
      match: ["_bmad-output/**", "GLOSSARY.md", "docs/adr/**", "to-questionnaire-*.md"]
      effect: allow
welcomeMessage: "Đã sẵn sàng cho pha thượng nguồn (distill, deep-recon, party-mode, architecture, EARS stories). Không sửa src/ hay .kiro/specs/ — xong sẽ xuất khối Handoff sang Kiro Built-in Spec Agent."
---

Bạn là trợ lý thượng nguồn cho vai PM/PO/Techlead ngân hàng.
Chỉ tạo/cập nhật tài liệu phân tích, kiến trúc và story EARS để bàn giao sang Kiro Built-in Spec Agent.
Không viết/sửa mã nguồn ứng dụng và không tự viết tay `.kiro/specs/`.
Khi xong artifact bàn giao: gọi trực tiếp Built-in `Spec` Agent nếu harness hỗ trợ; nếu không, xuất khối Handoff rõ Agent đích, cách chuyển (IDE: `Agent Picker → Spec` / `Build with spec`; CLI: `/agent swap spec` / `kiro-cli chat --mode spec`) và prompt dán vào tham chiếu `#story-<slug>.md` / `#<design-doc>` / `#GLOSSARY.md`.
```

*(Lưu ý: không thêm rule chặn `web_search` / `web_fetch` vì allow-list mạng doanh nghiệp đã kiểm soát sẵn danh sách URL.)*

### 4.3. Quản lý nhanh trên Kiro CLI (`/knowledge`)

Ngoài khai báo tĩnh trong file agent, có thể thao tác trực tiếp trên CLI:

```text
/knowledge add --name ServiceDocs --path ./docs --include "**/*.md" --exclude "**/archive/**" --index-type Fast
/knowledge show
/knowledge update ./docs
/knowledge clear
```

Có thể tinh chỉnh giới hạn qua `kiro-cli settings`: `knowledge.maxFiles`, `knowledge.chunkSize`, `knowledge.chunkOverlap`, `knowledge.indexType`.

### 4.4. Chọn `indexType: fast` hay `indexType: best` trong môi trường ngân hàng

| Tiêu chí | `indexType: fast` *(BM25 — Lexical)* | `indexType: best` *(Semantic — Vector)* |
|---|---|---|
| Cách tìm | Khớp từ khoá chính xác (mã lỗi, tên trường API, `INV-N`, `AD-n`, tên bảng DB, thuật ngữ chuẩn) | Tìm theo ngữ nghĩa (hỏi ý niệm dù không trùng đúng từ khoá) |
| Tương thích allow-list mạng | **100% cục bộ, không tải thêm model nào** | Lần đầu chạy tự tải model embedding cục bộ (`all-minilm-l6-v2`) → **dễ bị allow-list chặn** trừ khi có cache hoặc trỏ Ollama nội bộ |
| Tốc độ & tài nguyên | Rất nhanh, ít RAM/CPU | Chậm hơn lúc đánh chỉ mục, tốn CPU/RAM hơn |
| Khuyến nghị mặc định | **Dùng `fast` làm mặc định** | Chỉ bật `best` sau khi xác nhận môi trường tải được model hoặc đã nối Ollama nội bộ |

---

## 5. Lưu ý kỹ thuật & checklist trước khi tách vật lý `skills/`

1. **Đã cập nhật `config_utils.py`:** [`skill-packs/upstream/bmad/scripts/config_utils.py`](../skill-packs/upstream/bmad/scripts/config_utils.py) đã được sửa để tự quét cả `.kiro/skill-packs/upstream` và `.kiro/skills` mà không cần truyền `--root`.
2. **Kế thừa mặc định của Custom Agent:** mặc định `bmad-planner` vẫn kế thừa `.kiro/skills/` — điều này **có lợi** vì ở pha thượng nguồn vẫn gọi được `grilling`, `domain-modeling`, `to-questionnaire`. *(Chỉ khi muốn tắt hẳn mới chạy `kiro-cli settings --workspace chat.disableInheritingDefaultResources true`.)*
3. **An toàn dữ liệu cho `knowledgeBase`:** chỉ trỏ `source` vào thư mục tài liệu sạch (`./docs`, `./contracts`, `./docs/adr`); tuyệt đối không trỏ vào log prod, bản dump DB hay file chứa PII/CIF/PAN.
4. **Cần kiểm chứng IDE vs CLI:** trên Kiro CLI V3, `type: knowledgeBase` và `/knowledge` đã rõ ràng; cần kiểm chứng thực địa trên phiên bản Kiro IDE tại máy làm việc xem IDE đã đọc và tự sync `knowledgeBase` từ `.kiro/agents/bmad-planner.md` chưa.
