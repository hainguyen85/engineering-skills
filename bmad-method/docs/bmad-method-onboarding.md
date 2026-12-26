# BMAD Method v7: nhập môn cho PM và Techlead

Trong bộ tài liệu này, **PM là Product Manager** (vai John trong BMAD), không phải Project Manager. Từ BMAD v7, vai quản lý backlog, cắt epic/story, kiểm tra độ phủ và đổi kế hoạch khi gặp biến động được giao riêng cho **Sofia — Product Owner (`bmad-agent-po`)**.

Tài liệu này giúp PM và Techlead bắt đầu dùng [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) bản **7.3.0** trong khoảng một buổi. Cần tra chi tiết từng skill hoặc toàn bộ thay đổi của v7 so với v6 thì xem [tài liệu tham chiếu](./bmad-method.md). Đang dùng bộ Matt Pocock và muốn biết nên chọn bộ nào thì xem [so sánh](../../docs/so-sanh-voi-matt-pocock.md).

---

## 1. BMAD v7 là gì, có gì mới đáng chú ý

BMAD là bộ skill cho AI coding agent (Claude Code, Antigravity, Kiro, Copilot, Cursor…), mô phỏng một đội sản phẩm **6 chuyên gia**: Mary (Analyst), John (PM), **Sofia (PO)**, Sally (UX), Winston (Architect), Amelia (Dev).

Phần mạnh nhất với PM và Techlead vẫn nằm ở **trước khi code**, nhưng từ v7, phần **chia việc, truy vết yêu cầu, code và review** cũng đã được tái thiết kế hoàn toàn cho làm việc nhóm:

