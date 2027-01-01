# BMAD Method và bộ Matt Pocock: khi nào dùng cái nào

So sánh [BMAD Method](../bmad-method/docs/bmad-method.md) **7.3.0** (`core-tools` + `method`, 25 skill) với [bộ skill Matt Pocock](../matt-pocock/docs/matt-pocock-skills.md) (repo nguồn 2026-12-23, commit `688f28b`, 39 skill). Người đọc chính là PM (Product Manager) và Techlead, có thêm phần trả lời cho dev.

**Cách làm:** đối chiếu mã nguồn `SKILL.md`, `bmod.toml` và `help/` của hai bộ. **Chưa chạy thử đối chứng** trên cùng một việc; chỗ nào là suy luận hoặc chưa kiểm chứng đều được ghi rõ. Khi có kết quả chạy thật, cập nhật vào case study và sửa tài liệu này.

---

## 1. Tóm tắt một đoạn

**BMAD v7** là một *hệ thống phát triển sản phẩm theo đội 6 chuyên gia* (Mary Analyst, John PM, **Sofia PO**, Sally UX, Winston Architect, Amelia Dev) chạy trên một engine tài liệu thống nhất (`bmad-facilitate`), một **Intent-Spec Tree** phân tầng có truy vết yêu cầu (`tickets.py trace`), và một developer agent hợp nhất (`bmad-agent-dev`: build, debug, test E2E, orchestrate đa worktree). Mạnh nhất ở **phần trước khi code, phối hợp nhiều vai và kiểm soát độ phủ yêu cầu**. **Matt Pocock** là *bộ dụng cụ nhỏ tự ghép*: phỏng vấn làm rõ, spec, ticket, TDD, review 2 trục, sửa bug khó, cải thiện kiến trúc và giữ ngữ cảnh gọn. Mạnh nhất ở **kỷ luật code hàng ngày, sửa bug khó và giữ codebase dễ cho agent**.

**BMAD v7 làm thay đổi cán cân gì so với v6?** Ở v6, BMAD chủ yếu mạnh trước khi code và còn rời rạc ở pha chia việc/code. Sang **v7.0–7.3**, BMAD đã bổ sung **Sofia (PO)** + truy vết EARS, gộp `BUILD`/`DEBUG`/`REFACTOR`/`SIMPLIFY`/`TEST`/`ORCHESTRATE` (đa worktree song song như `/implement-spec`) vào **Amelia**, viết lại **`bmad-code-review`** theo 3 mức effort + review PR trong worktree tạm, mở rộng **`bmad-retrospective`** sang cải thiện môi trường agent (gần `/retro`), và dùng chung chuẩn mở `.agents/skills/` + `skills-lock.json` với Matt Pocock.

