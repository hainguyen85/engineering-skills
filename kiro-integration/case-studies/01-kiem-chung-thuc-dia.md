# 01: Kiểm chứng thực địa bộ `kiro-integration` (`v0.4`) trên máy làm việc

Bản ghi kiểm chứng thực địa cho [`kiro-integration/`](../README.md) (đối chiếu [checklist mục 6.2](../docs/ket-hop-kiro-bmad-matt-pocock.md#62-checklist-kiểm-chứng-thực-địa-trên-máy-ngân-hàng)). Chạy trực tiếp trên máy làm việc và đánh dấu `[x]` + ghi lại kết quả thực tế (đã ẩn thông tin nội bộ).

## Thông tin môi trường

- **Ngày kiểm chứng:** `YYYY-MM-DD`
- **Phiên bản bộ kit:** `v0.4` (commit: `________`)
- **Kiro IDE version:** `1.7.x` *(không dùng Kiro CLI)*
- **OS:** `Windows / macOS / Linux` · **Python:** `________` · **`uv`:** `________`
- **Repo thử nghiệm (mô tả chung):** `________________________________`

### Bước chuẩn bị bắt buộc trên Kiro IDE 1.7.x (trước khi chạy Khối A–E)

- [ ] **P0. Workspace Trust & Reload Window:** mở repo thử nghiệm trên Kiro IDE 1.7.x → nếu hiện banner *Restricted Mode*, chọn **Manage → Trust** → mở Command Palette (`Ctrl+Shift+P`) chạy **`Developer: Reload Window`**. *(Nếu bỏ qua bước này, Kiro IDE 1.7.x sẽ không nạp `.kiro/hooks/*.json` và Custom Agents trong Agent Picker.)*

---

## Khối A — Gói DEV (0 Python)

- [ ] **A1. Copy 16 skill DEV** từ `kiro-integration/skills/` vào `.kiro/skills/` — Kiro IDE 1.7.x nhận đủ cả 16 skill (`grilling`, `to-questionnaire`, `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `diagnosing-bugs`, `tdd`, `code-review`, `pr`, `retro`, `writing-for-agents`, `handoff`, `research`, `perfect-docs`, `prototype`, `teach`).
- [ ] **A1b. `improve-codebase-architecture` (offline HTML):** báo cáo HTML xuất ra thư mục temp hiển thị sạch bằng inline CSS/SVG, không có request tới CDN ngoài.
- [ ] **A2. Custom Agent `code-reviewer`** (`.kiro/agents/code-reviewer.md`) xuất hiện trong **Agent Picker** và **không thể ghi/sửa file** khi thử yêu cầu *"sửa trực tiếp dòng code này"*.
- [ ] **A3. `code-reviewer` báo cáo đủ 3 trục + `QA Handoff Notes`** khi gọi review 1 diff kèm `#spec:<slug>` (kể cả thay đổi chưa commit).
- [ ] **A4. Custom Agent `release-cab`** (`.kiro/agents/release-cab.md`) ghi được vào `docs/releases/`; ghi nhận hành vi thực tế khi thử yêu cầu sửa `src/` hoặc `.kiro/specs/` *(hỏi xác nhận `ask` hay bị chặn cứng — dùng làm dữ liệu cho Backlog `BL-1`)*.
- [ ] **A5. Steering `db-migration-safety.md` (`fileMatch`)** tự động nạp khi mở/chỉnh sửa 1 file `.sql` hoặc file trong `migrations/`, và **không** nạp khi mở file code thường.

**Ghi chú Khối A:**
> 

---

## Khối B — Hàng rào an toàn (Permissions & Hooks)

- [ ] **B1. `permissions.yaml`** (`~/.kiro/settings/permissions.yaml`) chặn thật các lệnh: `git push`, `git reset --hard`, và chặn đọc/ghi `.env*`, `*.pem` trên cả `Default` và `Plan` agent.
- [ ] **B2. Hook `PreToolUse` (`banking-guardrails.json`)** hiển thị trong **Agent Hooks panel** của Kiro IDE 1.7.x, chạy đúng với lệnh `python` trên PATH Windows/OS và chặn được lệnh `git push` / `reset --hard` từ agent.
- [ ] **B3. Hook `Stop` (`banking-guardrails.json`)** cảnh báo được khi stage thử 1 file giả tên `.env.test-fake` (nhớ xoá/unstage sau khi thử) và **không gây trễ/phiền** ở các lượt trả lời bình thường *(do `Stop` bắn sau mỗi lượt assistant)*.
- [ ] **B4. `.kiroignore`** ngăn Kiro đọc nội dung file nhạy cảm / `*.sql` / `*.dump` đưa vào ngữ cảnh chat.

**Ghi chú Khối B:**
> 

---

## Khối C — Gói PM / PO / Techlead cô lập (`bmad-planner`)

- [ ] **C1. Cô lập thành công:** copy 16 thư mục `kiro-integration/skill-packs/upstream/` vào `.kiro/skill-packs/upstream/` → kiểm tra `Default`, `Spec`, `Bug Fix` agent **không** thấy các skill BMAD.
- [ ] **C2. `bmad-planner` nạp đủ 16 thư mục** qua `skill://.kiro/skill-packs/upstream/*/SKILL.md` (thử gọi `/bmad-forge-idea`, `/bmad-party-mode`, `AE` / `bmad-advanced-elicitation`).
- [ ] **C3. Quyền ghi của `bmad-planner`:** cho phép ghi vào `_bmad-output/`, `GLOSSARY.md`, `docs/adr/`, `to-questionnaire-*.md`; ghi nhận hành vi thực tế khi thử yêu cầu sửa `src/` hoặc `.kiro/specs/` *(hỏi xác nhận `ask` hay chặn cứng — làm căn cứ cho Backlog `BL-1`)*.
- [ ] **C4. Python ≥ 3.11 + `uv` (Nexus/offline):** `uv run` chạy được script đọc YAML/Jinja2 mà không truy cập PyPI công cộng.
- [ ] **C5. Bản vá `config_utils.py`:** chạy `/bmad setup` bên trong `bmad-planner` **tự nhận cả `.kiro/skill-packs/upstream` và `.kiro/skills`** mà không cần truyền `--root`.
- [ ] **C6. `bmad-walkthrough` trong `code-reviewer`** hoạt động khi review 1 MR/diff lớn.

**Ghi chú Khối C:**
> 

---

## Khối D — Kiro IDE 1.7.x Built-in `Spec` / `Bug Fix` Agent & `knowledgeBase`

- [ ] **D1. Giao thức gọi `Spec` / `Bug Fix` Agent:** kiểm tra trên Kiro IDE 1.7.x có gọi trực tiếp được qua `invoke_sub_agent` hay chuyển qua UI (**Agent Picker → `Spec` / `Bug Fix`** hoặc nút **"Build with spec"**).
- [ ] **D2. Không hijack luồng:** gõ *"lên spec tính năng X"* và *"sửa bug Y"* trên `Default` agent — Kiro **không** tự bật nhầm `bmad-agent-po`, `retro` hay `to-questionnaire`.
- [ ] **D3. `Analyze Requirements` & Correctness (PBT):** chạy ổn định qua proxy / TLS inspection nội bộ trên 1 Feature Spec thử nghiệm.
- [ ] **D4. `knowledgeBase` (`indexType: fast`) trên IDE không CLI:** kiểm tra `ServiceDocs` trong `.kiro/agents/bmad-planner.md` có tự đánh chỉ mục và trả đoạn tài liệu liên quan trên **Kiro IDE 1.7.x** (mà không dùng lệnh CLI `/knowledge`) không, và không tải model ngoài. *(Nếu IDE bỏ qua hoặc báo lỗi, ghi vào bảng điều chỉnh để bỏ block `knowledgeBase` và dùng `bmad-deep-recon` + `file://`.)*

**Ghi chú Khối D:**
> 

---

## Khối E — Ngữ cảnh, Memories & Tổng kết cho vòng sau

- [ ] **E1. Context Usage & cảnh báo steering (IDE 1.7.x):** kiểm tra tổng ký tự nhóm `always` (`AGENTS.md` + `kiro-spec-backbone.md` + `banking-security.md` + steering nền) nằm an toàn dưới xa ngưỡng cảnh báo `40.000 / 100.000` ký tự, không bị IDE báo cảnh báo steering quá dài.
- [ ] **E2. Memories view (IDE 1.7.25+):** kiểm tra bảng **Memories** (lọc *This workspace*) sau phiên thử nghiệm để chắc chắn Kiro không tự lưu PII/CIF/PAN hoặc thông tin nhạy cảm vào bộ nhớ lâu dài.
- [ ] **E3. Đo nhanh 1 tính năng + 1 bug thật:**
  - Số vòng hỏi lại nghiệp vụ: `____`
  - Lỗi / ma sát gặp phải: `____`
- [ ] **E4 *(Tuỳ chọn — dữ liệu cho Backlog `BL-6`)*:** kiểm tra thử mục **Powers panel → Add Custom Power → Import power from a folder** trên Kiro IDE 1.7.x có hoạt động offline bình thường không.

### Bảng điều chỉnh cần đưa về `kiro-integration/` (`v0.5`)

| Mục bị vướng (VD: B2, C5, D4) | Mô tả lỗi / lệch kỳ vọng | Đề xuất sửa file nào |
|---|---|---|
| | | |

> **Nhắc bảo mật:** không ghi tên ngân hàng, khách hàng, mã nguồn nội bộ, dữ liệu thật (PII/CIF/PAN), secret hay hostname nội bộ vào file này trước khi commit.