- **Tự phản biện ý tưởng khi đổi ý còn rẻ:** `bmad-brainstorming`, `bmad-forge-idea`, `bmad-party-mode`, `bmad-advanced-elicitation` (`AE`).
- **Viết tài liệu sản phẩm và kiến trúc qua một engine thống nhất (`bmad-facilitate`):** thay vì hàng chục skill rời rạc, bạn gọi đúng chuyên gia (Mary, John, Sally, Winston) và chọn template phù hợp (35 template trong module `method`).
- **Tổ chức việc theo cây phân tầng (*Intent-Spec Tree*) và truy vết EARS:** Sofia quản lý cây `Program → Initiative → Epic → Story`, gán mã yêu cầu (`E01-REQ-01`), ràng buộc (`INV-N`), mục tiêu phân tầng (`OKR-N`) và kiểm tra độ phủ bằng `tickets.py trace`.
- **Điểm đổi lớn cho người từng dùng v6:** `bmad-help` thành `bmad`; `bmad-prd`, `bmad-ux`, `bmad-architecture`, `bmad-spec`, `bmad-sprint-planning`, `bmad-correct-course`, `bmad-qa-generate-e2e-tests` đều đã gộp vào 6 agent; `bmad-build` / `bmad-build-auto` bị deprecate và gộp vào Amelia (`bmad-agent-dev`); `bmad-code-review` được viết lại với 3 mức effort (`low` / `medium` / `high`). Chi tiết xem [mục 2 của tài liệu tham chiếu](./bmad-method.md#2-những-thay-đổi-lớn-ở-bmad-v7-so-với-v6).

---

## 2. Cài đặt (2 bước)

**Cần có:** Node.js **22+**, **`uv`** (bắt buộc để chạy `bmad setup` và các script Python), git.

**Bước 1 — Cài skill vào repo:**

```bash
cd <repo của bạn>
npx bmad-method install
# hoặc không hỏi tương tác (cài Core Tools + Method vào .agents/skills):
npx bmad-method install -m method -t universal -y
```

Bộ cài tải module `core-tools` và `method` theo chuẩn mở Agent Skills (`.agents/skills/` + `skills-lock.json`). Khác với v6, bước này **chưa** tạo thư mục `_bmad/`.

**Bước 2 — Chạy setup trong công cụ AI:**

Mở công cụ AI (Claude Code, Antigravity, Kiro…) tại repo đó và gõ:

```text
/bmad setup
```

BMad Agent sẽ hỏi gọn các thiết lập dự án (tên, ngôn ngữ giao tiếp, ngôn ngữ tài liệu — đặt `Vietnamese` nếu muốn tài liệu tiếng Việt, cấu trúc monorepo/polyrepo, design system nếu có) và tạo `_bmad/config.toml`. Từ đây, hỏi `/bmad What's next?` bất kỳ lúc nào để xem bước tiếp theo.

**Đặt BMAD ở đâu?** Mọi đầu ra nằm trong `_bmad-output/` của repo đang mở. PM và Techlead có thể cài BMAD ở **repo tài liệu riêng**, hoặc dùng chung workspace multi-repo (từ v7.1: `git config bmad.workspace <đường-dẫn>` để nhiều repo dùng chung luật `_bmad/custom/rules.toml`). Xem thêm [mục 5 của tài liệu so sánh](../../docs/so-sanh-voi-matt-pocock.md#5-kết-hợp-hai-bộ).

---

## 3. Năm điều cần nắm trước khi dùng

1. **Gọi đúng chuyên gia, mỗi chuyên gia một phiên chat mới.** Mary (phân tích/brief/PRFAQ), John (PRD), Sally (UX), Winston (kiến trúc), Sofia (cây ticket/cắt story/replan), Amelia (code/debug/test). Không nhồi nhiều vai vào cùng một phiên; Sofia sẽ không tự đóng vai John hay Winston mà nhắc bạn mở phiên mới với đúng người.
2. **`/bmad` là la bàn kiêm quản trị.** Thay thế `bmad-help` cũ: đọc trạng thái cây ticket và các module đã cài, chỉ ra bước tiếp theo, đồng thời chạy `bmad setup`, `bmad status`, `bmad update`, `bmad migrate`.
3. **Chọn độ cao (*altitude*) thấp nhất đủ chứa phạm vi ảnh hưởng.** Việc nhỏ gọn: đi thẳng **Amelia** (hoặc 1 story lẻ trong `backlog/`). Một năng lực nhiều story: làm **Epic** độc lập (`prd-epic`). Nhiều năng lực gắn kết nhau: lập **Initiative** (`prd` mỏng + `ux-system` + `arch-spine`), rồi cắt ra từng epic và chỉ làm chi tiết từng epic khi sắp bắt đầu (*just-in-time*). Không phải dự án nào cũng đi từ trên cùng.
4. **Dùng `AE` khi thấy bản nháp còn mỏng.** Gõ `AE` (hoặc `AE direct`, `AE 3`) ngay sau một câu trả lời của agent trong cùng phiên chat: `bmad-advanced-elicitation` đưa hai agent vào phản biện ngắn và đề xuất bản sửa ngay trong cùng lượt.
5. **Tuỳ biến một chỗ trong `_bmad/custom/`.** Luật áp cho nhiều skill đặt ở `_bmad/custom/rules.toml` (team) và `rules.user.toml` (cá nhân); linked Git worktree tự kế thừa cấu hình từ main checkout. Gọi `bmad-customize` để sửa an toàn thay vì viết tay TOML.

---

## 4. Flow của PM: từ ý tưởng đến PRD

```mermaid
flowchart TD
    I([Ý tưởng / Dữ liệu thô]) --> D{Cần gom tài liệu hay nghiên cứu trước?}
    D -- "Biên bản, thread dài" --> DIS[bmad-distill]
    D -- "Cần số liệu / codebase" --> DR[bmad-deep-recon]
    D -- "Chưa rõ, cần nhiều ý" --> BS[bmad-brainstorming]
    D -- "Có ý, cần thử độ vững" --> FI[bmad-forge-idea]
    DIS & DR & BS --> FI
    FI --> PM{Cần nhiều góc nhìn tranh luận?}
    PM -- Có --> PA[bmad-party-mode]
    PM -- Không --> BR
    PA --> BR["Mary (bmad-agent-analyst)<br/>brief / prfaq / business-case"]
    BR --> PRD["John (bmad-agent-pm)<br/>prd (Initiative) hoặc prd-epic (Epic)"]
    PRD --> UX["Sally (bmad-agent-ux-designer)<br/>ux-system / ux-epic (khi UI quan trọng)"]
    PRD & UX --> H([Chuyển sang Techlead & Sofia])
```

### Bước 1: gom dữ kiện, mở rộng và phản biện ý tưởng

| Bạn đang ở đâu | Dùng | Ra gì |
|---|---|---|
| Có biên bản họp, email, báo cáo dài cần rút gọn | `bmad-distill` | Ghi chú cô đọng có trích đoạn nguồn, đưa kết luận & action lên đầu |
| Cần số liệu thị trường, đối thủ, domain, hoặc lần lịch sử codebase/PDF/CSV | `bmad-deep-recon` | Báo cáo có trích nguồn, nêu rõ điểm mâu thuẫn giữa các nguồn |
| Mới có chủ đề, cần nhiều hướng | `bmad-brainstorming` | `ideas.md` có mục lục đánh số dòng và tóm tắt **chọn gì, vì sao** |
| Có một ý tưởng, muốn biết nó có đứng vững không | `bmad-forge-idea` | Bản ghi ngắn những gì trụ vững (để bước sau xây tiếp) hoặc lý do loại bỏ |
| Muốn nhiều chuyên gia cùng soi | `bmad-party-mode` | Cuộc tranh luận mở; không tự tổng kết hộ |

**`bmad-brainstorming` hay `bmad-forge-idea`?** Hai skill đi ngược chiều nhau: brainstorming **mở rộng** (mở đầu bằng một câu hỏi sáng tạo, bạn có thể dẫn dắt, trao đổi qua lại hoặc nhờ gợi ý), còn forge-idea **thu hẹp** (hỏi vặn một ý tưởng cụ thể bằng nhiều góc nhìn cho đến khi dám làm hoặc dám bỏ). Thường dùng nối tiếp: brainstorming chọn 1–2 hướng, rồi forge-idea soi từng hướng.

**`bmad-forge-idea` hay `bmad-party-mode`?** `forge-idea` là cuộc thẩm vấn có kết luận để chuyển sang bước tiếp; `party-mode` là cuộc họp mở để tìm điểm mù chưa nghĩ tới. Gợi ý: dùng party mode để **tìm** điểm yếu, rồi dùng forge-idea để **chốt** từng điểm (xem [case study 01](../case-studies/01-danh-gia-cheo-y-tuong-bang-party-mode.md)).

### Bước 2: viết Brief / PRFAQ / Business Case (tuỳ chọn)

Gọi **Mary (`bmad-agent-analyst`)**. Mary chạy trên engine `bmad-facilitate` với nhóm template tiền cam kết:
- `brief`: ngắn gọn 1–2 trang, hợp khi đã nghiêng về làm;
- `prfaq`: Working Backwards của Amazon (viết thông cáo báo chí + FAQ khách hàng/nội bộ trước), hợp khi cần thuyết phục tài trợ;
- `business-case`, `opportunity`, `brd`, `narrative`: tuỳ bối cảnh tổ chức.

### Bước 3: viết PRD theo đúng độ cao

Gọi **John (`bmad-agent-pm`)**:
- **Một năng lực gọn (Epic độc lập):** dùng template `prd-epic` — tạo yêu cầu chi tiết theo mẫu **EARS** (`E01-REQ-01`), ràng buộc bất biến (`INV-N`), mục tiêu `OKR-N` và bản đồ story.
- **Nhiều năng lực gắn kết (Initiative):** dùng template `prd` — giữ **spine mỏng** (bài toán, non-goals, `OKR-N` phân tầng *Passable / Good / Excellent*, `INV-N`, và bảng **Capabilities Matrix** `CAP-N` ánh xạ sang từng epic), đẩy chi tiết từng epic sang lúc sắp làm epic đó.

Trong lúc viết trên `bmad-facilitate`, bạn có thể đổi nhịp tự do (nói tự do / từng bước / đi nhanh từ ghi chú sẵn có) và gõ **`AE`** bất kỳ lúc nào để hai agent phản biện đoạn vừa viết.

### Bước 4: UX (có thể bắt đầu trước cả PRD)

Từ v7, **Sally (`bmad-agent-ux-designer`)** có thể bắt đầu **UX-first** từ một bản phác tay, ảnh chụp app đang chạy hoặc Figma trước cả khi có PRD. Sally sở hữu 8 template: `ux-system` (`DESIGN.md` + `EXPERIENCE.md`), `ux-epic`, `ux-quick`, `ux-audit`, `website-design`, `brand-identity`, `design-direction`, `trigger-map` — hỗ trợ dựng mockup HTML tương tác và cầu nối Google Stitch / Claude Design / Figma.

---

## 5. Flow của Techlead: từ PRD đến cây ticket và giao cho dev

```mermaid
flowchart TD
    PRD["PRD + UX (nếu có)"] --> ARC["Winston (bmad-agent-architect)<br/>arch-spine (Initiative) hoặc arch-epic (Epic)"]
    ARC --> SOFIA["Sofia (bmad-agent-po)<br/>Cắt Epic / Epic Inception → Refined Stories (EARS)<br/>+ tickets.py trace"]
    SOFIA --> DEV["Amelia (bmad-agent-dev)<br/>từng Story hoặc ORCHESTRATE epic"]
    DEV --> REV["bmad-code-review (low/medium/high)<br/>+ bmad-walkthrough"]
    DEV -. "Đổi yêu cầu giữa chừng" .-> RP["Sofia (REPLAN)"]
    RP -.-> SOFIA
    REV -. "Xong Epic" .-> RET["bmad-retrospective<br/>cải thiện check/rules + nghiệm thu"]
    RET --> CLOSE["Sofia đóng Epic"]
```

### Kiến trúc: Winston (`bmad-agent-architect`)

Winston đọc code thật và số liệu trước khi đề xuất, tránh viết tài liệu lý thuyết dài dòng:
- **`arch-spine`** (mức Initiative): chỉ chốt các bất biến giữ cho các nhóm làm độc lập không lệch nhau (stack, ranh giới dịch vụ, sở hữu dữ liệu, auth/tenancy, Contract Index) dưới dạng `AD-n`.
- **`arch-epic`** (mức Epic): thiết kế kỹ thuật bám code hiện tại (migration, payload, state flow, `contract.yaml`).
- Các template chuyên sâu khác cho Techlead: `solution-design` (RFC), `api-design`, `tech-evaluation` (build-vs-buy), `migration-plan` (kèm rollback), `security-review`, `production-readiness`, `postmortem`, `agent-readiness`.

### Cây ticket, cắt story & truy vết: Sofia (`bmad-agent-po`)

Sofia thay toàn bộ nhóm `bmad-spec`, `bmad-create-epics-and-stories`, `bmad-sprint-planning`, `bmad-correct-course` của v6:

1. **Cắt Initiative thành các Epic mỏng** (`tickets/tickets.toml` với `refined: false`) — giữ nguyên lời hứa của PRD mà không bịa thêm chi tiết.
2. **Epic Inception (just-in-time):** khi sắp làm một epic, phối hợp John (`prd-epic`), Sally (`ux-epic`), Winston (`arch-epic`), rồi Sofia cắt thành **Refined Stories** (`story-<slug>.md`) với mệnh đề **EARS** rõ ràng, trỏ đúng `E0X-REQ-xx`, `INV-N`, `OKR-N` và `context:`.
3. **Kiểm tra độ phủ (`tickets.py trace`):** kiểm tra tất định xem mọi requirement trong PRD có story phủ chưa, đường dẫn `context:` có còn tồn tại không, và file kết quả build đã khớp chưa.
4. **Đổi kế hoạch giữa chừng (`REPLAN`):** khi có thay đổi lớn hoặc blocker, luôn bắt đầu ở phiên mới với Sofia (`"this changed, what now"`). Sofia đo blast radius, chỉ ra tài liệu PRD/UX/Arch nào cần John/Sally/Winston cập nhật, rồi cắt lại phần chưa làm.

### Thực thi, review & cải thiện môi trường

- **Amelia (`bmad-agent-dev`):** nhận story/spec để `BUILD`, chạy `ORCHESTRATE` song song nhiều story trên các Git worktree riêng, `DEBUG` (tái hiện trên `HEAD` trước), `REFACTOR`, `SIMPLIFY`, `TEST` (E2E) hoặc xử lý PR comment. Xuất bằng chứng `story-<slug>-result.md` và review tích hợp (`medium` mặc định).
- **`bmad-code-review`:** review độc lập PR (theo số/URL, tự tạo Git worktree tạm không cần stash việc đang làm), nhánh, thay đổi staged/uncommitted hoặc audit cả repo ở mức `low` / `medium` / `high`, có thể chọn `review_model` riêng.
- **`bmad-walkthrough`:** dẫn người review đi từng bước qua một commit, PR hoặc thư mục phức tạp.
- **`bmad-project-context`:** thiết lập, kiểm toán (`audit`) hoặc ghi pitfall (`record`) vào `AGENTS.md` của repo code.
- **`bmad-retrospective`:** chạy sau phiên, story, nhánh hoặc epic — vừa ghi quyết định nghiệm thu epic, vừa đề xuất siết automated check, `REVIEW.md`, `CONTRIBUTING.md`, `AGENTS.md`.

---

## 6. BMAD v7 trong Agile Scrum

BMAD v7 tiến gần hơn với thực tế team Scrum nhờ **Sofia (PO)** và khả năng đồng bộ tracker ngoài (Jira, Linear, GitHub Issues), nhưng vẫn **không quản lý nhịp sprint** (không sprint có thời hạn, không story point hay velocity). Cách dùng hợp lý vẫn là: nhịp sprint và phân công nằm trên tracker của team; BMAD là công cụ chuyên sâu cho từng hoạt động.

### Vai trò

| Scrum | BMAD v7 | Ghi chú |
|---|---|---|
| Product Owner | **John (PM)** + **Sofia (PO)** | John lo định hướng/PRD; Sofia lo backlog, cắt story, độ phủ (`trace`) và `REPLAN` |
| Scrum Master | Không có agent riêng | Sofia (`tickets.py status`, `REPLAN`) và `bmad-retrospective` hỗ trợ phần theo dõi và cải tiến |
| Developers | **Winston** (Architect), **Sally** (UX), **Amelia** (Dev) | Mỗi vai giữ template và quy trình riêng |

### Sự kiện và tạo tác

| Hoạt động Scrum | BMAD v7 | Ghi chú |
|---|---|---|
| Nhận requirement từ customer/BA vào backlog | `bmad-distill` (nén biên bản/email) → Mary (`brd`/`brief`) hoặc John (`prd`/`prd-epic`) → Sofia (tạo ticket tree) | Có thể dùng `bmad-deep-recon` đối chiếu tài liệu mâu thuẫn |
| Backlog Refinement | `bmad-forge-idea`, `bmad-party-mode`, `AE`, Sofia viết Refined Stories (EARS), `bmad-review` (`verification-gap`, `edge-case-hunter`) | EARS giúp AC dễ test và giảm câu chữ mơ hồ |
| Definition of Ready | `tickets.py trace` + kiểm tra sẵn sàng với Winston/Sofia trước khi cắt/nhận story | Thay thế cổng readiness rời của `bmad-sprint-planning` v6 |
| Sprint Planning, ước lượng | Làm trên tracker của team | Có thể cấu hình Sofia đồng bộ tracker ngoài (Jira, Linear, GitHub Issues) |
| Trong sprint (dev) | **Amelia (`bmad-agent-dev`)**: `BUILD`, `DEBUG`, `TEST`, `ORCHESTRATE` | Ghi `*-result.md`, chỉ commit cục bộ (hoặc `commit = "none"`), không tự push |
| Daily Scrum / trạng thái | `tickets.py status` (qua Sofia hoặc `/bmad status`) | Hoặc xem trực tiếp trên Jira/GitLab của team |
| Review MR, Definition of Done | `bmad-code-review` (`medium`/`high`, review PR trong worktree tạm), `bmad-walkthrough`, `bmad-review` | |
| Sprint Review | `bmad-walkthrough` chuẩn bị phần trình bày + bằng chứng trong `*-result.md` | |
| Retrospective | `bmad-retrospective` (chạy được ở mức phiên, nhánh, PR hoặc nghiệm thu epic) | Đã mở rộng sang cải thiện check tự động và `AGENTS.md` |
| Đổi scope giữa sprint | **Sofia (`REPLAN`)** | Đo ảnh hưởng và điều phối John/Sally/Winston cập nhật tài liệu gốc |

So sánh mức khớp với Scrum giữa BMAD v7 và bộ Matt Pocock: xem [mục 2.5 của tài liệu so sánh](../../docs/so-sanh-voi-matt-pocock.md#25-có-khớp-với-agile-scrum-không).

---

## 7. Party mode trong 5 phút

```text
/bmad-party-mode with subagents
Tôi là PM. Mời Winston và Sally. Ý tưởng: <mô tả + user flow>.
Winston: tìm điểm yếu về khả năng mở rộng. Sally: chỉ ra chỗ người dùng bị vướng.
```

- **Ai vào phòng:** mặc định là các agent đã cài (đọc từ `roster.toml`). Gọi tên trong câu lệnh thì chỉ những người đó vào.
- **Nhóm dựng sẵn:** **`product-team`** (5 agent Mary, John, Sally, Winston, Amelia), **`anti-consensus-club`** (4 persona chuyên chống đồng thuận dễ dãi), **`code-review-crew`** (5 persona review code).
- **Muốn phản biện độc lập thật:** thêm yêu cầu **`with subagents`** để mỗi persona có context riêng thay vì một model đóng nhiều vai (tốn token hơn).
- **Persona riêng:** nhờ chính skill tạo một custom party (ví dụ CFO, trưởng CSKH, khách hàng khó tính) và lưu vào `_bmad/custom/` để dùng lại.
- **Bộ nhớ:** phòng mặc định tự nhớ kết luận ở `_bmad-output/party-mode/memories/`; xoá thư mục đó nếu muốn bắt đầu sạch.

---

## 8. Lưu ý khi dùng thật

- **Kiểm soát token theo effort:** mức `high` của Amelia và `bmad-code-review` dùng nhiều reviewer song song (tối thiểu 5 reviewer cho mỗi item và 5 ở bước tích hợp nếu bật `ORCHESTRATE`). Dùng **`medium`** (mặc định) cho việc thường ngày, **`low`** cho thay đổi nhỏ, và chỉ bật **`high`** cho thay đổi nhạy cảm hoặc xuyên subsystem.
- **Mỗi chuyên gia một phiên mới:** xong PRD với John thì mở chat mới gọi Winston hoặc Sofia; tài liệu đầu ra đã nằm trên cây `_bmad-output/` nên phiên sau tự đọc.
- **Dữ liệu nội bộ:** `bmad-deep-recon` và các phiên tạo tài liệu có thể tra web. Với ý tưởng nhạy cảm, đặt quy tắc chung trong `_bmad/custom/rules.toml` (`persistent_facts`) để nhắc mọi skill không tra web.
- **Quy định công ty và văn phong:** gom thành một nơi trong `_bmad/custom/rules.toml` (team) và `_bmad/custom/knowledge/*.md` (nạp theo nhu cầu), tránh nhồi tất cả vào `AGENTS.md`.
- **Không chạy mã từ fork lạ không xin phép:** `bmad-code-review` tạo Git worktree tách file chứ không cô lập tiến trình thực thi; cần duyệt trước khi chạy test trên PR từ fork ngoài.

---

## 9. Bản đồ tình huống

| # | Tình huống | Skill chính |
|---|---|---|
| [01](../case-studies/01-danh-gia-cheo-y-tuong-bang-party-mode.md) | Đánh giá chéo một ý tưởng tính năng trước khi viết PRD | `bmad-party-mode` → `bmad-forge-idea` → `bmad-agent-pm` (PRD) |

Tình huống mới: xem hướng dẫn trong [`case-studies/README.md`](../case-studies/README.md).
