# BMAD Method: kiến trúc, thay đổi ở v7 và workflow

> Mới dùng lần đầu? Đọc [hướng dẫn nhập môn](./bmad-method-onboarding.md) trước; tài liệu này dùng để tra cứu. Phân vân giữa BMAD và bộ Matt Pocock? Xem [so sánh](../../docs/so-sanh-voi-matt-pocock.md).

Tài liệu này mô tả [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) (tài liệu chính thức: <https://docs.bmad-method.org/>): những thay đổi lớn của v7 so với v6, kiến trúc module `bmod`, các skill nối với nhau ra sao và dùng từng skill khi nào. Nội dung được rút ra từ chính các file `SKILL.md`, `bmod.toml`, `customize.toml`, `roster.toml` và `help/` trong repo này.

**Phiên bản mô tả:** **7.3.0** (`core-tools` + `method`), cập nhật ngày 2026-12-26. Chi tiết lịch sử nâng cấp nằm ở [mục 9](#9-nhật-ký-cập-nhật).

Thuật ngữ gốc (Intent-Spec Tree, altitude, coupling test, EARS, bmod, party mode, orchestrate, headless…) được giữ nguyên tiếng Anh vì các skill dùng chính những từ này để điều khiển hành vi của agent.

---

## 1. Tóm tắt

- **25 skill** trong 2 module đã cài: **`core-tools`** (12 skill dùng chung, gồm `bmad` và bản ghi module `bmod-core-tools`) và **`method`** (13 skill cho vòng đời phát triển phần mềm, gồm 6 agent, `bmad-code-review`, `bmad-walkthrough`, `bmad-project-context`, `bmad-retrospective`, bản ghi `bmod-method` và 2 skill deprecated `bmad-build`, `bmad-build-auto`).
- **6 agent có persona**: Mary (Analyst), John (PM), **Sofia (PO — mới ở v7)**, Sally (UX), Winston (Architect), Amelia (Dev). Từ v7, thay vì hàng chục skill workflow lẻ, các agent gọi engine **`bmad-facilitate`** trên bộ 35 template tài liệu của `method` (60 template nếu tính thêm Creative và Founder).
- **Intent-Spec Tree phân tầng** (*fractal model*): tổ chức công việc theo 4 độ cao (**Program → Initiative → Epic → Story**) ngay trong `{output_folder}/`, bám nguyên lý *chọn độ cao thấp nhất đủ chứa phạm vi ảnh hưởng (blast radius)*.
- **Router mới là `bmad`** (thay `bmad-help`): vừa tư vấn bước tiếp theo, vừa quản lý cài đặt (`bmad setup`, `bmad status`, `bmad update`, `bmad migrate`).
- **Yêu cầu môi trường:** Node.js **22+** (chạy bộ cài `npx bmad-method`) và **`uv`** (chạy script Python và tự cấp interpreter; thiếu `uv` thì `bmad setup` và các skill có script sẽ dừng).

### Tra nhanh: tôi muốn… → dùng skill nào

| Tình huống | Skill |
|---|---|
| Không biết bắt đầu từ đâu, bước tiếp theo là gì, cài đặt / cập nhật / migrate | `bmad` (`bmad setup`, `bmad status`, `bmad migrate`) |
| Sinh thật nhiều ý tưởng cho một chủ đề | `bmad-brainstorming` |
| Có ý tưởng nửa vời, muốn bị hỏi vặn đến khi chắc chắn (hoặc bỏ) | `bmad-forge-idea` |
| Muốn nhiều "chuyên gia" cùng tranh luận về một ý tưởng hoặc phương án | `bmad-party-mode` |
| Ép một câu trả lời hoặc bản nháp vừa viết phải tốt hơn (2 agent phản biện ngắn) | `bmad-advanced-elicitation` (hoặc gõ `AE`, `AE direct`, `AE 3`) |
| Nghiên cứu thị trường, đối thủ, codebase, lịch sử Git, PDF/CSV/SQLite có trích nguồn | `bmad-deep-recon` |
| Nén nguyên bản ghi họp, thread, báo cáo dài thành ghi chú có trích nguồn | `bmad-distill` |
| Tách tài liệu quá dài thành wiki / mảnh nhỏ dễ đọc cho agent (không mất dữ liệu) | `bmad-shard-pro` |
| Viết Brief, PRFAQ, BRD, Business Case, Opportunity, Narrative | **Mary** (`bmad-agent-analyst`) trên `bmad-facilitate` |
| Viết hoặc thẩm định PRD (`prd-program`, `prd`, `prd-epic`), Pitch, SRS, Launch Plan | **John** (`bmad-agent-pm`) trên `bmad-facilitate` |
| Thiết kế UX (`ux-system`, `ux-epic`, `ux-quick`, `ux-audit`, `website-design`, `brand-identity`, `trigger-map`) | **Sally** (`bmad-agent-ux-designer`) trên `bmad-facilitate` |
| Kiến trúc (`arch-spine`, `arch-epic`, `arch-enterprise`), API, Solution Design, Tech Eval, ADR, Migration, Security Review | **Winston** (`bmad-agent-architect`) trên `bmad-facilitate` |
| Chưng cất đầu vào thành ticket tree, chia Initiative/Epic/Story, quản lý board, kiểm tra trace, đổi kế hoạch (`REPLAN`) | **Sofia** (`bmad-agent-po`) |
| Code tính năng/story/bug (`BUILD`), chạy tự động (`auto`), điều phối cả epic song song (`ORCHESTRATE`), `DEBUG`, `REFACTOR`, `SIMPLIFY`, viết test E2E (`TEST`), xử lý PR comment | **Amelia** (`bmad-agent-dev`) |
| Review độc lập PR, nhánh, diff, file hoặc audit cả repo (`low` / `medium` / `high`) | `bmad-code-review` |
| Review tài liệu hoặc diff bất kỳ theo lens (`adversarial`, `edge-case-hunter`, `verification-gap`, `structure`, `prose`) | `bmad-review` |
| Dẫn người review đi qua một commit, PR, file hoặc thư mục | `bmad-walkthrough` |
| Nhìn lại phiên, story, nhánh hoặc epic để cải thiện check tự động, `REVIEW.md`, `CONTRIBUTING.md`, `AGENTS.md` | `bmad-retrospective` |
| Viết, tiếp nhận, làm mới hoặc kiểm tra `AGENTS.md` của repo | `bmad-project-context` |
| Tuỳ biến agent, skill, cross-skill rules (`rules.toml`) hoặc mở rộng template tài liệu | `bmad-customize` |

---

## 2. Những thay đổi lớn ở BMAD v7 (so với v6)

BMAD v7 là một đợt **viết lại kiến trúc từ gốc** (breaking change) kéo dài qua 4 bản phát hành chính trong cuối năm 2026:

- **v7.0.0 · *The Seventh Age* (2026-11-29):** kiến trúc module `bmod` theo chuẩn mở Agent Skills, Intent-Spec Tree phân tầng, thêm Sofia (`bmad-agent-po`), engine `bmad-facilitate` + 60 template, thay `bmad-help` bằng `bmad`, ra mắt 3 module mới (**Toolsmith**, **Creative**, **Founder**).
- **v7.1.0 · *License to Configure* (2026-11-30):** hỗ trợ Git worktree (worktree kế thừa `_bmad/` từ main checkout), multi-repo workspace (`git config bmad.workspace`), cross-skill rules (`_bmad/custom/rules.toml` và `rules.user.toml`), rút gọn `bmad setup`.
- **v7.2.0 · *Mission: Traceable* (2026-12-04):** truy vết xuyên suốt requirement ID (`E01-REQ-01`), `INV-N`, `OKR-N` qua `tickets.py trace`; áp dụng mẫu viết yêu cầu **EARS** cho technical spec; thêm Capabilities Matrix (`CAP-N`) trong initiative PRD; cho phép làm nháp/khám phá trước rồi mới chuyển vào initiative.
- **v7.3.0 · *Amelia Forges Her Destiny* (2026-12-23):** hợp nhất toàn bộ việc build, debug, refactor, simplify, E2E test và orchestrate epic vào **Amelia (`bmad-agent-dev`)** (deprecate `bmad-build` / `bmad-build-auto`, nghỉ hưu `bmad-qa-generate-e2e-tests`); viết lại **`bmad-code-review`** từ đầu (mức effort `low`/`medium`/`high`, `review_model`, review PR trong Git worktree tạm); mở rộng `bmad-deep-recon` sang codebase/Git/PDF/CSV/SQLite; đưa 2 agent phản biện trở lại `bmad-advanced-elicitation` (`AE`); bổ sung grading theo ví dụ trong `bmad-eval`.

### 2.1. Chín thay đổi kiến trúc cốt lõi

1. **Hệ module `bmod` và chuẩn mở Agent Skills (`skills-lock.json`):**
   - Bộ cài v7 (`npx bmad-method`) dùng chung chuẩn `.agents/skills/` và `skills-lock.json` với `npx skills` (hỗ trợ hơn 70 công cụ AI thay vì phải sao chép riêng lẻ).
   - Mỗi module đi kèm một thư mục bản ghi **`bmod-<mã>/`** chứa `bmod.toml`, `help/routing.toml`, `help/*.md`, `doc-templates/`, `roster.toml`, `retired.toml` và `migration-<n>.toml`. Không còn file trung tâm `_bmad/_config/bmad-help.csv` hay `manifest.yaml` như v6.
   - `npx bmad-method install` **không tạo sẵn `_bmad/`**; cấu hình dự án (`_bmad/config.toml`, `_bmad/custom/`) chỉ được sinh khi chạy `/bmad setup` trong phiên làm việc của dự án thật. Toàn bộ cấu hình chuyển hẳn sang **TOML** (bỏ YAML).

2. **Intent-Spec Tree phân tầng (Fractal Model — 4 Altitudes):**
   - Thay cho các file rời rạc ở v6 (`epics.md`, `sprint-status.yaml`), v7 tổ chức mọi kế hoạch theo một cây thư mục đồng dạng 4 độ cao: **Program (tuỳ chọn) → Initiative → Epic → Story**, với con lồng trong thư mục `tickets/` và bảng chỉ mục `tickets/tickets.toml`.
   - Áp dụng **coupling test**: chỉ giữ các ràng buộc *xuyên giữa các phần con* ở spine cha (`CAP-N`, `INV-N`, `OKR-N`, `DESIGN.md`, `arch-spine`); đẩy mọi chi tiết nội bộ xuống Epic Inception hoặc Story. Có thể bắt đầu build Epic 1 khi Epic cuối mới chỉ là một đoạn mô tả ngắn.

3. **Agent mới: Sofia (`bmad-agent-po`) — Product Owner:**
   - v6 không có PO riêng; v7 tách hẳn vai PO cho **Sofia**. Sofia thay thế cùng lúc 5 skill v6 (`bmad-spec`, `bmad-ticket`, `bmad-create-epics-and-stories`, `bmad-sprint-planning`, `bmad-correct-course`).
   - Sofia sở hữu Minimal Altitude SOT, cắt initiative thành epic mỏng (`refined: false`), chạy Epic Inception để cắt story, quản lý board (`tickets.py status`), kiểm tra độ phủ (`tickets.py trace`), và chạy **`REPLAN`** khi yêu cầu đổi giữa chừng.

4. **Engine `bmad-facilitate` thay hàng loạt skill viết tài liệu:**
   - Thay vì cài và bảo trì hàng chục skill riêng (`bmad-product-brief`, `bmad-prfaq`, `bmad-prd`, `bmad-ux`, `bmad-architecture`), v7 dồn toàn bộ cơ chế huấn luyện tài liệu vào một engine duy nhất **`bmad-facilitate`** chạy theo template (35 template trong `method`, 17 trong `founder`, 8 trong `creative`).
   - Các agent (Mary, John, Sally, Winston) sở hữu nhóm template tương ứng, kế thừa spine cha tự động và hỗ trợ mở rộng template cho riêng team trong `_bmad/custom/facilitate-templates/` mà không bị mất khi cập nhật bản gốc.

5. **Hợp nhất phát triển vào Amelia (`bmad-agent-dev`) — v7.3:**
   - Amelia không còn chỉ là lớp vỏ gọi `bmad-build`: từ 7.3, chính `bmad-agent-dev` là skill xây dựng duy nhất cho **BUILD** (từ ticket/spec hoặc tự viết quick spec `spec-<slug>.md`), **auto** (chạy không người), **ORCHESTRATE** (chạy nhiều story độc lập song song trên các Git worktree riêng rồi merge), **DEBUG** (tái hiện trên `HEAD` trước khi sửa), **REFACTOR**, **SIMPLIFY**, **TEST** (thay `bmad-qa-generate-e2e-tests`) và xử lý PR comment.
   - Ghi bằng chứng vào file **`<slug>-result.md`** (`status`, `baseline_revision`, `Verification & AC Proof`, `Review`, đánh dấu `NOT VERIFIED` nếu bước kiểm tra chưa chạy được).
   - `bmad-build` và `bmad-build-auto` đã bị **deprecate** (chỉ giữ tạm cho script cũ gọi đích danh và sẽ chuyển thành shim rồi gỡ bỏ ở bản sau).

6. **Viết lại `bmad-code-review` từ đầu — v7.3:**
   - Cả review tích hợp của Amelia và `bmad-code-review` độc lập đều chuyển sang thang effort thống nhất: **`low`**, **`medium` (mặc định)**, **`high`** (Amelia có thêm **`none`** để bỏ qua review nhưng vẫn chạy check của repo).
   - Hỗ trợ chọn **`review_model`** riêng cho reviewer được uỷ quyền, review trực tiếp một **PR bằng số/URL trong Git worktree tạm** (không phải stash công việc đang dở), re-review theo `since <sha>`, và **audit cả repo theo từng đợt** (campaign có thể dừng và chạy tiếp).

7. **Truy vết yêu cầu & EARS — v7.2:**
   - Yêu cầu kỹ thuật dùng mẫu **EARS** với mã định danh ổn định (`E01-REQ-01`), ràng buộc bất biến (`INV-N`), và mục tiêu phân tầng (`OKR-N` gồm *Passable / Good / Excellent*).
   - Lệnh `tickets.py trace` kiểm tra tất định độ phủ requirement từ PRD → Epic → Story → Result file và các đường dẫn `context:`.

8. **Công cụ tri thức, vận hành & tuỳ biến mới:**
   - **`bmad`** thay `bmad-help`: vừa là router đọc `routing.toml` của mọi module đã cài, vừa chạy `setup`, `status`, `update`, `migrate`, quản lý module và initiative đang mở.
   - **`bmad-distill`** (thay `bmad-ingest`) và **`bmad-shard-pro`**: nén tài liệu dài/biên bản họp thành ghi chú có trích nguồn, hoặc cắt tài liệu quá lớn thành nhiều mảnh cho agent mà không mất thông tin.
   - **`bmad-deep-recon`** mở rộng mạnh sang **điều tra codebase hiện có** (lần caller, lịch sử Git) kết hợp PDF, bảng tính CSV/SQLite và web trong cùng một báo cáo có trích nguồn.
   - **`bmad-retrospective`** mở rộng từ "chỉ nghiệm thu epic" thành **cải thiện môi trường agent** trên mọi phạm vi (phiên, story, nhánh, PR, epic, dự án): chuyển ma sát thành automated check, `REVIEW.md`, `CONTRIBUTING.md`, `TESTING.md`, `GLOSSARY.md`, `AGENTS.md` (tiệm cận vai trò của `/retro` bên Matt Pocock).
   - **Git worktree, Multi-repo & Cross-skill rules (v7.1):** linked worktree tự đọc cấu hình `_bmad/` từ main checkout; nhiều repo chung workspace dùng `git config bmad.workspace <path>`; quy tắc áp cho nhiều skill đặt một chỗ ở `_bmad/custom/rules.toml` và `rules.user.toml`.

9. **Ba module mới tuỳ chọn (cài thêm qua `npx bmad-method -m ...`):**
   - **Toolsmith** (`bmad-toolsmith` — Smithy, `bmad-eval`): thay BMad Builder, biến thói quen/lỗi sửa lặp lại của team thành skill mới, tạo agent có bộ nhớ và chấm điểm skill bằng test scenario do người dùng duyệt.
   - **Creative** (`bmad-creative-agent-director` — Clio): thay CIS, hỗ trợ sáng tác, chuẩn bị bài nói chuyện hội nghị theo tốc độ nói và dựng slide tương tác.
   - **Founder** (`bmad-founder-agent-advisor` — Nadia): mới hoàn toàn, lập kế hoạch phỏng vấn khách hàng, kiểm thử giá, tính runway và tập gọi vốn với 5 persona nhà đầu tư (Pitch Room).

### 2.2. Bảng ánh xạ skill & file từ v6 sang v7

Rút trực tiếp từ `.agents/skills/bmod-method/help/v6-to-v7.md` và `retired.toml`:

| v6 (6.12.4) | v7 (7.3.0) |
|---|---|
| `bmad-help` + menu bộ cài | **`bmad`** (`bmad setup`, `bmad status`, `bmad update`, `bmad migrate`) |
| `bmad-product-brief`, `bmad-prfaq` | **Mary (`bmad-agent-analyst`)** trên `bmad-facilitate` |
| `bmad-prd` | **John (`bmad-agent-pm`)** trên `bmad-facilitate` (`prd-program`, `prd`, `prd-epic`) |
| `bmad-ux` | **Sally (`bmad-agent-ux-designer`)** trên `bmad-facilitate` (8 template UX & Brand) |
| `bmad-architecture` | **Winston (`bmad-agent-architect`)** trên `bmad-facilitate` (`arch-spine`, `arch-epic`, `arch-enterprise`…) |
| `bmad-spec`, `bmad-create-epics-and-stories`, `bmad-sprint-planning`, `bmad-correct-course` | **Sofia (`bmad-agent-po`)** — Intent-Spec Tree, slicing, Epic Inception, board, `REPLAN` |
| `epics.md` + `sprint-status.yaml` | Cây thư mục fractal (`program-*` / `initiative-*` / `epic-*`) + `tickets/tickets.toml` + `story-*.md` + `story-*-result.md` |
| `bmad-build`, `bmad-build-auto` | **Amelia (`bmad-agent-dev`)** (`BUILD`, `auto`, `ORCHESTRATE`…). Hai tên cũ bị **deprecate** |
| `bmad-qa-generate-e2e-tests` | Nghỉ hưu → action **`TEST`** của **Amelia (`bmad-agent-dev`)** |
| `bmad-ingest` (7.0–7.2) | Nghỉ hưu → **`bmad-distill`** |
| `bmad-builder` (v6) | Module **Toolsmith**: `bmad-toolsmith` + `bmad-eval` |

### 2.3. Nâng cấp trực tiếp từ v6 lên v7.3

Có thể nhảy thẳng từ v6.5–v6.12 lên v7.3 (không cần qua 7.0/7.1/7.2). Với dự án đang có tài liệu kế hoạch muốn giữ (nên hoàn tất epic hiện tại trước):

1. Sao lưu `_bmad/` và toàn bộ thư mục đầu ra (thường là `_bmad-output/`).
2. Cài Node.js 22+ và `uv`, chạy `npx bmad-method install` (chọn Core Tools + Method), rồi chạy `/bmad setup` trong công cụ AI.
3. Duyệt kế hoạch di chuyển dữ liệu (hoặc gọi `/bmad migrate method` nếu đã bỏ qua lúc setup): `migration-1.toml` đưa tài liệu v6 vào một initiative container, `migration-2.toml` lồng ticket vào `tickets/`. Kiểm tra một story đã xong và một story còn mở so với bản sao lưu, rồi hỏi `/bmad What's next?`.
4. Nếu muốn giữ nguyên v6.12 cho dự án cũ: dùng `npx bmad-method@6 install`.

---

## 3. Kiến trúc v7.3.0

### 3.1. Cấu trúc sau khi cài và sau khi chạy `/bmad setup`

```text
<repo>/
├── .agents/skills/                     ← mã nguồn skill (cài qua npx bmad-method / skills CLI)
│   ├── bmad/                           ← BMad Agent (router, setup, status, update, migrate)
│   ├── bmad-*/                         ← 22 skill của core-tools và method
│   ├── bmod-core-tools/                ← bản ghi module core-tools (bmod.toml, routing.toml, help/)
│   └── bmod-method/                    ← bản ghi module method (bmod.toml, routing.toml, roster.toml, 35 doc-templates/, scripts/tickets.py)
├── skills-lock.json                    ← bản ghi nguồn, commit và hash (dùng chung với Matt Pocock nếu cài chung)
├── _bmad/                              ← CHỈ sinh ra sau khi chạy `/bmad setup` trong dự án thật
│   ├── config.toml                     ← cấu hình dự án (commit)
│   ├── custom/                         ← override của team (commit) và cá nhân (*.user.toml, gitignore)
│   │   ├── config.toml, config.user.toml
│   │   ├── rules.toml, rules.user.toml ← quy tắc dùng chung cho nhiều skill khớp pattern
│   │   ├── <tên-skill>.toml, <tên-skill>.user.toml
│   │   ├── facilitate-templates/       ← mở rộng template tài liệu của riêng team
│   │   └── knowledge/*.md              ← tài liệu tham chiếu nội bộ được knowledge.py nạp theo nhu cầu
│   ├── scripts/                        ← script runtime (resolve_config, resolve_customization, roster…)
│   └── method/scripts/tickets.py       ← quản lý ticket tree, status, trace
└── _bmad-output/                       ← đầu ra (mặc định; đổi được trong config.toml)
```

### 3.2. Cấu hình và tuỳ biến theo tầng

- **Cấu hình trung tâm (4 tầng, tầng cao thắng):**
  1. `_bmad/custom/config.user.toml` (cá nhân, gitignore; linked worktree tự đọc fallback từ main checkout).
  2. `_bmad/custom/config.toml` (team, commit).
  3. `_bmad/config.toml` (sinh bởi `bmad setup`, commit).
  4. `<module>/bmod.toml` `[bmod.config_defaults]` (mặc định của module).
- **Tuỳ biến từng skill và quy tắc xuyên skill (5 tầng, tầng cao thắng):**
  1. `_bmad/custom/<skill>.user.toml` (cá nhân cho một skill).
  2. `_bmad/custom/rules.user.toml` (cá nhân áp cho nhiều skill khớp `match`).
  3. `_bmad/custom/<skill>.toml` (team cho một skill).
  4. `_bmad/custom/rules.toml` (team áp cho nhiều skill khớp `match`).
  5. `<skill>/customize.toml` (mặc định đi kèm skill).
- **Quy tắc gộp:** giá trị đơn thì tầng cao thắng; bảng gộp đệ quy; mảng bảng có `code`/`id` thì thay phần tử trùng khoá; mảng thường (`persistent_facts`, bước bổ sung) thì nối thêm từ thấp lên cao.
- Gọi **`bmad-customize`** để tạo, sửa, di chuyển override từ skill cũ sang skill mới (ví dụ từ `bmad-build` sang `bmad-agent-dev.toml`) hoặc kiểm tra lỗi TOML qua `resolve_customization.py --check`.
- **Worktree & Multi-repo:** linked Git worktree không có `_bmad/` riêng sẽ tự đọc cấu hình từ main checkout; nhiều repo chung một sản phẩm có thể chia sẻ workspace bằng `git config bmad.workspace <đường-dẫn>` (cấu hình tại từng repo vẫn được ưu tiên cao hơn; đặt `core.standalone = true` nếu muốn tách riêng một repo).

### 3.3. Sáu agent của module `method`

Định nghĩa trong `.agents/skills/bmod-method/roster.toml`. Mỗi agent giữ persona riêng, làm việc trong **phiên chat mới tách biệt** (ví dụ Sofia không chạy John/Sally/Winston nội tuyến mà dẫn bạn mở phiên mới với đúng chuyên gia):

| Agent | Vai | Sở hữu template (`bmod-method/doc-templates/`) & năng lực chính |
|---|---|---|
| 👩🏾‍🔬 **Mary** (`bmad-agent-analyst`) | Business Analyst | Tiền cam kết & phân tích: `brief`, `prfaq`, `brd`, `business-case`, `opportunity`, `narrative`, `charter`, `experiment`, `trigger-map`; kết hợp `bmad-deep-recon` và `bmad-project-context` |
| 👨🏼‍💼 **John** (`bmad-agent-pm`) | Product Manager | Đặc tả sản phẩm theo độ cao: `prd-program`, `prd`, `prd-epic`, `srs`, `pitch`, `launch`, `prototype-plan`, `charter`, `experiment` |
| 👩🏽‍💼 **Sofia** (`bmad-agent-po`) | Product Owner *(mới ở v7)* | **Intent-Spec Tree**: Minimal Altitude SOT, cắt Initiative → Epic → Story (`tickets/tickets.toml` + `story-*.md` EARS), Epic Inception, board (`tickets.py status`), kiểm tra phủ (`tickets.py trace`), đổi kế hoạch (`REPLAN`), kết nối tracker ngoài (Jira, Linear, GitHub Issues) |
| 👩🏿‍🎨 **Sally** (`bmad-agent-ux-designer`) | UX Designer | 8 template UX & Brand: `ux-system` (`DESIGN.md` + `EXPERIENCE.md`), `ux-epic`, `ux-quick`, `ux-audit`, `website-design`, `brand-identity`, `design-direction`, `trigger-map`; hỗ trợ mock HTML tương tác và cầu nối Google Stitch / Claude Design / Figma |
| 👷🏿‍♂️ **Winston** (`bmad-agent-architect`) | System Architect | 12 template kiến trúc: `arch-spine`, `arch-epic`, `arch-enterprise`, `solution-design`, `api-design`, `tech-evaluation`, `decision-record`, `migration-plan`, `production-readiness`, `security-review`, `postmortem`, `agent-readiness` |
| 👩🏻‍💻 **Amelia** (`bmad-agent-dev`) | Developer | Toàn bộ pha thực thi: `BUILD` (từ story/spec hoặc tự viết quick spec `spec-<slug>.md`), `auto` (không người), `ORCHESTRATE` (chạy song song trên nhiều Git worktree), `DEBUG`, `REFACTOR`, `SIMPLIFY`, `TEST` (black-box E2E/API/browser), xử lý PR comment, xuất `*-result.md`, review tích hợp (`none`/`low`/`medium`/`high`) |

### 3.4. Intent-Spec Tree và 4 độ cao (Altitudes)

| Độ cao | Phạm vi | Product | UX | Architecture / Thực thi |
|---|---|---|---|---|
| **0. Program** *(tuỳ chọn)* | Nhiều initiative phụ thuộc nhau | `narrative`/`charter` hoặc `prd-program`, `OKR-N`, `INIT-01`… | `ux-system` dùng chung (nếu cần) | `arch-enterprise` (chỉ khi có seam xuyên domain) |
| **1. Initiative** *(spine mỏng)* | ≥2 năng lực gắn kết | `prd`: bài toán, non-goals, `OKR-N` phân tầng, `INV-N`, `CAP-N` Capabilities Matrix | `ux-system`: `DESIGN.md` token, IA, accessibility | `arch-spine`: stack, seam, auth/tenancy, Contract Index |
| **2. Epic** *(just-in-time)* | 1 năng lực nhiều story | `prd-epic`: yêu cầu EARS `E0X-REQ-xx`, `INV-N`, Chunky Story Map | `ux-epic` (hoặc `ux-quick`): flow, state, microcopy, mockup | `arch-epic`: migration, payload, state flow bám code thật |
| **3. Story** *(đơn vị kiểm chứng)* | 1 lát cắt end-to-end | `story-<slug>.md`: mệnh đề EARS dẫn `E0X-REQ-xx`, `INV-N`, `OKR-N` (vẫn nhận GWT cũ) | Trỏ `EXPERIENCE.md#<mục>` & mockup trong `context:` | `story-<slug>-result.md` (Amelia): `status`, `baseline_revision`, `Verification & AC Proof`, `Review` |

**Nguyên lý *Coupling Test*:** nếu chưa chắc việc lớn tới đâu, bắt đầu ở độ cao nhẹ nhất (`Story` hoặc `Epic` độc lập). Nếu sau đó lộ ra phụ thuộc chéo, có thể nâng cấp không phải làm lại bằng cách lồng `epic-*` vào `initiative-*/tickets/`.

### 3.5. Các nguyên lý xuyên suốt

- **Adaptive Facilitation (`bmad-facilitate`):** hỗ trợ 3 nhịp (nói tự do, từng bước hoặc đi nhanh từ ghi chú sẵn có), đổi nhịp giữa chừng, giữ nguyên nguyên tắc *khai thác, không nghĩ thay* và định cỡ theo mức rủi ro.
- **Một phiên chat mới cho mỗi chuyên gia:** `routing.toml` quy định rõ không chạy lồng các agent trong cùng một context (ví dụ Sofia không tự đóng vai John/Sally/Winston).
- **Bằng chứng trên code thật:** Amelia tái hiện bug trên `HEAD` trước khi sửa, chạy check tự động + kiểm chứng biên ứng dụng và ghi kết quả vào `*-result.md` (ghi rõ `NOT VERIFIED` nếu chưa kiểm được). Không bao giờ tự `git push`.
- **Headless (`-H` / `--headless`) & `auto`:** hỗ trợ chạy tự động không hỏi (trả JSON 5 khoá khi xong hoặc dừng với `blocked` nếu thiếu dữ kiện/reviewer).

---

## 4. Flow chuẩn theo độ cao

Rút từ `.agents/skills/bmod-method/help/routing.toml`:

```mermaid
flowchart TD
    START([Ý tưởng / Bài toán]) --> SIZE{Phạm vi ảnh hưởng?}

    SIZE -- "Sửa nhỏ / 1 story rõ" --> DEV["Amelia (bmad-agent-dev)<br/>quick spec → BUILD / DEBUG / TEST"]
    SIZE -- "1 năng lực (Epic độc lập)" --> EPIC_PM["John (prd-epic) + Sally (ux-epic)<br/>+ Winston (arch-epic)"]
    SIZE -- "≥2 năng lực gắn kết (Initiative)" --> DISC["Khám phá (tuỳ chọn):<br/>brainstorming / forge-idea /<br/>party-mode / deep-recon / Mary"]

    DISC --> INIT["Initiative Spine:<br/>John (prd) + Sally (ux-system)<br/>+ Winston (arch-spine)"]
    INIT --> SOFIA_E["Sofia (bmad-agent-po)<br/>Cắt Initiative → các Epic mỏng"]
    SOFIA_E --> EPIC_PM

    EPIC_PM --> SOFIA_S["Sofia (bmad-agent-po)<br/>Epic Inception → cắt Refined Stories<br/>+ tickets.py trace"]
    SOFIA_S --> BUILD["Amelia (bmad-agent-dev)<br/>từng Story (chat mới) hoặc ORCHESTRATE epic"]
    BUILD --> CR["bmad-code-review (tuỳ chọn)<br/>low / medium / high"]
    BUILD --> RETRO["bmad-retrospective<br/>cải thiện check/rules + nghiệm thu epic"]
    CR --> RETRO
    RETRO --> CLOSE["Sofia đóng Epic"]

    BUILD -. "Yêu cầu đổi / bị chặn" .-> REPLAN["Sofia (REPLAN)<br/>đo blast radius → điều phối John/Sally/Winston"]
    REPLAN -.-> SOFIA_S
```

**Đường tắt:**
- Sửa 1 dòng, typo, config nhỏ: sửa trực tiếp, **không cần gọi skill**.
- Fix bug hoặc tính năng gọn một lát cắt: gọi thẳng **Amelia (`bmad-agent-dev`)** — ở chế độ tương tác, nếu chưa có spec cô tự phác `spec-<slug>.md` rồi hỏi duyệt/build; hoặc qua **Sofia** tạo 1 file lẻ trong `backlog/story-<slug>.md` nếu muốn theo dõi trên board.
- Có sẵn biên bản họp, tài liệu dài: dùng **`bmad-distill`** nén thành ghi chú có trích nguồn, hoặc **`bmad-deep-recon`** điều tra codebase/tài liệu trước khi đưa cho Mary, John hoặc Sofia.

---

## 5. Danh mục 25 skill đã cài

### 5.1. Module `core-tools` (12 skill)

| Skill | Vai trò |
|---|---|
| `bmad` | **BMad Agent** (thay `bmad-help`): router đọc `routing.toml` của mọi module, gợi ý bước tiếp theo, chạy `setup`, `status`, `update`, `migrate`, quản lý module và initiative đang mở |
| `bmad-facilitate` | **Adaptive Facilitation Engine**: động cơ viết, cập nhật và thẩm định tài liệu theo template (chế độ freeform, từng bước hoặc đi nhanh; sinh sơ đồ & bản xem trước HTML) |
| `bmad-brainstorming` | Phiên sinh ý tưởng do người dẫn (mở đầu bằng câu hỏi sáng tạo, chuyển linh hoạt giữa tự dẫn / cộng tác / gợi ý; xuất `ideas.md` có mục lục đánh số dòng và tóm tắt điều đã chọn) |
| `bmad-forge-idea` | Hỏi vặn một ý tưởng nửa vời với nhiều persona phản biện cho tới khi đứng vững hoặc loại bỏ có căn cứ, để lại bản ghi ngắn cho bước kế hoạch |
| `bmad-party-mode` | Bàn tròn nhiều persona tranh luận thẳng thắn (xem [mục 6](#6-party-mode)) |
| `bmad-advanced-elicitation` | Gõ **`AE`** (hoặc `AE direct`, `AE 3`) ngay sau một câu trả lời: đưa hai agent quen thuộc vào trao đổi ngắn để phản biện và đề xuất bản sửa trong cùng lượt |
| `bmad-deep-recon` | Điều tra câu hỏi sự thật có trích nguồn: codebase + lịch sử Git, sách/PDF, dữ liệu CSV/SQLite, báo cáo mâu thuẫn, nghiên cứu thị trường/kỹ thuật/đối thủ, ma trận so sánh phương án, hoặc soạn prompt nghiên cứu |
| `bmad-distill` | *(Mới ở v7, thay `bmad-ingest`)* Nén nguyên một nguồn hoặc nhiều nguồn (biên bản họp, thread, báo cáo) thành ghi chú cô đọng có trích đoạn gốc, đưa kết luận/quyết định/action lên đầu |
| `bmad-shard-pro` | *(Mới ở v7)* Chia tài liệu quá dài thành wiki / các mảnh dễ điều hướng cho agent mà không làm mất thông tin |
| `bmad-review` | Review diff, PR hoặc tài liệu bất kỳ theo các lens (`adversarial`, `edge-case-hunter`, `verification-gap`, `structure`, `prose`) khi người dùng chủ động yêu cầu "review" |
| `bmad-customize` | Viết và kiểm tra override TOML trong `_bmad/custom/` (từng skill, `rules.toml`, `config.toml`, mở rộng template, di chuyển override từ skill cũ) |
| `bmod-core-tools` | Bản ghi module `core-tools` (`bmod.toml`, `help/routing.toml`, `help/*.md`, `retired.toml`). **Không gọi trực tiếp** |

### 5.2. Module `method` (13 skill)

| Skill | Vai trò |
|---|---|
| `bmad-agent-analyst` | **Mary** — Business Analyst: nghiên cứu, business case, brief, PRFAQ, BRD, opportunity, narrative |
| `bmad-agent-pm` | **John** — Product Manager: PRD theo độ cao (`prd-program`, `prd`, `prd-epic`), SRS, pitch, prototype plan, launch plan |
| `bmad-agent-po` | **Sofia** — Product Owner *(mới ở v7)*: Intent-Spec Tree, cắt initiative/epic/story, Refined Stories (EARS), board, `tickets.py trace`, `REPLAN` |
| `bmad-agent-ux-designer` | **Sally** — UX Designer: bắt đầu từ UX-first (`trigger-map`), `brand-identity`, `DESIGN.md`/`EXPERIENCE.md`, `ux-epic`, `ux-audit`, `website-design`, cầu nối Figma/Stitch/Claude Design |
| `bmad-agent-architect` | **Winston** — System Architect: `arch-spine`, `arch-epic`, `arch-enterprise`, `solution-design`, `api-design`, `tech-evaluation`, ADR, `migration-plan`, `production-readiness`, `security-review`, `postmortem`, `agent-readiness` |
| `bmad-agent-dev` | **Amelia** — Developer *(tái thiết kế ở 7.3)*: `BUILD`, `auto`, `ORCHESTRATE` (đa worktree), `DEBUG`, `REFACTOR`, `SIMPLIFY`, `TEST` (E2E), xử lý PR comment, xuất `*-result.md`, review tích hợp (`none`/`low`/`medium`/`high`) |
| `bmad-code-review` | *(Viết lại ở 7.3)* Review độc lập PR (trên Git worktree tạm), nhánh, diff, thay đổi staged/uncommitted hoặc audit toàn repo theo đợt ở mức `low` / `medium` (mặc định) / `high`, hỗ trợ `review_model` riêng và chế độ `report-only` / `headless` |
| `bmad-walkthrough` | Hướng dẫn con người review từng bước một commit, PR, file hoặc thư mục |
| `bmad-project-context` | Thiết lập, tiếp nhận, làm mới, ghi pitfall (`record`) hoặc kiểm toán (`audit`) file `AGENTS.md` tinh gọn với các pointer kích hoạt theo ngữ cảnh |
| `bmad-retrospective` | *(Mở rộng ở v7)* Khai thác phiên, story, nhánh, PR, epic hoặc dự án đã xong để siết automated check, `REVIEW.md`, `CONTRIBUTING.md`, `TESTING.md`, `GLOSSARY.md`, `AGENTS.md` và ghi quyết định nghiệm thu epic; hỗ trợ `-H`/`--headless` |
| `bmad-build` | **Deprecated** (chuyển sang `bmad-agent-dev`). Chỉ dùng khi script gọi đích danh; sẽ thành shim rồi gỡ bỏ ở bản sau |
| `bmad-build-auto` | **Deprecated** (chuyển sang `bmad-agent-dev` chế độ `auto`). Chỉ dùng khi script/vòng lặp cũ gọi đích danh |
| `bmod-method` | Bản ghi module `method` (`bmod.toml`, `roster.toml`, `routing.toml`, 35 `doc-templates/`, `scripts/tickets.py`, `retired.toml`, `migration-*.toml`). **Không gọi trực tiếp** |

### 5.3. Ba module tuỳ chọn khác của BMAD v7 (không cài trong repo này)

Repo này chỉ cài `core-tools` + `method` để phục vụ vòng đời phát triển phần mềm (tương đương `core` + `bmm` trước đây). Khi cần, có thể cài thêm:

- **`toolsmith`** (`bmad-toolsmith` — Smithy, `bmad-eval`, `bmod-toolsmith`): xây dựng skill mới, tạo agent có bộ nhớ, di chuyển module v6 và chạy eval so sánh/chấm điểm theo ví dụ đã duyệt.
- **`creative`** (`bmad-creative-agent-director` — Clio): sáng tác, chuẩn bị bài nói chuyện hội nghị và dựng slide tương tác (8 template).
- **`founder`** (`bmad-founder-agent-advisor` — Nadia): chiến lược khởi nghiệp, phỏng vấn khách hàng, kiểm thử giá, tính runway và tập gọi vốn Pitch Room (17 template).

---

## 6. Party mode

`bmad-party-mode` dựng bàn tròn nhiều persona để tranh luận đánh đổi, soi bản nháp hoặc chạy nhóm tập trung giả lập. Mỗi lượt ghi rõ người nói kèm icon (`🎉` xuất hiện một lần mỗi tin), **để bất đồng tồn tại** và không tự kết luận thay người dùng.

- **Thành phần phòng:**
  - Mặc định lấy các agent đã cài (đọc từ `roster.toml` của các module; module `method` đi kèm sẵn nhóm **`product-team`** gồm Mary, John, Sally, Winston, Amelia với `memory = true`).
  - Hai nhóm dựng sẵn khác: **`code-review-crew`** (Vex, Grumbal, Boundary, Yui, Dana) và **`anti-consensus-club`** (Wildcard, Level, Killjoy, Splinter).
  - Có thể gọi đích danh một vài agent/vai mới trong câu lệnh, hoặc nhờ party mode tạo custom party lưu ở `_bmad/custom/` (team hoặc `.user.toml`).
- **Độc lập suy nghĩ:** mặc định một model nhập vai mọi giọng nên dễ ngả về đồng thuận; khi cần phản biện độc lập thật, yêu cầu **`"party mode with subagents"`** (tốn token hơn). Trên Claude Code còn có chế độ `agent-team`.
- **Bộ nhớ (Memory):** phòng mặc định ghi nhớ kết luận và điểm nổi bật ở `{output_folder}/party-mode/memories/`; nhóm dựng sẵn khởi đầu sạch; custom party nhớ khi bật `memory = true`. Xoá thư mục memory của phòng để làm mới.

---

## 7. Đầu ra nằm ở đâu

Mặc định nằm trong `{output_folder}/` (`_bmad-output/`):

```text
_bmad-output/
├── program-<slug>/                     # Altitude 0 (tuỳ chọn)
│   ├── program-<slug>.md
│   ├── prd-program-<slug>/, arch-enterprise-<slug>/
│   └── tickets/
│       ├── tickets.toml                # [[initiative]] (INIT-01…)
│       └── initiative-<slug>/          # Altitude 1 (hoặc đặt ngay gốc _bmad-output/)
│           ├── initiative-<slug>.md
│           ├── prd-<slug>/, ux-system-<slug>/, arch-spine-<slug>/
│           └── tickets/
│               ├── tickets.toml        # [[epic]] (E01…)
│               └── epic-<slug>/        # Altitude 2 (hoặc đặt ngay gốc _bmad-output/)
│                   ├── epic-<slug>.md
│                   ├── prd-epic-<slug>/, ux-epic-<slug>/, arch-epic-<slug>/
│                   ├── epic-<slug>-result.md        # khi ORCHESTRATE cả epic
│                   ├── epic-<slug>-retrospective.md
│                   └── tickets/
│                       ├── tickets.toml             # [[entry]] 1–2 câu
│                       ├── story-<slug>.md          # Refined Story (EARS)
│                       └── story-<slug>-result.md   # bằng chứng build & review cục bộ
├── backlog/                            # story lẻ độc lập (không cần initiative/epic)
├── brainstorming/                      # ideas.md có mục lục đánh số dòng
├── forge/                              # bản ghi từ bmad-forge-idea
├── party-mode/memories/                # bộ nhớ phòng party mode
└── distill-sources/                    # bản sao nguồn ngoài của bmad-distill
```

Ngoài `_bmad-output/`: `AGENTS.md` (khối do `bmad-project-context` quản lý) và `_bmad/custom/` (override TOML của `bmad-customize`).

---

## 8. Chạy trên các công cụ

Từ v7, BMAD xuất bản theo chuẩn mở Agent Skills (`.agents/skills/`), hỗ trợ hơn **70 công cụ AI** (`npx bmad-method --list-tools`):

| Công cụ | Cờ `--tools` | Thư mục skill | Ghi chú |
|---|---|---|---|
| Universal / Antigravity / Copilot / Codex / Cursor / Windsurf | `universal` (hoặc tên cụ thể) | `.agents/skills/` | Chuẩn dùng chung; repo này cài đích `universal` |
| Claude Code | `claude-code` | `.claude/skills/` | Đủ tính năng: subagent, `agent-team` của party mode |
| Kiro CLI | `kiro-cli` | `.kiro/skills/` | Chưa kiểm chứng thực tế trên v7 |

**Lưu ý khi thiếu subagent:** với `bmad-code-review` và review tích hợp của Amelia, nếu công cụ không có subagent thì chọn mức `low` (chạy nội tuyến); chế độ tương tác `medium`/`high` có thể xuất prompt để bạn chạy ở phiên riêng, còn chế độ chạy không người (`auto`/`headless`) sẽ dừng nếu không có subagent.

**Điều kiện chung:** Node.js **22+** (để cài/cập nhật) và **`uv`** (bắt buộc lúc chạy `bmad setup` và các skill có script Python).

---

## 9. Nhật ký cập nhật

### 2026-12-26: nâng cấp từ BMAD 6.12.4 lên 7.3.0

- Gỡ 29 skill v6 và thư mục `_bmad/` cũ (v6.12.4); cài mới BMAD **7.3.0** bằng `npx bmad-method@latest install -m method -t universal -y --no-telemetry`.
- **25 skill** thuộc 2 module `core-tools` (12) và `method` (13), được quản lý chung trong `skills-lock.json` cùng bộ Matt Pocock.
- Viết lại tài liệu tham chiếu, thêm mục [2. Những thay đổi lớn ở BMAD v7 (so với v6)](#2-những-thay-đổi-lớn-ở-bmad-v7-so-với-v6), cập nhật hướng dẫn nhập môn, tài liệu so sánh và case study.

### 2026-11-05: bản đầu, BMAD 6.12.4

- Chép từ bản cài ở `D:\Workspace\Tools` (cài bằng bộ cài chính thức cho `claude-code`, `antigravity-cli`, `kiro`; module `core` + `bmm`; `installShims: false`).
- 29 skill: 8 thuộc `core`, 21 thuộc `bmm` (trong đó có 5 agent).
- Viết tài liệu tham chiếu, onboarding cho PM/Techlead, so sánh với bộ Matt Pocock, case study 01.
