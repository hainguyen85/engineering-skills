# Kết hợp Kiro (Spec-Driven chủ đạo) với BMAD v7.3 và Matt Pocock trong môi trường Ngân hàng

Tài liệu này mô tả kiến trúc tích hợp tinh gọn và kế hoạch triển khai thực tế khi dùng **Kiro (Spec-Driven Development làm trục chính)** kết hợp với **[BMAD Method v7.3.0](../../bmad-method/docs/bmad-method.md)** (cho **PM / PO / Techlead**) và **[bộ skill Matt Pocock](../../matt-pocock/docs/matt-pocock-skills.md)** (cho **DEV**) trong môi trường làm việc hàng ngày ở **ngân hàng**.

**Phiên bản:** `v0.4` (living doc — xem nhật ký tinh chỉnh và câu hỏi mở tại [`kiro-integration/README.md`](../README.md)).

**Phạm vi & mức độ kiểm chứng:**
- **Đã kiểm chứng từ nguồn gốc (primary source):** cơ chế Kiro đối chiếu từ tài liệu chính thức `https://kiro.dev/docs/` (bản 12/2026 cho Kiro IDE 1.x & Kiro CLI V3); toàn bộ **32 thư mục** (16 DEV trong [`skills/`](../skills/) + 16 BMAD cô lập trong [`skill-packs/upstream/`](../skill-packs/upstream/)) và 3 Custom Agent (`bmad-planner`, `code-reviewer`, `release-cab`) được tuyển chọn, kiểm tra script Python (40 file `.py`) và chỉnh sửa trực tiếp từ mã nguồn `.agents/skills/`.
- **Cần kiểm chứng thực địa:** hành vi tự kích hoạt skill, schema `PreToolUse` hook, `permissions.yaml`, `uv`/Python nội bộ và TLS inspection trên máy làm việc thật. Chi tiết ở [mục 6.2](#62-checklist-kiểm-chứng-thực-địa-trên-máy-ngân-hàng).
- **Quy ước:** giữ nguyên thuật ngữ kỹ thuật gốc tiếng Anh (`Feature Spec`, `Bugfix Spec`, `Requirements-First`, `Design-First`, `Analyze Requirements`, `Correctness / Property-Based Testing`, `EARS`, `Steering`, `Hooks`, `seam`, `deep module`, `mock drift`, `party mode`…); không gắn tên ngân hàng, khách hàng hay dữ liệu nội bộ cụ thể.

---

## 1. Bài toán Ngân hàng & Nguyên tắc Kiến trúc Bất biến

### 1.1. Sáu ràng buộc đặc thù trong môi trường ngân hàng

1. **Bảo mật dữ liệu & vùng mạng:** không đưa mã nguồn nội bộ, schema core banking, PII (CIF, PAN/số thẻ, số tài khoản thật) hay log giao dịch thật lên ngữ cảnh AI hoặc ra ngoài vùng mạng. Việc lọc URL ra Internet công cộng đã được **chính sách mạng doanh nghiệp (allow-list proxy/firewall)** kiểm soát ở tầng hạ tầng; cấu hình Kiro tập trung vào chặn rò rỉ file nhạy cảm và hành vi Git nguy hiểm.
2. **Tuân thủ & hồ sơ kiểm toán (*Compliance, Auditability & CAB*):** mọi thay đổi lên sản xuất cần truy vết rõ từ yêu cầu nghiệp vụ (BRD/CR) → thiết kế kỹ thuật → task thực thi → test → bằng chứng trước/sau và đánh giá rủi ro triển khai (*Merge Danger / Blast Radius / Rollback*).
3. **Hệ thống Brownfield & tích hợp phức tạp:** microservices kết hợp legacy services (đối soát T+0/T+1, hạch toán bút toán kép, thanh toán/chuyển tiền, idempotency, cut-off time), NFR khắt khe về độ trễ, nhất quán và an toàn giao dịch.
4. **Độ chính xác tuyệt đối với Regression:** sửa lỗi luồng giao dịch hoặc tính phí không được làm lệch bất kỳ hành vi hiện hữu nào ở luồng liên quan.
5. **Phối hợp đa vai trong Agile Scrum:** BA/Nghiệp vụ gửi BRD/CR dài, đôi khi mơ hồ; PM/PO/Techlead chốt phạm vi, kiến trúc và story EARS; Dev triển khai qua Kiro Specs và tự review trước MR.
6. **Kỷ luật Git:** agent không tự `git push`, `reset --hard`, `clean -f` hay `branch -D`; dev kiểm soát commit và tự tạo MR.

### 1.2. Nguyên tắc Kiến trúc Số 1: "Một Trục Spec Duy Nhất trong Repo Code"

Kiến trúc này loại bỏ hoàn toàn tình trạng 3 hệ thống spec cùng tranh quyền trong repo code (`.kiro/specs/`, `.scratch/`, `tickets.toml` thực thi):

| Tầng | Vai trò duy nhất | Công cụ chủ đạo | Đầu ra chuẩn |
|---|---|---|---|
| **Tầng 1 — Thượng nguồn** *(PM / PO / Techlead)* | Stress-test ý tưởng non, nén BRD/CR dài, điều tra codebase/tài liệu nội bộ, phản biện đa vai, chốt kiến trúc và cắt story EARS | **BMAD v7.3** cô lập qua Custom Agent `bmad-planner` (8 skill: `bmad-forge-idea`, `bmad-distill`, `bmad-deep-recon`, `bmad-party-mode`, John, Winston, Sofia, `bmad-walkthrough`) | `forge-*`, `prd`, `arch-spine` / `solution-design` / `security-review`, `story-<slug>.md` (EARS + `INV-N`) |
| **Tầng 2 — Trục Thực thi Duy nhất** *(Kiro Specs)* | Biến yêu cầu đã chốt thành thiết kế chi tiết, kiểm tra mâu thuẫn chéo, chia task chạy theo Wave, sửa bug bảo toàn hành vi và sinh test | **Kiro Built-in `Spec` / `Bug Fix` Agent** (`.kiro/specs/<slug>/`) + skill DEV hỗ trợ (`grilling`, `to-questionnaire`, `domain-modeling`, `codebase-design`, `diagnosing-bugs`, `tdd`) | `requirements.md` / `bugfix.md` → `design.md` → `tasks.md` + code & test |
| **Tầng 3 — Review, MR & Cải tiến** *(DEV / Techlead)* | Review 3 trục độc lập chỉ đọc (Standards, Spec, Security & Banking), dẫn đường đọc MR lớn, xuất bằng chứng CAB và cải tiến steering/hooks | Custom Agent **`code-reviewer`** (`code-review` + `bmad-walkthrough`) + Matt (`pr`, `retro`, `writing-for-agents`) | Báo cáo review 3 trục, MR description (*Evidence + Merge Danger*), cập nhật `.kiro/steering/` & `.kiro/hooks/` |

---

## 2. Cơ chế Gốc của Kiro (12/2026) & Các Điều chỉnh Porting Đã Áp Dụng

### 2.1. Kiro Specs (`.kiro/specs/<slug>/`)

| Cơ chế gốc | Hỗ trợ | Đặc điểm quan trọng với ngân hàng |
|---|---|---|
| **Feature Spec — `Requirements-First`** | IDE, CLI, Web, Mobile | `requirements.md` → duyệt → `design.md` → duyệt → `tasks.md`. Hợp khi yêu cầu nghiệp vụ dẫn đường. |
| **Feature Spec — `Design-First`** | IDE, CLI, Web, Mobile | `design.md` → duyệt → `requirements.md` → duyệt → `tasks.md`. Hợp với NFR khắt khe hoặc khi đã có tài liệu kiến trúc từ Winston. |
| **Quick Spec** | IDE, CLI, Web, Mobile | Sinh liền 3 file không có cổng duyệt. Không khuyến nghị cho luồng tiền tệ/tuân thủ. |
| **Chuẩn EARS + `Analyze Requirements`** | IDE, CLI *(Feature Spec)* | Mẫu `WHEN [điều kiện] THE SYSTEM SHALL [hành vi]`. `Analyze Requirements` rà mâu thuẫn chéo, mơ hồ, giả định ngầm và thiếu edge case (failure modes, concurrency). Không chạy trên Bugfix Spec. |
| **Correctness (`Property-Based Testing` / PBT)** | IDE *(CLI/Web chưa hỗ trợ)* | Trích *invariants* từ `requirements.md` ở pha Design rồi sinh hàng trăm/nghìn input kiểm chứng khi chạy task — rất mạnh cho cân bằng bút toán, làm tròn tiền tệ, idempotency. |
| **Bugfix Spec** | IDE, CLI, Web, Mobile | Tách 3 khối EARS: *Current Behavior (Defect)*, *Expected Behavior (`SHALL`)*, và **`Unchanged Behavior (SHALL CONTINUE TO)`**. |
| **Wave Execution & `#spec:<slug>`** | IDE, CLI, Web, Mobile | Chạy song song các task độc lập theo Wave; tham chiếu toàn bộ 3 file spec trong chat qua **`#spec:<slug>`**. |

#### Giao thức gọi & bàn giao sang Kiro Built-in `Spec` / `Bug Fix` Agent

Một lỗi phổ biến là để `Default` agent hoặc skill BMAD **tự viết tay** các file `.kiro/specs/<slug>/{requirements,bugfix,design,tasks}.md` rồi tự code luôn. Làm vậy sẽ **bỏ qua toàn bộ cơ chế gốc của Kiro** (cổng duyệt từng pha, `Analyze Requirements`, Correctness PBT và Wave execution).

Quy tắc bắt buộc (đã ghi vào [`steering/kiro-spec-backbone.md`](../steering/kiro-spec-backbone.md), `bmad-agent-pm`, `bmad-agent-architect`, `bmad-agent-po` và `bmad-rules.sample.toml`):

1. **Ưu tiên 1 — gọi trực tiếp (nếu harness hỗ trợ):** nếu phiên Kiro hiện tại cung cấp công cụ chuyển/gọi trực tiếp Built-in `Spec` hoặc `Bug Fix` agent (ví dụ `invoke_sub_agent` với quyền phù hợp), gọi thẳng kèm đường dẫn tài liệu đầu vào.
2. **Ưu tiên 2 — handoff tường minh (khi cần chuyển primary agent tương tác):** dừng trước khi sửa code hoặc ghi `.kiro/specs/`, xuất khối **Handoff** gồm:
   - **Agent đích:** `Spec` (`Requirements-First` hoặc `Design-First`) hoặc `Bug Fix`.
   - **Cách chuyển:** trên **IDE** dùng **Agent Picker → `Spec` / `Bug Fix`** hoặc nút **"Build with spec"**; trên **CLI** dùng `/agent swap spec`, `/agent swap bug-fix` hoặc khởi động `kiro-cli chat --mode spec`.
   - **Prompt dán vào:** tham chiếu thẳng file thượng nguồn (`#story-<slug>.md`, `#<design-doc>`, `#GLOSSARY.md`).

### 2.2. Đường dẫn Skill & Bản Vá Chỉ Dùng Kiro trong `config_utils.py`

Trên bản gốc BMAD v7.3 (`.agents/skills/bmad/scripts/config_utils.py`), mảng `DEFAULT_SKILL_ROOT_CANDIDATES` và `HOME_SKILL_ROOT_CANDIDATES` liệt kê `.agents/skills`, `.claude/skills`, `.cursor/skills`… nhưng **không có `.kiro/skills`**.

Từ **`v0.3`**, toàn bộ BMAD đã được cô lập sang [`kiro-integration/skill-packs/upstream/`](../skill-packs/upstream/) (dùng qua Custom Agent [`agents/bmad-planner.md`](../agents/bmad-planner.md)), và [`config_utils.py`](../skill-packs/upstream/bmad/scripts/config_utils.py) **đã sửa trực tiếp** để chỉ tìm hai đường dẫn Kiro:

```python
DEFAULT_SKILL_ROOT_CANDIDATES = (
    ".kiro/skill-packs/upstream",
    ".kiro/skills",
)
HOME_SKILL_ROOT_CANDIDATES = (
    ".kiro/skill-packs/upstream",
    ".kiro/skills",
)
```

Nhờ vậy, trên máy làm việc không cần cài `npx`, không cần symlink giữa `.agents/skills` và `.kiro/skills`, và không cần truyền thủ công `--root .kiro/skills` khi chạy `/bmad setup`. *(Lưu ý: mã nguồn gốc ở `.agents/skills/` vẫn được giữ nguyên để tra cứu.)*

### 2.3. Kiro Bỏ qua `disable-model-invocation: true` — Các Chỉnh Sửa Chống Hijack

Kiro chỉ đọc 5 trường YAML frontmatter (`name`, `description`, `license`, `compatibility`, `metadata`) và **bỏ qua `disable-model-invocation: true`**. Để tránh skill ngoài cướp luồng của Kiro Specs, bản `kiro-integration/skills/` đã được chỉnh sẵn:

- **Loại bỏ hoàn toàn** các skill trùng Kiro Specs (`to-spec`, `to-tickets`, `implement`, `implement-spec`, `bmad-agent-dev`, `bmad-build`, `bmad-build-auto`…).
- **Siết `description` của `bmad-agent-po` (Sofia):** bỏ trigger chung chung `"create a spec"`, `"make a ticket"` để không chen vào Kiro Specs; chỉ bật khi gọi rõ Sofia / cắt story EARS / `REPLAN`.
- **Xoá `disable-model-invocation: true`** và siết `description` dạng *"Only use when explicitly asked…"* ở `to-questionnaire` và `retro`.
- **Cập nhật tham chiếu chéo:** `bmad-agent-pm`, `bmad-agent-architect`, `bmad-agent-po` đều bắt buộc bàn giao sang **Kiro Built-in `Spec` Agent** (gọi trực tiếp nếu harness hỗ trợ, hoặc xuất khối handoff IDE/CLI — không tự viết tay `.kiro/specs/`); `code-review` đặt `#spec:<slug>` / `.kiro/specs/<slug>/` làm nguồn Spec số 1 (bỏ nhắc `/setup-matt-pocock-skills`); `tdd` giữ liên kết tới **`codebase-design`** và bổ sung `.kiro/steering/testing-seams.md`.

### 2.4. Steering Phân Tầng & Ngưỡng Ngữ Cảnh (`40k / 100k`)

Kiro nạp `AGENTS.md` và các file `inclusion: always` ở mọi lượt chat, với ngưỡng cảnh báo cứng: **40.000 ký tự/file** và **100.000 ký tự tổng `always`**. Bộ steering sẵn có ở [`kiro-integration/steering/`](../steering/) giữ phần `always` cực mỏng (vài nghìn ký tự):

- `kiro-spec-backbone.md` (`always`) — khoá Kiro Built-in `Spec` / `Bug Fix` Agent làm trục thực thi duy nhất, giao thức gọi/handoff, ranh giới vai trò và con trỏ tới `codebase-design`.
- `banking-security.md` (`always`) — ẩn PII/CIF/PAN, bất biến tài chính, kỷ luật Git.
- `glossary-pointer.md` (`auto`) — nạp `GLOSSARY.md` và `docs/adr/` khi bàn nghiệp vụ.
- `testing-seams.md` (`fileMatch`) — chỉ nạp khi đụng file test (seam, chống `mock drift`, PBT).
- `db-migration-safety.md` (`fileMatch`) — chỉ nạp khi đụng file SQL/Liquibase/Flyway/migration (*expand-and-contract*, an toàn khoá bảng T+0, phân loại `one-way`/`two-way`, cấm mất dữ liệu tài chính khi rollback).

---

## 3. Tuyển Chọn Tinh Gọn: Đánh Giá Trùng Lặp & Gói 28 Skill Cốt Lõi

Ở bản `v0.1`, giữ lại 47 skill khiến người dùng choáng ngợp và khó nhớ khi nào dùng skill nào. Bản `v0.4` giải quyết cân bằng giữa **đủ năng lực** và **dễ nhớ**: **(1) trùng tính năng chính chỉ chọn đúng 1**, và **(2) cô lập 16 thư mục BMAD thượng nguồn vào Custom Agent `bmad-planner`** để DEV chỉ thấy 16 skill thuần Markdown.

### 3.1. Đánh giá so sánh 5 cặp skill trùng tính năng (chỉ chọn 1)

| Tính năng trùng | BMAD v7.3 | Matt Pocock | Đánh giá khi lấy Kiro Specs làm trục chính | Quyết định |
|---|---|---|---|---|
| **Code Review** | `bmad-code-review` (3 mức `low/medium/high`, tạo Git worktree tạm review PR, audit cả service; cần `uv` + `render_skill.py` + `stage_review.py` + `_bmad/`) | `code-review` (2 sub-agent song song **Standards** + 12 Fowler smells vs **Spec**, truyền `#spec:<slug>`, phủ cả code chưa commit; **0 Python/`uv`**) | Gắn mượt nhất với `#spec:<slug>` và nhu cầu tự review hàng ngày của DEV là `code-review` (nhẹ, không cần `_bmad/`). *(Bỏ `bmad-code-review` và `bmad-review` để không trùng.)* | **`code-review` (Matt)** |
| **Retrospective** | `bmad-retrospective` (5 lens + nghiệm thu `tickets.toml` epic; cần `uv` + `render_skill.py`) | `retro` (7 trục cải tiến môi trường agent: checks, standards, `AGENTS.md`, steering; **0 Python/`uv`**) | Khi Kiro Specs thay `tickets.toml` làm trục thực thi, phần nghiệm thu epic của BMAD không còn cần thiết. `retro` nhẹ hơn và cùng mục tiêu cải tiến steering/hooks. | **`retro` (Matt)** |
| **Quản trị `AGENTS.md` / Steering** | `bmad-project-context` (`setup/adopt/refresh/record/audit` có ledger chống xoá nhầm rule; cần `_bmad/` + `uv`) | `writing-for-agents` (nguyên tắc viết `AGENTS.md`, `.kiro/steering/`, skill gọn; **0 Python/`uv`**, được `retro` gọi ở bước 1) | Đi cặp trực tiếp với `retro`, 0 Python, áp dụng trực tiếp cho cả `.kiro/steering/` lẫn `AGENTS.md`. | **`writing-for-agents` (Matt)** |
| **Điều tra / Nghiên cứu** | `bmad-deep-recon` (codebase, Git history, PDF/CSV/SQLite nội bộ, sổ bằng chứng `claims.md`) | `research` (12 dòng, 0 Python, background agent tra primary sources lưu 1 file Markdown) | Bổ trợ theo nhu cầu: `research` siêu nhẹ cho DEV tra cứu nhanh không cần `uv`; `bmad-deep-recon` (cô lập trong `bmad-planner`) cho điều tra sâu codebase/Git/PDF/CSV/SQLite có `claims.md`. | **`research` (DEV 0 Python)** + **`bmad-deep-recon` (`bmad-planner`)** |
| **Phản biện & làm rõ yêu cầu** | `bmad-forge-idea` (stress-test ý tưởng non → `HARDENED` / `KILLED` / `CLARIFIED`), `bmad-party-mode` (hội đồng đa vai: Risk, Core Banking, Ops, QA), `AE` | `grilling` (phỏng vấn 1-1 theo vòng frontier, 0 Python) | Ba pha khác nhau rõ ràng: `bmad-forge-idea` (trước PRD, cô lập trong `bmad-planner`), `bmad-party-mode` (CR rủi ro cao, cô lập trong `bmad-planner`), `grilling` (DEV 1-1 trước Spec). Cắt bỏ `brainstorming`, `advanced-elicitation`. | **`grilling` (DEV)** + **`bmad-forge-idea` & `bmad-party-mode` (`bmad-planner`)** |

### 3.2. Gói lõi **28 skill dùng trực tiếp** (+ 4 thành phần nền BMAD = 32 thư mục)

#### A. Nhóm DEV — 16 skill Matt Pocock *(thuần Markdown, 0 Python / 0 `uv`)*

| Skill | Dùng khi nào cùng Kiro Specs |
|---|---|
| `grilling` | Phỏng vấn theo vòng frontier để bóc hết điểm mơ hồ trước khi mở Kiro `Feature Spec` |
| `to-questionnaire` | Gom các câu `PENDING` thành bảng hỏi phi kỹ thuật gửi BA / Risk / DBA |
| `domain-modeling` | Xây và giữ `GLOSSARY.md` chuẩn thuật ngữ ngân hàng + `docs/adr/` |
| `codebase-design` | **Skill core độc lập ngôn ngữ & kiến trúc**: từ vựng *deep module*, *interface*, *seam*, *adapter*, *leverage*, *locality*, kèm `DEEPENING.md` và `DESIGN-IT-TWICE.md` (được `tdd` gọi trực tiếp khi định hình interface) |
| `improve-codebase-architecture` | Quét *hot spot* theo `git log`, xuất **báo cáo HTML 100% offline** (inline CSS/SVG, không CDN ngoài) tìm cơ hội deepening và grill chọn lát cắt refactor trước Kiro `Design-First` Spec |
| `diagnosing-bugs` | Dựng feedback loop đỏ tất định + 3–5 giả thuyết bác bỏ được **trước** khi mở Kiro `Bugfix Spec` |
| `tdd` | Giữ kỷ luật seam và chống 4 anti-pattern (đặc biệt `mock drift`) khi Kiro chạy `tasks.md` |
| `code-review` | Review song song 2 trục **Standards** + **Spec** (truyền `#spec:<slug>`), phủ cả code chưa commit |
| `pr` | Sinh mô tả MR gồm *Summary*, *Evidence trước/sau*, *Merge Danger (blast radius, door)* làm đầu vào CAB |
| `retro` | Cải tiến môi trường agent (checks, hooks, `CODING_STANDARDS.md`, `.kiro/steering/`) sau phiên làm việc |
| `writing-for-agents` | Giữ `AGENTS.md` và `.kiro/steering/*.md` tinh gọn, đi cặp cùng `retro` |
| `handoff` | Nén phiên chat dài đang làm dở thành tài liệu bàn giao sang phiên mới / đồng nghiệp (lưu thư mục temp OS, tự ẩn secret/PII) |
| `research` | Tra cứu nhanh *primary sources* bằng background agent và ghi thành 1 file Markdown (0 Python; điều tra sâu codebase/Git/PDF thì dùng `bmad-deep-recon`) |
| `perfect-docs` | Chuẩn thiết kế & kiểm tra CI cho **docs site thư viện / platform / Design System nội bộ** nhiều team dùng chung (*Quick starts, Learn, Guides, Reference*) |
| `prototype` | Dựng nhanh bản thử throwaway (`UI.md` hoặc `LOGIC.md`) trên dữ liệu giả lập để kiểm chứng giao diện hoặc logic — **BA cũng có thể dùng xem trước trước khi chốt BRD/CR** |
| `teach` | Học công nghệ/nghiệp vụ mới qua nhiều phiên bài học HTML tương tác *(nên chạy trong thư mục học tập cá nhân, không đưa PII/nội bộ)* |

#### B. Nhóm PM / PO / Techlead / BA — 12 skill BMAD v7.3 *(cô lập trong `skill-packs/upstream/`, dùng qua `bmad-planner`; cần Python ≥ 3.11 + `pyyaml`/`jinja2` hoặc `uv`)*

| Skill | Dùng khi nào cùng Kiro Specs |
|---|---|
| `bmad-forge-idea` | Stress-test ý tưởng/đề xuất còn non (`"attack this"` / `"defend this"`) → `HARDENED` / `KILLED` / `CLARIFIED` trước khi viết PRD/BRD |
| `bmad-distill` | Nén BRD / biên bản họp / email dài thành ghi chú có trích đoạn gốc |
| `bmad-shard-pro` | Tách **không mất dữ liệu** tài liệu BRD/thông tư/đặc tả quá dài thành mảnh nhỏ có mục lục để agent đọc chuẩn (bổ trợ `bmad-distill`) |
| `bmad-deep-recon` | Điều tra codebase, lịch sử Git và tài liệu nội bộ (PDF/CSV/SQLite) có sổ bằng chứng `claims.md` |
| `bmad-party-mode` | Phản biện đa vai (*"Hội đồng Ngân hàng"*: Risk, Core Banking/DBA, Ops đối soát, QA) |
| `bmad-advanced-elicitation` | Gõ `AE` (`AE direct`, `AE 3`) phản biện siêu nhanh ngay trong cùng phiên mà không cần mở cả buổi `bmad-party-mode` |
| `bmad-customize` | Tuỳ biến override persona, rule và **áp mẫu BRD/CR chuẩn của công ty** vào `_bmad/custom/` không sửa mã nguồn gốc |
| `bmad-agent-analyst` *(Mary)* | Phân tích nghiệp vụ, viết BRD / Brief / Business Case — đóng gói sẵn để dựng `agents/ba-analyst.md` sau khảo sát BA |
| `bmad-agent-pm` *(John)* | Viết/soát PRD, scope nghiệp vụ, epic requirements |
| `bmad-agent-architect` *(Winston)* | Chốt `arch-spine`, `solution-design`, `api-design`, `security-review`, `migration-plan` → nạp vào Kiro `Design-First` Spec |
| `bmad-agent-po` *(Sofia)* | Cắt Epic thành `story-<slug>.md` chuẩn EARS + `INV-N` → nạp vào Kiro `Requirements-First` Spec, và `REPLAN` khi đổi scope |
| `bmad-walkthrough` | Dẫn đường reviewer đọc một MR lớn hoặc module legacy phức tạp |

#### C. Thành phần nền BMAD — 4 thư mục *(chạy ngầm, người dùng không cần nhớ)*

- `bmad`: router `/bmad setup`, `status` và thư viện script chung (`config_utils.py` đã vá tự quét `.kiro/skill-packs/upstream` và `.kiro/skills`).
- `bmad-facilitate`: engine tạo/cập nhật tài liệu cho Mary, John và Winston.
- `bmod-core-tools`, `bmod-method`: bản ghi module (`bmod.toml`, `routing.toml`, `roster.toml`, 35 `doc-templates/`, `tickets.py`). Cả hai `bmod.toml` đã được cập nhật khớp đúng 12 skill BMAD được chọn.

### 3.3. Tóm tắt 32 skill đã loại khỏi gói Kiro

| Nhóm lý do | Nguồn | Số lượng | Skill tiêu biểu & cách thay thế |
|---|---|---|---|
| Trùng Kiro Specs / task execution / deprecated | Matt (8) + BMAD (3) | 11 | `to-spec`, `to-tickets`, `implement`, `implement-spec`, `grill-with-docs`, `grill-me`, `ask-matt`, `setup-matt-pocock-skills`, `bmad-agent-dev`, `bmad-build`, `bmad-build-auto` → **thay bằng Kiro Built-in `Spec` / `Bug Fix` Agent** |
| Trùng tính năng với skill đã chọn ở mục 3.1 | BMAD (4) | 4 | `bmad-code-review`, `bmad-review`, `bmad-retrospective`, `bmad-project-context` → **đã chọn 1 duy nhất** |
| Ít dùng / đặc thù công cụ khác / không hợp bối cảnh | Matt (15) + BMAD (2) | 17 | `wizard`, `wait-what`, `wayfinder`, `writing-fragments`, `writing-shape`, `writing-beats`, `software-factory`, `claude-handoff`, `git-guardrails-claude-code`, `ea` *(gọi `to-spec`/`to-tickets`/`implement-spec`)*, `scaffold-exercises`, `migrate-to-shoehorn`, `setup-ts-deep-modules`, `loop-me`, `triage`, `bmad-agent-ux-designer`, `bmad-brainstorming` |

> **Kiểm đếm:** `16 (DEV) + 12 (PM/PO/TL/BA) + 4 (nền BMAD) + 32 (loại bỏ) = 64 skill`.

---

## 4. Kiến trúc Tích hợp 3 Tầng ("Cầu nối EARS") & 6 Playbook Tinh Gọn

### 4.1. Sơ đồ Luồng Tổng thể

```mermaid
flowchart TD
    subgraph L1["Tầng 1: bmad-planner (BMAD v7.3 cô lập)"]
        IN["Ý tưởng / BRD / CR / Biên bản"] --> FORGE["bmad-forge-idea<br/>(HARDENED / KILLED / CLARIFIED)"]
        FORGE --> DIST["bmad-distill"]
        DIST --> PM["bmad-party-mode<br/>(Hội đồng Ngân hàng)"]
        PM --> ART["John (PRD) + Winston (arch-spine / security)<br/>+ Sofia (story-slug.md EARS + INV-N)"]
        RECON["bmad-deep-recon<br/>(codebase / Git / docs nội bộ)"] --> ART
    end

    subgraph BRIDGE["Cầu nối EARS"]
        HO["story-slug.md (EARS + INV-N)<br/>+ AD-n / GLOSSARY.md"]
    end

    subgraph L2["Tầng 2: Kiro Specs (Trục thực thi duy nhất)"]
        GR["/grilling + /domain-modeling<br/>(+ /to-questionnaire → PENDING)"] --> SPEC["Kiro Feature Spec<br/>(Requirements-First / Design-First)"]
        HO --> SPEC
        SPEC --> ANA["Analyze Requirements"]
        ANA --> DES["design.md + Correctness (PBT)"]
        DES --> TASK["tasks.md chạy theo Wave<br/>(/tdd: seam & chống mock drift)"]
        DBG["/diagnosing-bugs<br/>(feedback loop đỏ tất định)"] --> BUG["Kiro Bugfix Spec<br/>(SHALL CONTINUE TO)"]
        BUG --> TASK
    end

    subgraph L3["Tầng 3: Review, MR & Cải tiến"]
        TASK --> CR["/code-review + #spec:slug<br/>(Standards + Spec)"]
        CR --> WT["bmad-walkthrough<br/>(MR lớn / legacy)"]
        WT --> PR["/pr → Evidence + Merge Danger<br/>(hồ sơ MR / CAB)"]
        PR --> RETRO["/retro + /writing-for-agents<br/>(siết steering, hooks, checks)"]
    end
```

### 4.2. Chỉ mục 7 Playbook & Hướng dẫn `domain-modeling` / `codebase-design`

Toàn bộ hướng dẫn thao tác chi tiết và prompt mẫu đã được tách ra thành sổ tay riêng tại **[`playbooks.md`](./playbooks.md)** để dễ tra cứu hàng ngày (single source of truth):

- **Hướng dẫn theo pha Kiro Spec:** [`domain-modeling` và `codebase-design`](./playbooks.md#1-dùng-domain-modeling-và-codebase-design-theo-pha-kiro-spec) (bản đồ pha, 3 lớp dùng `codebase-design` kèm `DEEPENING.md` / `DESIGN-IT-TWICE.md`, prompt mẫu).
- **Bảng chuyển nhanh Kiro `Spec` / `Bug Fix` / `bmad-planner` / `code-reviewer` Agent:** [mục 2 của `playbooks.md`](./playbooks.md#2-bảng-chuyển-nhanh-sang-kiro-built-in-spec--bug-fix-agent).

| Playbook | Tình huống | Chuỗi skill chính |
|---|---|---|
| [Playbook 1](./playbooks.md#playbook-1-nhận-brd-hoặc-change-request-mơ-hồ) | Nhận BRD / CR mơ hồ | `bmad-forge-idea` → `bmad-distill` → `grilling` + `domain-modeling` → `to-questionnaire` → `bmad-party-mode` → John/Sofia → Kiro `Spec` (`Requirements-First`) |
| [Playbook 2](./playbooks.md#playbook-2-tính-năng-lõi-có-ràng-buộc-nfr-bảo-mật-thanh-toán) | Tính năng lõi có NFR / Bảo mật / Thanh toán | `bmad-deep-recon` → Winston + `codebase-design` (`DESIGN-IT-TWICE.md`) → Kiro `Spec` (`Design-First`) + PBT + `tdd` |
| [Playbook 3](./playbooks.md#playbook-3-điều-tra-và-sửa-bug-khó-lỗi-chập-chờn) | Bug khó / chập chờn UAT hoặc Prod | `diagnosing-bugs` → Kiro `Bug Fix` (`Bugfix Spec` `SHALL CONTINUE TO`) |
| [Playbook 4](./playbooks.md#playbook-4-tiếp-nhận-và-refactor-service-legacy) | Tiếp nhận & refactor legacy | `bmad-deep-recon` → `domain-modeling` + `to-questionnaire` → `improve-codebase-architecture` (HTML offline) + `codebase-design` → Kiro `Spec` (`Design-First`) |
| [Playbook 5](./playbooks.md#playbook-5-tự-review-trình-duyệt-mr-và-đóng-vòng-cải-tiến) | Review trước QA, MR / CAB & cải tiến | `code-reviewer` (3 trục + `bmad-walkthrough` + `QA Handoff Notes`) → `pr` → `retro` + `writing-for-agents` |
| [Playbook 6](./playbooks.md#playbook-6-review-spec-và-tasks-trước-khi-giao-implement) | Review Spec & Tasks trước khi giao DEV | Kiro `Analyze Requirements` → `code-reviewer` (chế độ 2: `requirements.md`, `design.md`, `tasks.md` + `codebase-design`) |
| [Playbook 7](./playbooks.md#playbook-7-tổng-hợp-hồ-sơ-release--cab-nhiều-mr-và-postmortem) | Tổng hợp hồ sơ Release / CAB & Postmortem | `release-cab` (tổng hợp nhiều MR, migration theo `db-migration-safety.md`, config/flag, rollback runbook, RCA) |

---

## 5. Vai Trò Các Script Python & Bộ Cấu Hình Đã Tách Sẵn

### 5.1. 40 file `.py` trong BMAD thực chất dùng để làm gì?

Qua kiểm tra trực tiếp toàn bộ 40 script `.py` trong `.agents/skills/`, chúng chia làm 2 nhóm rõ rệt:

| Loại | Script tiêu biểu | Vai trò thực tế |
|---|---|---|
| **A. Cài đặt & render template** | `setup.py`, `detect_env.py`, `modules.py`, `startup_check.py`, `render_skill.py`, `resolve_config.py`, `resolve_customization.py`, `config_utils.py` | Khởi tạo `_bmad/`, kiểm tra phiên bản, đọc TOML override và render `workflow.md` (Jinja2) thành Markdown (cho `bmad-agent-po`, `bmad-distill`, `bmad-walkthrough`…). |
| **B. Công cụ chạy động (*runtime helpers*)** | `list_templates.py`, `progress.py`, `tickets.py`, `read_store.py`, `resolve_party.py`, `party_memory.py`, `recon_kit.py`, `set_frontmatter.py` | Chọn/merge 35 template của `bmad-facilitate` (John/Winston), đếm section mở, truy vết `tickets.toml` (Sofia), quản lý trí nhớ `bmad-party-mode`, ghi sổ `claims.md` (`bmad-deep-recon`) và YAML frontmatter (`bmad-distill`). |

**Phụ thuộc Python tối thiểu:** toàn bộ script chỉ yêu cầu **Python ≥ 3.11** và đúng **2 gói bên thứ ba** (`pyyaml>=6.0.2,<7`, `jinja2>=3.1` + phụ thuộc `MarkupSafe`).
- **DEV (16 skill Matt Pocock):** **0 Python, 0 `uv`** — copy vào `.kiro/skills/` là dùng ngay.
- **PM / PO / Techlead / BA (12 skill BMAD + 4 nền trong `skill-packs/upstream/`):** pull sẵn từ `kiro-integration/skill-packs/upstream/` (**không cần `npx`**), trên máy chỉ cần Python ≥ 3.11 + `uv` trỏ Nexus nội bộ hoặc wheelhouse offline (3 wheel).

Mẫu `~/.config/uv/uv.toml` (hoặc `%APPDATA%\uv\uv.toml` trên Windows):

```toml
python-preference = "only-system"
python-downloads = "never"
native-tls = true

[[index]]
url = "https://nexus.internal-bank.local/repository/pypi-group/simple"
default = true
```

*(Nếu hoàn toàn offline không có Nexus PyPI, đặt `offline = true` và `find-links = ["C:/tools/bmad-wheels"]` chứa sẵn 3 wheel `PyYAML`, `Jinja2`, `MarkupSafe`.)*

### 5.2. File cấu hình sẵn sàng copy (không lặp nội dung dài trong tài liệu)

Toàn bộ file cấu hình mẫu đã được tách thành file thật để copy thẳng:

| Mục đích | File sẵn có | Nơi đặt đích |
|---|---|---|
| Custom Agent thượng nguồn (`knowledgeBase` `fast`, khoá `fs_write`) | [`agents/bmad-planner.md`](../agents/bmad-planner.md) | `.kiro/agents/bmad-planner.md` |
| Custom Agent review độc lập (chỉ đọc, 3 trục + `bmad-walkthrough`) | [`agents/code-reviewer.md`](../agents/code-reviewer.md) | `.kiro/agents/code-reviewer.md` |
| Custom Agent Release / CAB & Postmortem (chỉ ghi `docs/releases/`, `docs/postmortems/`) | [`agents/release-cab.md`](../agents/release-cab.md) | `.kiro/agents/release-cab.md` |
| Trục Spec duy nhất + giao thức gọi `Spec` Agent (`always`) | [`steering/kiro-spec-backbone.md`](../steering/kiro-spec-backbone.md) | `.kiro/steering/kiro-spec-backbone.md` |
| An toàn dữ liệu & bất biến ngân hàng (`always`) | [`steering/banking-security.md`](../steering/banking-security.md) | `.kiro/steering/banking-security.md` |
| Con trỏ `GLOSSARY.md` (`auto`) | [`steering/glossary-pointer.md`](../steering/glossary-pointer.md) | `.kiro/steering/glossary-pointer.md` |
| Seam, chống `mock drift` & PBT (`fileMatch`) | [`steering/testing-seams.md`](../steering/testing-seams.md) | `.kiro/steering/testing-seams.md` |
| An toàn DB Migration (`fileMatch`: SQL/Liquibase/Flyway) | [`steering/db-migration-safety.md`](../steering/db-migration-safety.md) | `.kiro/steering/db-migration-safety.md` |
| Hook chặn Git nguy hiểm & cảnh báo file nhạy cảm đã stage | [`hooks/banking-guardrails.json`](../hooks/banking-guardrails.json) | `.kiro/hooks/banking-guardrails.json` |
| Permissions rút gọn *(không chặn web vì đã có allow-list mạng)* | [`hooks/permissions.sample.yaml`](../hooks/permissions.sample.yaml) | `~/.kiro/settings/permissions.yaml` *(ngoài repo)* |
| Chặn file bí mật & dữ liệu thật vào ngữ cảnh | [`hooks/kiroignore.sample`](../hooks/kiroignore.sample) | `.kiroignore` *(gốc repo)* |
| Rule xuyên skill cho BMAD *(không chặn web)* | [`hooks/bmad-rules.sample.toml`](../hooks/bmad-rules.sample.toml) | `_bmad/custom/rules.toml` |

> **Lưu ý phạm vi agent:** không thêm agent Security riêng (bộ phận Security đã có quy trình độc lập, và `code-reviewer` đã có trục kiểm tra cơ bản). Hai Custom Agent `ba-analyst` ([`docs/ba-analyst.md`](./ba-analyst.md)) và `qa-designer` ([`docs/qa-designer.md`](./qa-designer.md)) đang ở bước thiết kế đề xuất — chờ khảo sát thực tế quy trình của bộ phận BA và QA trước khi triển khai (đồng thời làm nền cho các profile cài đặt riêng theo từng role).

> **Lưu ý về chính sách mạng:** do firewall/proxy doanh nghiệp đã áp allow-list URL chặt chẽ, `permissions.sample.yaml` và `bmad-rules.sample.toml` cố ý **không** thêm rule chặn `web_search` / `web_fetch` dư thừa.

---

## 6. Kế hoạch Triển khai 4 Giai đoạn (Không qua `npx`)

Vì máy làm việc có thể pull trực tiếp repo này từ GitHub, quy trình bỏ hẳn bước cài `npx` và chuyển sang **copy trực tiếp từ `kiro-integration/`**.

### 6.1. Lộ trình triển khai

| Giai đoạn | Thời gian | Hành động cụ thể | Tiêu chí hoàn thành (*Exit Criteria*) |
|---|---|---|---|
| **Giai đoạn 0: Pull repo & dựng hàng rào an toàn** | Ngày 1 | 1. Pull repo này về máy làm việc.<br/>2. Copy [`kiro-integration/steering/*.md`](../steering/) → `<repo-dự-án>/.kiro/steering/`.<br/>3. Copy [`kiro-integration/hooks/banking-guardrails.json`](../hooks/banking-guardrails.json) → `<repo-dự-án>/.kiro/hooks/`, [`kiroignore.sample`](../hooks/kiroignore.sample) → `.kiroignore`.<br/>4. Áp [`permissions.sample.yaml`](../hooks/permissions.sample.yaml) vào `~/.kiro/settings/permissions.yaml`.<br/>5. Kiểm tra TLS inspection nếu IDE đời mới gặp lỗi `read ECONNRESET`. | Hook chặn được `git push` / `reset --hard`; `.kiroignore` chặn `.env`, `.pem`, `.sql`; Context Usage báo tổng `always` thấp xa ngưỡng 40k/100k. |
| **Giai đoạn 1: Bật Gói DEV — Zero Python** | Tuần 1 | 1. Copy 16 thư mục Matt Pocock từ `kiro-integration/skills/` vào `<repo-dự-án>/.kiro/skills/` và [`agents/code-reviewer.md`](../agents/code-reviewer.md), [`agents/release-cab.md`](../agents/release-cab.md) → `.kiro/agents/`.<br/>2. Chạy thử **1 tính năng thật** (`grilling` + `codebase-design` → Kiro `Spec` agent + `Analyze Requirements` → Wave tasks → `code-reviewer` `#spec` → `pr`) và **1 bug khó thật** (`diagnosing-bugs` → Kiro `Bug Fix` agent).<br/>3. Ghi kết quả vào [`case-studies/`](../case-studies/README.md). | Không skill nào chen ngang Kiro `Spec` / `Bug Fix` agent; `code-reviewer` chạy chỉ đọc 3 trục (chưa cần `bmad-walkthrough` nếu chưa cài Python/`uv`). |
| **Giai đoạn 2: Bật Gói PM / PO / Techlead (`bmad-planner`)** | Tuần 2–3 | 1. Copy **16 thư mục** trong `kiro-integration/skill-packs/upstream/` vào `.kiro/skill-packs/upstream/` (tách riêng khỏi `.kiro/skills/` của DEV).<br/>2. Copy [`agents/bmad-planner.md`](../agents/bmad-planner.md) → `.kiro/agents/bmad-planner.md` và [`bmad-rules.sample.toml`](../hooks/bmad-rules.sample.toml) → `_bmad/custom/rules.toml`.<br/>3. Cấu hình Python ≥ 3.11 + `uv` (Nexus/wheelhouse offline), rồi chạy `/bmad setup` trong `bmad-planner` (tự nhận cả `.kiro/skill-packs/upstream` và `.kiro/skills`).<br/>4. Chạy thử **Playbook 1 hoặc 2** trên 1 CR thật và `bmad-walkthrough` trên 1 MR lớn. | `bmad-planner` nạp được `skill://.kiro/skill-packs/upstream/*/SKILL.md` + `knowledgeBase`; DEV ở `Spec`/`Default` không thấy BMAD; `fs_write` của `bmad-planner` chặn sửa `src/` và `.kiro/specs/`. |
| **Giai đoạn 3: Chuẩn hoá cho Team Scrum** | Tháng 2+ | 1. Đóng gói starter kit từ `kiro-integration/{skills,skill-packs,agents,steering,hooks}` lên Git nội bộ của team.<br/>2. Hướng dẫn 45–60 phút theo đúng 2 vai: DEV (16 skill Matt + Kiro `Spec` agent) và PM/PO/TL/BA (`bmad-planner` + 12 skill BMAD).<br/>3. Định kỳ chạy `retro` cuối mỗi epic để chuyển lỗi lặp sang hook/lint và tỉa steering. | ≥ 2 service dùng ổn định; giảm vòng hỏi lại BA sau khi code và giảm defect hồi quy UAT. |

### 6.2. Checklist Kiểm chứng Thực địa trên Máy Ngân hàng

Bản ghi chạy thử chi tiết kèm lệnh/kỳ vọng và chỗ điền kết quả nằm tại **[`case-studies/01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md)** (Khối A–E). Tóm tắt các mục cần xác nhận:

- [ ] Kiro IDE / CLI nhận đủ 16 skill Matt trong `.kiro/skills/` (Giai đoạn 1) và `bmad-planner` nạp đủ 16 thư mục từ `.kiro/skill-packs/upstream/` (Giai đoạn 2)?
- [ ] `Default` / `Spec` / `Bug Fix` agent **không** thấy các skill BMAD cô lập trong `.kiro/skill-packs/upstream/`?
- [ ] `knowledgeBase` (`indexType: fast`) trong `.kiro/agents/bmad-planner.md` có chạy và tự đồng bộ trên phiên bản Kiro IDE/CLI đang dùng không?
- [ ] `permissions.rules` của `bmad-planner` có chặn đúng việc ghi vào `src/` và `.kiro/specs/` không?
- [ ] Custom Agent `code-reviewer` có đúng chế độ chỉ đọc (không sửa code), báo cáo đủ 3 trục và gọi được `bmad-walkthrough` cho MR lớn (khi đã cài `upstream/` + Python/`uv`) không?
- [ ] Trên phiên bản Kiro IDE/CLI đang dùng, có gọi trực tiếp được Built-in `Spec` / `Bug Fix` agent qua `invoke_sub_agent` hay bắt buộc chuyển bằng UI (**Agent Picker / "Build with spec"**) và CLI (**`/agent swap spec`** / **`kiro-cli chat --mode spec`**)?
- [ ] Khi gõ *"lên spec tính năng X"* hoặc *"sửa bug Y"*, Kiro có giữ nguyên Built-in `Spec` / `Bug Fix` agent thay vì tự bật Sofia (`bmad-agent-po`), `retro` hay `to-questionnaire` không?
- [ ] `permissions.yaml` có chặn được `git push`, `reset --hard`, đọc/ghi `.env*` & `*.pem` trên cả `Default` và `Plan` agent không?
- [ ] Hook `PreToolUse` và `Stop` trong `.kiro/hooks/banking-guardrails.json` có chạy đúng trên phiên bản Kiro hiện tại (đặc biệt lệnh `python` có sẵn trên PATH Windows)?
- [ ] `uv run` có dùng được Nexus/Artifactory hoặc wheelhouse offline với Python ≥ 3.11 không?
- [ ] Sau khi copy `kiro-integration/skills/`, lệnh `/bmad setup` có **tự phát hiện `.kiro/skills`** (nhờ bản vá `config_utils.py`) mà không cần truyền `--root .kiro/skills` không?
- [ ] `Analyze Requirements` và `Correctness (PBT)` có hoạt động ổn định qua TLS inspection/proxy nội bộ không?
- [ ] `code-review` truyền `#spec:<slug>` có đối chiếu đủ cả 2 trục Standards + Spec trên thay đổi chưa commit không?
- [ ] Tổng ký tự các file `always` (`AGENTS.md` + `kiro-spec-backbone.md` + `banking-security.md` + steering nền) có nằm an toàn dưới xa ngưỡng 40k / 100k ký tự không?

---

## 7. Nguồn Tham khảo Chính thống (Primary Sources)

### Tài liệu chính thức Kiro (`kiro.dev/docs/`, tra cứu 12/2026)
- Specs tổng quan & thực thi Wave: <https://kiro.dev/docs/specs/>
- Feature Specs (`Requirements-First` & `Design-First`, EARS): <https://kiro.dev/docs/specs/feature-specs/> · <https://kiro.dev/docs/specs/feature-specs/requirements-first/>
- Bugfix Specs (`Current / Expected / Unchanged`): <https://kiro.dev/docs/specs/bugfix-specs/>
- Analyze Requirements: <https://kiro.dev/docs/specs/analyze-requirements/>
- Correctness (Property-Based Testing): <https://kiro.dev/docs/specs/correctness/>
- Agent Skills (`.kiro/skills/` vs `.agents/skills/`, frontmatter): <https://kiro.dev/docs/skills/>
- Steering (`always` / `fileMatch` / `auto` / `manual`, `AGENTS.md`, ngưỡng 40k/100k): <https://kiro.dev/docs/steering/>
- Custom Agents, Hooks & Permissions: <https://kiro.dev/docs/custom-agents/configuration-reference/> · <https://kiro.dev/docs/hooks/> · <https://kiro.dev/docs/permissions/>
- Enterprise TLS Inspection: <https://kiro.dev/docs/enterprise/tls-inspection/>

### Mã nguồn & Tài liệu Nội bộ trong Repo
- Bản vá Kiro-only của BMAD: [`kiro-integration/skill-packs/upstream/bmad/scripts/config_utils.py`](../skill-packs/upstream/bmad/scripts/config_utils.py) (đối chiếu bản gốc tại [`.agents/skills/bmad/scripts/config_utils.py`](../../.agents/skills/bmad/scripts/config_utils.py)).
- Gói cấu hình sẵn sàng copy: [`steering/`](../steering/) · [`hooks/`](../hooks/) · [`skills/`](../skills/) · [`skill-packs/upstream/`](../skill-packs/upstream/) · [`agents/bmad-planner.md`](../agents/bmad-planner.md) · [`agents/code-reviewer.md`](../agents/code-reviewer.md) · [`agents/release-cab.md`](../agents/release-cab.md) · [`kiro-custom-agents.md`](./kiro-custom-agents.md) · [`playbooks.md`](./playbooks.md) · [`bmad-planner.md`](./bmad-planner.md) · [`code-reviewer.md`](./code-reviewer.md) · [`release-cab.md`](./release-cab.md) · [`qa-designer.md`](./qa-designer.md) · [`ba-analyst.md`](./ba-analyst.md) · [`examples/`](../examples/01-ba-analyst-examples.md) · [`01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md).
- Tài liệu tổng quan: [`so-sanh-voi-matt-pocock.md`](../../docs/so-sanh-voi-matt-pocock.md) · [`case-study-matt-pocock-voi-bmad.md`](../../docs/case-study-matt-pocock-voi-bmad.md) · [`bmad-method.md`](../../bmad-method/docs/bmad-method.md) · [`matt-pocock-skills.md`](../../matt-pocock/docs/matt-pocock-skills.md).