Kết luận ngắn: **PM dùng BMAD. Techlead dùng BMAD cho kiến trúc, chia việc/truy vết và review PR lớn; giữ Matt Pocock cho domain glossary, refactor sâu và sửa bug khó. Dev mặc định dùng Matt Pocock (nhẹ, không cần `uv`), nhưng chuyển sang Amelia (`bmad-agent-dev`) rất mượt nếu dự án đã chạy Intent-Spec Tree của BMAD v7.** Chi tiết ở [mục 4](#4-nên-dùng-gì-theo-vai-và-loại-việc).

---

## 2. So sánh theo 6 tiêu chí

### 2.1. Phủ những giai đoạn nào

| Giai đoạn | BMAD v7.3.0 | Matt Pocock (`688f28b`) |
|---|---|---|
| Sinh ý tưởng | `bmad-brainstorming` (xuất `ideas.md` có mục lục + tóm tắt lựa chọn) | Không có |
| Phản biện ý tưởng | `bmad-forge-idea`, `bmad-party-mode`, `bmad-advanced-elicitation` (`AE`) | `/grilling` (`/grill-me`, `/grill-with-docs`) |
| Gom & xử lý tài liệu lớn | `bmad-distill` (nén có trích đoạn), `bmad-shard-pro` (tách không mất dữ liệu) | Không có |
| Nghiên cứu thị trường, đối thủ, codebase | `bmad-deep-recon` (web + codebase/Git + PDF/CSV/SQLite, có trích nguồn) | `/research` (tra nguồn gốc, thiên về kỹ thuật) |
| Brief, PRFAQ, PRD, Business Case | **Mary** & **John** trên `bmad-facilitate` (`brief`, `prfaq`, `brd`, `prd-program`/`prd`/`prd-epic`, `srs`…) | Không có; gần nhất là `/to-spec` |
| UX & Brand | **Sally** trên `bmad-facilitate` (8 template: `ux-system`, `ux-epic`, `ux-audit`, `brand-identity`, `trigger-map`…) | `/prototype` (code thử để trả lời một câu hỏi UI/logic) |
| Kiến trúc | **Winston** trên `bmad-facilitate` (`arch-spine`, `arch-epic`, `arch-enterprise`, `solution-design`, `api-design`, `migration-plan`, `security-review`, ADR…) | `/codebase-design` (deep module, seam), `/improve-codebase-architecture`, ADR qua `/domain-modeling` |
| Ngôn ngữ nghiệp vụ | Không có skill riêng (nhưng Amelia/retro có đọc/góp ý `GLOSSARY.md`) | `/domain-modeling` (`GLOSSARY.md` / `GLOSSARY-MAP.md` theo bounded context, ADR) |
| Chia việc & truy vết yêu cầu | **Sofia (`bmad-agent-po`)**: Intent-Spec Tree (`tickets.toml`, `story-*.md` EARS), `tickets.py trace` | `/to-tickets` (tracer bullet, có cạnh chặn) |
| Kiểm tra sẵn sàng, theo dõi tiến độ | `tickets.py trace` + `tickets.py status` (qua Sofia / `/bmad status`), đồng bộ tracker ngoài | Không có cổng readiness; dùng tracker cấu hình qua `/setup-matt-pocock-skills` |
| Code & chạy song song | **Amelia (`bmad-agent-dev`)**: `BUILD`, `auto`, `ORCHESTRATE` (đa worktree), `SIMPLIFY`, `REFACTOR`, xuất `*-result.md` | `/implement`, `/implement-spec` (đa worktree), `/tdd` |
| Bug khó | **Amelia (`DEBUG`)**: tái hiện trên `HEAD` tại seam triệu chứng + regression test | `/diagnosing-bugs` (kỷ luật 6 phase, 10 cách dựng feedback loop chặt trước khi đoán) |
| Bug và yêu cầu dồn đống | Không có | `/triage` |
| Review code / PR / Audit | `bmad-code-review` (`low`/`medium`/`high`, `review_model`, PR trong worktree tạm, audit cả repo), `bmad-review` (lens), `bmad-walkthrough` | `/code-review` (2 trục song song: Standards + Spec, phủ cả uncommitted work) |
| Test E2E | **Amelia (`TEST`)**: viết black-box E2E/API/browser test không đụng code sản phẩm | Không có |
| Thay đổi giữa chừng | **Sofia (`REPLAN`)**: đo blast radius và điều phối John/Sally/Winston | Không có |
| Nhìn lại & cải thiện môi trường agent | `bmad-retrospective` (phiên, story, nhánh, PR, epic, dự án → automated check, `REVIEW.md`, `AGENTS.md` + nghiệm thu epic) | `/retro` (theo phiên, cải thiện môi trường agent) |
| Việc quá lớn, còn mù mờ | Đi theo Intent-Spec Tree (Program/Initiative) + `bmad-deep-recon` | `/wayfinder` (bản đồ ticket quyết định, fog of war) |
| Chỉ dẫn cho agent | `bmad-project-context` (khối trong `AGENTS.md`) | `/writing-for-agents`, `/retro`, `/setup-matt-pocock-skills` |
| Bàn giao phiên & trợ lý dài hạn | Cây ticket + `*-result.md` + `bmad-distill` | `/handoff`, `/claude-handoff`, `/ea` (wiki lịch sử + delegate) |
| Học kỹ năng mới / Docs site / Factory | Module tuỳ chọn **Toolsmith** (`bmad-toolsmith`, `bmad-eval`), **Creative**, **Founder** | `/teach`, `perfect-docs`, `/software-factory`, `/loop-me`, `/wizard`, `/to-questionnaire`, `/pr` |

### 2.2. Triết lý

| | BMAD v7.3.0 | Matt Pocock (`688f28b`) |
|---|---|---|
| Đơn vị | **6 chuyên gia + hệ module `bmod`**: agent sở hữu nhóm template trên `bmad-facilitate`; router `/bmad` đọc `routing.toml` | **Skill nhỏ ghép được**: primitive (`grilling`, `tdd`, `code-review`) + flow ghép primitive; skill tên quen nhất chỉ là wrapper một dòng |
| Ai nghĩ | Agent huấn luyện theo nhịp linh hoạt (freeform / từng bước / nhanh), "không nghĩ thay" | Agent phỏng vấn theo vòng frontier, "fact là việc của agent, quyết định là của người" |
| Trạng thái | **Intent-Spec Tree** fractal trong `_bmad-output/` (`tickets.toml`, `story-*.md`, `*-result.md`), mỗi chuyên gia một phiên chat mới | File Markdown thường (spec, ticket, `GLOSSARY.md`, ADR), giữ liền mạch grill→spec→ticket rồi `/clear` giữa các ticket |
| Tuỳ biến | Hệ override TOML 4–5 lớp trong `_bmad/custom/`, **`rules.toml` xuyên skill**, kế thừa qua Git worktree & multi-repo workspace, mở rộng template, `bmad-customize` | Sửa thẳng file trong repo (`CLAUDE.md`/`AGENTS.md`, `docs/agents/`), `CODING_STANDARDS.md` cho `/code-review` |
| Phụ thuộc | Node 22+ (bộ cài) + **`uv`/Python** (bắt buộc cho `bmad setup` và script) | Node (`npx skills`) lúc cài; lúc chạy chủ yếu là Markdown |
| Độ "nặng" | Đã linh hoạt hơn nhờ nguyên lý **chọn độ cao thấp nhất** (việc nhỏ đi thẳng Amelia, không bắt qua PRD), nhưng đầy đủ vẫn tốn nhiều phiên và reviewer hơn | Nhẹ: một việc một skill, đi thẳng |

### 2.3. Sinh ra tài liệu gì, nằm ở đâu

| | BMAD v7.3.0 | Matt Pocock (`688f28b`) |
|---|---|---|
| Thư mục | Cây fractal trong `_bmad-output/` (`program-*` / `initiative-*` / `epic-*` / `backlog/`) và `_bmad/custom/` | Rải theo cấu hình: `.scratch/<feature>/` hoặc issue tracker thật, `GLOSSARY.md`/`GLOSSARY-MAP.md`, `docs/adr/` |
| Trước khi code | Brief, PRFAQ, `prd` (`CAP-N`, `OKR-N`, `INV-N`), `DESIGN.md`/`EXPERIENCE.md`, `arch-spine`/`arch-epic`, `tickets/tickets.toml`, `story-*.md` (EARS), báo cáo `deep-recon`, ghi chú `distill` | Spec, ticket có cạnh chặn, glossary, ADR, nhánh `prototype/<tên>`, `to-questionnaire-*.md` |
| Khi code | `story-<slug>-result.md` (hoặc `epic-<slug>-result.md`), `spec-<slug>.md` (quick spec), commit cục bộ | Commit, mô tả PR (`/pr`) |
| Người đọc | PM, PO, stakeholder, team nhiều vai (tài liệu sản phẩm + hợp đồng truy vết) | Dev và agent (tài liệu làm việc tinh gọn) |

### 2.4. Công sức, thời gian, token

| Việc | BMAD v7.3.0 | Matt Pocock (`688f28b`) |
|---|---|---|
| Sửa một bug nhỏ | Gọi thẳng **Amelia (`bmad-agent-dev`)** ở mức review `low` (hoặc `medium` mặc định), bỏ qua toàn bộ lớp PRD/epic | `/implement` hoặc `/tdd` trực tiếp, nhẹ hơn vì không chạy script `uv` và không sinh `*-result.md` |
| Một tính năng vừa | Amelia (quick spec → `BUILD` → review `medium` bằng reviewer tươi) | `/grill-with-docs` → `/implement` (TDD → commit → `/code-review` 2 trục) |
| Sản phẩm mới / Initiative nhiều epic | Đủ Intent-Spec Tree: nhiều phiên chuyên gia (Mary/John/Sally/Winston/Sofia), nhưng **chỉ làm chi tiết từng epic khi sắp chạy** (đỡ nặng hơn v6) | `/wayfinder` (hoặc `/grill-with-docs`) → `/to-spec` → `/to-tickets` → `/implement-spec`. Ít tài liệu sản phẩm hơn |
| Build song song nhiều story | Amelia `ORCHESTRATE` (mức `high` tốn ≥5 reviewer mỗi story + 5 reviewer tích hợp; nên dùng `medium` mỗi story) | `/implement-spec` (mỗi ticket 1 implementer worktree + 1 lượt `/code-review` ở cuối) |
| Phản biện ý tưởng | `party-mode` mặc định một model (rẻ); `with subagents` tốn hơn; `AE` gọn nhất trong cùng phiên | `/grill-me` một model |

Ước lượng trên dựa vào số bước và số subagent trong mã nguồn, **chưa đo token thật**.

### 2.5. Có khớp với Agile Scrum không

Quy trình chuẩn của tài liệu này là **Agile Scrum**: backlog và sprint quản lý trên tracker của team; Techlead làm rõ requirement với customer và BA; story có AC; dev tạo MR, Techlead review.

Cả hai bộ đều **không quản lý nhịp sprint** (không có sprint theo tuần, ước lượng story point, velocity hay Scrum Master). Tuy nhiên, BMAD v7 đã tiến sát Scrum hơn hẳn nhờ **Sofia (PO)**, EARS AC và đồng bộ tracker ngoài. Bảng chi tiết từng hoạt động của BMAD v7 nằm ở [mục 6 của onboarding](../bmad-method/docs/bmad-method-onboarding.md#6-bmad-v7-trong-agile-scrum).

| Hoạt động Scrum | BMAD v7.3.0 | Matt Pocock (`688f28b`) |
|---|---|---|
| Nhận requirement từ customer/BA vào backlog | **Rất mạnh**: `bmad-distill` nén biên bản/email; Mary (`brd`/`brief`) hoặc John (`prd`); `bmad-deep-recon` đối chiếu tài liệu mâu thuẫn | `/to-questionnaire` soạn bảng hỏi gửi customer/BA; `/domain-modeling` dựng glossary thuật ngữ nghiệp vụ |
| Backlog Refinement | **Rất mạnh**: `forge-idea`, `party-mode`, `AE`, Sofia viết Refined Stories (EARS), `bmad-review` soát AC | `/grilling` phỏng vấn làm rõ |
| Story có AC & truy vết | **Rất khớp**: mệnh đề EARS dẫn `E0X-REQ-xx`, `INV-N`, `OKR-N`; `tickets.py trace` kiểm tra độ phủ tất định | `/to-tickets` chia tracer bullet có cạnh chặn; ít chú trọng ma trận truy vết hơn |
| Definition of Ready | **Có**: `tickets.py trace` + Epic Inception (John/Sally/Winston/Sofia) | Không có |
| Sprint Planning, ước lượng | Làm trên tracker; Sofia có thể kết nối Jira / Linear / GitHub Issues | Làm trên tracker; `/setup-matt-pocock-skills` kết nối GitHub / GitLab / local |
| Code trong sprint | **Amelia (`bmad-agent-dev`)**: `BUILD`, `DEBUG`, `TEST`, `ORCHESTRATE`; xuất `*-result.md` | `/implement`, `/implement-spec`, `/tdd`, `/diagnosing-bugs` |
| Không tự push, dev tự tạo MR | **Khớp**: Amelia chỉ commit cục bộ (hoặc `commit = "none"`), không bao giờ tự push | **Khớp**: `/implement` commit cục bộ (trước review), không tự push |
| Review MR, Definition of Done | **`bmad-code-review`** (review PR trong worktree tạm, `low`/`medium`/`high`, `review_model`), `bmad-walkthrough`, `bmad-review` | `/code-review` (2 trục Standards + Spec, phủ cả uncommitted work) |
| Dự án chỉ có unit test hoặc không có test | Amelia vẫn chạy (ghi `NOT VERIFIED` phần chưa kiểm); action `TEST` tự viết black-box E2E | `/tdd` cần chạy được test |
| Retrospective | `bmad-retrospective` chạy được theo **phiên, nhánh, PR hoặc epic**, vừa cải thiện check/rules vừa nghiệm thu epic | `/retro` theo **phiên làm việc**, tập trung cải thiện môi trường agent |
| Đổi scope giữa sprint | **Sofia (`REPLAN`)**: đo blast radius và điều phối cập nhật tài liệu gốc | Không có |
| Máy làm việc | Cần Node 22+ và **`uv`/Python** trên mọi máy chạy skill | Không cần runtime ngoài khi chạy |

### 2.6. Chạy trên Claude Code, Copilot, Antigravity, Kiro

Ngữ cảnh dùng: **Kiro** cho công việc chung trong team; **Claude Code và Antigravity** cho việc cá nhân. Copilot giữ trong bảng để tham khảo.

| Công cụ | BMAD v7.3.0 | Matt Pocock (`688f28b`) |
|---|---|---|
| Chuẩn cài đặt | **Chung chuẩn `.agents/skills/` + `skills-lock.json`**, hỗ trợ 70+ công cụ (`npx bmad-method --list-tools`) | Cùng chuẩn `.agents/skills/` + `skills-lock.json` (hoặc plugin) |
| Claude Code | Có (`-t claude-code` → `.claude/skills/`), đủ subagent và `agent-team` | Có (`npx skills -a claude-code` hoặc plugin) |
| GitHub Copilot | Có (`-t github-copilot` hoặc `universal` → `.agents/skills/`). Thiếu subagent thì dùng review `low`. **Chưa kiểm chứng** | Có (`npx skills -a github-copilot` hoặc plugin) |
| Antigravity | Có (`-t antigravity` / `universal` → `.agents/skills/`). **Chưa kiểm chứng** | Đọc `.agents/skills/` thì thấy. **Chưa kiểm chứng** |
| Kiro | `.kiro/skills/` cho IDE + CLI (CLI ≥ 3.7.1 đọc thêm `.agents/skills/`); `config_utils.py` của BMAD chưa có `.kiro/skills` nên dùng symlink hoặc truyền `--root .kiro/skills`. Kiro bỏ qua `disable-model-invocation` nên cần lọc skill và cô lập bằng Custom Agents | `.kiro/skills/` cho IDE + CLI (CLI ≥ 3.7.1 đọc thêm `.agents/skills/`); Kiro bỏ qua `disable-model-invocation` nên cần lọc skill xung đột với Kiro Specs |
| Điều kiện chung | Node 22+ và **`uv`/Python** | Không |
| Skill chỉ cho một công cụ | `agent-team` (Claude Code) | `git-guardrails-claude-code`, `claude-handoff` |

> **Dùng Kiro (Spec-Driven chủ đạo) trong ngân hàng / doanh nghiệp?** Xem kiến trúc tích hợp 3 tầng, phân loại đủ 64 skill, 5 playbook và cấu hình bảo mật mẫu tại [`kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md`](../kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md).

---

## 3. Điểm mạnh riêng, không bộ nào thay được bộ kia

Đối chiếu theo từng tình huống cụ thể (14 case study của bộ Matt Pocock): xem [case-study-matt-pocock-voi-bmad.md](./case-study-matt-pocock-voi-bmad.md).

**Chỉ BMAD v7 có:**

- Phản biện đa góc nhìn với nhiều persona (`party-mode`, `forge-idea`, `AE` hai agent phản biện ngắn).
- Hệ sinh thái tài liệu sản phẩm & kỹ thuật thống nhất qua `bmad-facilitate` (35 template của `method` từ Brief, PRFAQ, PRD phân tầng, 8 template UX/Brand, đến 12 template kiến trúc/migration/security).
- **Sofia (PO)** + **Intent-Spec Tree** + EARS + `tickets.py trace` + **`REPLAN`** khi đổi scope giữa chừng.
- `bmad-distill` (nén nguồn dài có trích đoạn), `bmad-shard-pro` (tách tài liệu không mất dữ liệu), `bmad-deep-recon` đọc cả codebase/Git/PDF/CSV/SQLite.
- `bmad-code-review` review PR trong Git worktree tạm, chọn `review_model`, audit cả repo theo đợt; Amelia `TEST` viết black-box E2E.
- Hệ module mở rộng (`toolsmith` + `bmad-eval`, `creative`, `founder`) và `rules.toml` dùng chung xuyên repo/worktree.

**Chỉ Matt Pocock có:**

- `/diagnosing-bugs`: kỷ luật 6 phase với 10 cách dựng feedback loop chặt trước khi đưa giả thuyết (sâu hơn chế độ `DEBUG` của Amelia cho bug chập chờn/hiệu năng).
- `/triage` cho bug và yêu cầu bên ngoài dồn đống.
- `/domain-modeling` (kỷ luật chủ động chất vấn thuật ngữ, `GLOSSARY.md` / `GLOSSARY-MAP.md` theo bounded context, ADR) và `/codebase-design` + `/improve-codebase-architecture` (deep module, deletion test, *design it twice*, báo cáo HTML).
- `/wayfinder` cho việc mù mờ nhiều quyết định phụ thuộc chưa rõ hình dạng (fog of war).
- `/teach` (dạy học nhiều phiên), `/to-questionnaire` (soạn bảng hỏi gửi người ngoài), `/wizard` (sinh bash wizard cho bước thủ công), `/pr` (mô tả PR chuẩn), `/loop-me`, `/handoff`, `perfect-docs`, `software-factory`.
- Không đòi hỏi `uv`/Python lúc chạy.

---

## 4. Nên dùng gì, theo vai và loại việc

| Vai | Loại việc | Nên dùng | Ghi chú |
|---|---|---|---|
| PM | Ý tưởng mới, còn mơ hồ | **BMAD**: `bmad-brainstorming` → `bmad-forge-idea` | Matt `/grill-me` đủ dùng nếu chỉ cần làm rõ nhanh |
| PM | Phản biện chéo trước khi viết PRD | **BMAD**: `bmad-party-mode` (subagent) → `bmad-forge-idea` | Xem case study 01 |
| PM | Viết hoặc thẩm định Brief, PRFAQ, PRD, UX | **BMAD**: Mary, John, Sally trên `bmad-facilitate` | Matt không có tương đương |
| PM | Gom biên bản họp dài, nghiên cứu thị trường/đối thủ | **BMAD**: `bmad-distill`, `bmad-deep-recon` | |
| PM | Tính năng nhỏ trong sản phẩm đang chạy | **Matt**: `/grill-with-docs` → `/to-spec` (hoặc **BMAD** John `prd-epic`) | Matt nhẹ hơn khi không cần Intent-Spec Tree |
| Techlead | Kiến trúc cho sản phẩm / module / migration / security | **BMAD**: Winston (`arch-spine`, `arch-epic`, `migration-plan`, `security-review`…) | Kết hợp Matt `/domain-modeling` cho glossary |
| Techlead | Chia việc & kiểm soát độ phủ yêu cầu cho team | **BMAD**: Sofia (`bmad-agent-po`) + `tickets.py trace` | Matt `/to-tickets` nhẹ hơn khi không có PRD |
| Techlead | Review MR / PR lớn hoặc audit codebase | **BMAD**: `bmad-code-review` (PR worktree tạm, `medium`/`high`) + `bmad-walkthrough`; **Matt**: `/code-review` cho review nhanh 2 trục Standards + Spec | BMAD v7 đã rất mạnh ở review PR & audit |
| Techlead | Dự án có sẵn, không có tài liệu | **Cả hai**: `bmad-deep-recon` (codebase/Git) + `bmad-project-context` + Winston `arch-spine`; Matt `/domain-modeling` + `/improve-codebase-architecture` | Xem case study 01 |
| Techlead | Thay đổi lớn giữa sprint | **BMAD**: Sofia (`REPLAN`) | |
| Techlead | Việc quá lớn, chưa thấy đường | **Matt**: `/wayfinder` | BMAD đi từ Program/Initiative khi đã rõ hướng hơn |
| Dev | Ticket nhỏ, bug thường | **Matt**: `/implement` (hoặc `/tdd`); **BMAD**: Amelia `BUILD` (review `low`/`medium`) | Matt nhẹ hơn, không cần `uv` |
| Dev | Bug khó, chập chờn, hiệu năng | **Matt**: `/diagnosing-bugs` | Amelia `DEBUG` dùng được cho bug rõ hơn, nhưng chưa sâu bằng `/diagnosing-bugs` |
| Dev | Story từ kế hoạch BMAD v7 (hoặc chạy song song cả epic) | **BMAD**: Amelia (`bmad-agent-dev`: `BUILD` / `ORCHESTRATE` / `TEST`) | Tự đọc `context:` trong ticket, chạy check, xuất `*-result.md` |
| Dev | Tự review trước khi gửi MR | **Matt**: `/code-review` (phủ cả uncommitted work) hoặc **BMAD**: `bmad-code-review` | |
| Dev | Refactor sâu, thiết kế deep module | **Matt**: `/improve-codebase-architecture`, `/codebase-design` (kết hợp Amelia `REFACTOR`/`SIMPLIFY` nếu đang dùng BMAD) | |

### Riêng câu hỏi "dev nên dùng cái nào"

- **Mặc định vẫn nên dùng Matt Pocock** khi team dùng tracker độc lập (không chạy Intent-Spec Tree của BMAD), cần các kỷ luật dev sâu (sửa bug khó, triage, deep module, glossary), và không muốn cài `uv`/Python trên mọi máy dev.
- **Chuyển sang Amelia (`bmad-agent-dev`) của BMAD v7 khi** dự án đã lên kế hoạch bằng BMAD v7 (có `story-*.md` EARS, `tickets.py trace`), hoặc muốn dùng bộ khả năng tích hợp mới của 7.3: `ORCHESTRATE` đa worktree, `TEST` viết E2E, `*-result.md` lưu bằng chứng AC, và thang review `none`/`low`/`medium`/`high` có `review_model` riêng.

---

## 5. Kết hợp hai bộ

Cách kết hợp đề xuất: **BMAD v7 cho phần lên kế hoạch, truy vết và review PR lớn; Matt Pocock cho kỷ luật code, sửa bug khó và giữ codebase khoẻ.**

```mermaid
flowchart TD
    subgraph "Repo tài liệu (PM, PO, Techlead) — cài BMAD v7"
      A["forge-idea / party-mode / distill"] --> B["Mary / John (PRD) + Sally (UX)"]
      B --> C["Winston (arch-spine / arch-epic)"]
      C --> D["Sofia (Intent-Spec Tree + EARS Stories + trace)"]
    end
    subgraph "Repo code (Dev) — cài Matt Pocock"
      F["/implement hoặc /tdd (hoặc /diagnosing-bugs)"] --> G["/code-review"] --> H(["MR → Leader"])
    end
    D -- "Refined Story (EARS, INV-N, OKR-N)<br/>+ AD-n liên quan" --> F
```

**Chỗ bàn giao:** một `story-<slug>.md` (EARS + `INV-N` + `context:`) kèm các quyết định kiến trúc (`AD-n`) liên quan. Đưa vào ticket trên tracker; dev dùng ticket đó làm đầu vào cho `/implement`, và `/code-review` dùng nó làm trục Spec.

**Vì sao vẫn nên tách repo** (hoặc cẩn thận khi cài chung):

- Từ v7, cả hai bộ đều cài vào `.agents/skills/` và dùng chung `skills-lock.json`, nên cài chung về mặt kỹ thuật rất dễ, nhưng **dễ trùng ý định kích hoạt**:
  - `bmad-agent-dev` (Amelia) có description bao phủ gần như mọi việc code/bugfix/refactor/test; để chung với `/implement` hay `/diagnosing-bugs` thì agent dễ chọn nhầm (đặc biệt trên công cụ bỏ qua `disable-model-invocation`).
  - Hai bộ cùng có review (`bmad-code-review`, `bmad-review`, `/code-review`) và retro (`bmad-retrospective`, `/retro` — ở v7 hai cái này còn rất giống mục tiêu).
  - Đầu ra BMAD (`_bmad-output/`) vẫn thiên về tài liệu sản phẩm và cây ticket, hợp repo tài liệu hoặc một workspace tách biệt hơn.
- Nếu vẫn để chung một repo (như repo tra cứu này): luôn gọi skill bằng **tên đầy đủ** (`/implement`, `/bmad-agent-dev`, `/code-review`, `/bmad-code-review`).
- Nếu dùng **Kiro (Spec-Driven chủ đạo)** làm trục thực thi duy nhất (ví dụ môi trường ngân hàng / doanh nghiệp), không chạy song song `.scratch/` hay `_bmad-output/.../tickets.toml` trong repo code — xem hướng dẫn đầy đủ tại [`kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md`](../kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md).

---

## 6. Việc cần kiểm chứng khi chạy thật

- [ ] Party mode mặc định và `with subagents` khác nhau thế nào về chất lượng phản biện và token (case study 01).
- [ ] **Ưu tiên:** BMAD v7.3 trên Kiro (`-t kiro-cli` → `.kiro/skills/`): skill có được nhận, `/bmad setup` và `uv` có chạy trơn, subagent có chạy, có đụng với spec của Kiro không.
- [ ] BMAD v7.3 trên Antigravity (việc cá nhân, đọc từ `.agents/skills/`).
- [ ] BMAD v7.3 trên Copilot khi đọc từ `.agents/skills/` (nhất là mức review `low` vs `medium`).
- [ ] Matt Pocock trên Kiro (đặc biệt: Kiro có bỏ qua `disable-model-invocation` không) và Antigravity.
- [ ] Cài chung BMAD v7 và Matt Pocock trong một repo code thật có làm agent gọi nhầm `bmad-agent-dev` / `bmad-code-review` / `bmad-retrospective` không.
- [ ] So sánh token và chất lượng thực tế: Amelia `ORCHESTRATE` (`medium`) so với `/implement-spec`; Amelia `DEBUG` so với `/diagnosing-bugs`.
