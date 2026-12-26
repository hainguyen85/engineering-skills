# Dùng 14 case study của bộ Matt Pocock với BMAD v7

Đối chiếu từng [case study của bộ Matt Pocock](../matt-pocock/case-studies/README.md) với **BMAD 7.3.0** (`core-tools` + `method`): BMAD có làm được không, làm thế nào, và chỗ nào vẫn nên giữ skill của Matt Pocock. Bối cảnh là Agile Scrum, vai Techlead, Kiro cho công việc (xem [so sánh](./so-sanh-voi-matt-pocock.md)).

*(Ngoài 14 case study dưới đây, bộ Matt Pocock còn có [case study 15](../matt-pocock/case-studies/15-hoc-cong-nghe-moi-bang-teach.md) về học công nghệ mới nhiều phiên bằng `/teach` — BMAD không có skill dạy học tương đương.)*

Như tài liệu so sánh, phần này **dựa trên mã nguồn v7.3.0, chưa chạy thử**.

## Tóm tắt

Mức độ:

- **Thay được**: BMAD có skill làm đủ việc đó.
- **Một phần**: BMAD làm được một phần; phần còn lại giữ skill Matt hoặc làm tay.
- **Không có**: BMAD không có skill phù hợp.

| # | Tình huống | Mức (BMAD v7.3) | Dùng BMAD v7.3 | Vẫn giữ của Matt | Hợp vai Techlead mới |
|---|---|---|---|---|---|
| [01](#01-nhận-dự-án-không-có-tài-liệu) | Nhận dự án không có tài liệu | Một phần *(mạnh hơn v6)* | `bmad-deep-recon` (codebase/Git) → `bmad-project-context` → Winston (`arch-spine`, `agent-readiness`) | `/domain-modeling`, `/to-questionnaire` | ✔ |
| [02](#02-xây-sản-phẩm-mới-từ-ý-tưởng) | Xây sản phẩm mới từ ý tưởng | **Thay được, mạnh hơn** | Intent-Spec Tree: `forge-idea` → Mary → John (`prd`) → Sally (`ux-system`) → Winston (`arch-spine`) → Sofia (epic/story + `trace`) → Amelia (`BUILD`/`ORCHESTRATE`) | Hàng rào repo (`/git-guardrails-claude-code`, `/setup-ts-deep-modules`) | |
| [03](#03-qa-trả-về-loạt-bug) | QA trả về loạt bug | Một phần | Amelia (`BUILD`/`DEBUG`) từng bug; Sofia (`REPLAN`) cho bug thật ra là yêu cầu mới; `bmad-retrospective` | `/triage` | ✔ |
| [04](#04-bug-chập-chờn) | Bug chập chờn, chậm | Một phần *(v6: Không có)* | Amelia (`DEBUG`: tái hiện trên `HEAD` tại seam triệu chứng + regression test) | `/diagnosing-bugs` (vẫn mạnh hơn hẳn cho bug khó/flaky/chậm) | |
| [05](#05-refactor-module-cũ) | Refactor module cũ | Một phần *(mạnh hơn v6)* | Winston (`arch-epic`/`solution-design`) → Amelia (`REFACTOR`, `SIMPLIFY`) | `/improve-codebase-architecture`, `/codebase-design` | |
| [06](#06-change-request-mơ-hồ) | Change request mơ hồ, hỏi customer/BA | **Thay được** | `bmad-distill` (biên bản) → John (`prd-epic`) / Sofia (story + `REPLAN`) → `bmad-forge-idea` / `bmad-party-mode` nếu còn tranh cãi | `/to-questionnaire` (tuỳ chọn) | ✔✔ |
| [07](#07-chọn-thư-viện-công-nghệ) | Chọn thư viện, công nghệ, API | **Thay được** | `bmad-deep-recon` (ma trận so sánh có trích nguồn) → Winston (`tech-evaluation`, `decision-record`) | `/prototype` khi phải chạy thử | ✔ |
| [08](#08-nâng-cấp-lớn) | Nâng cấp lớn nhiều phiên | Một phần *(mạnh hơn v6)* | Winston (`migration-plan` + `arch-spine`) → Sofia (ticket tree) → Amelia (`ORCHESTRATE` đa worktree) | `/wayfinder` khi còn mù mờ, `/wizard` cho cutover | ✔ |
| [09](#09-tự-review-trước-mr) | Tự review trước MR | **Thay được** *(mạnh hơn v6)* | `bmad-code-review` (`low`/`medium`/`high`, worktree tạm, `review_model`) hoặc `bmad-review`; `bmad-walkthrough` | `/pr` (mô tả MR) | ✔ |
| [10](#10-bàn-giao-việc) | Bàn giao việc | Một phần | Cây ticket + `story-*-result.md` + `bmad-distill` cho phép nối phiên tự nhiên | `/handoff` cho việc ngoài flow BMAD | |
| [11](#11-domain-lạ) | Vào dự án có domain lạ | Một phần | `bmad-deep-recon` (domain + PDF/tài liệu) + `bmad-distill` | `/teach`, `/domain-modeling` | ✔✔ |
| [12](#12-agent-lặp-lại-lỗi) | Agent lặp lại cùng một lỗi | **Thay được** *(mạnh hơn v6)* | `bmad-project-context` (`record`, `audit`) + `bmad-retrospective` (cải thiện check, `REVIEW.md`, `AGENTS.md`) | — | ✔ |
| [13](#13-việc-định-kỳ) | Việc định kỳ của bản thân | Không có | — *(module tuỳ chọn Toolsmith giúp đóng gói thành skill, không thay thiết kế thói quen)* | `/loop-me` | |
| [14](#14-viết-bài-nội-bộ) | Viết bài, tài liệu nội bộ | Một phần | `bmad-brainstorming` + `bmad-review` (`structure`, `prose`) + `AE` + `bmad-shard-pro` | `/writing-fragments`, `/writing-shape`, `/writing-beats` (và `perfect-docs` cho docs site) | |

**Nhận xét chung (so với v6):**

- BMAD v7 **mạnh lên rõ rệt** ở các case 01 (có `bmad-deep-recon` đọc codebase/Git), 04 (Amelia có `DEBUG`), 05 (Amelia có `REFACTOR`/`SIMPLIFY`), 08 (Winston có `migration-plan`, Amelia có `ORCHESTRATE`), 09 (viết lại `bmad-code-review`) và 12 (`bmad-retrospective` mở rộng sang cải thiện môi trường agent).
- BMAD vẫn **mạnh nhất** ở phía requirement, kế hoạch, truy vết và phối hợp nhiều vai: 02, 06, 07, 09, 12.
- Matt Pocock vẫn **không thể thay thế** ở: `/triage`, `/diagnosing-bugs` (bug khó/flaky/hiệu năng), `/improve-codebase-architecture` + `/codebase-design` (deep module, *design it twice*), `/domain-modeling` (`GLOSSARY.md` / `GLOSSARY-MAP.md`), `/wayfinder`, `/teach`, `/loop-me`, `/handoff`, `/wizard`, `/to-questionnaire`, `/pr`.

---

## 01. Nhận dự án không có tài liệu

**Mức: Một phần.** (Mạnh hơn bản v6 nhờ `bmad-deep-recon` bản 7.3.)

1. **`bmad-deep-recon`** trên codebase hiện có: lần theo caller, đọc lịch sử Git (có thể ghép thêm tài liệu PDF/CSV nội bộ nếu có) để hiểu vì sao code đang tồn tại như vậy trước khi đụng vào.
2. **`bmad-project-context`** (`setup` hoặc `adopt` nếu đã có `CLAUDE.md`/`AGENTS.md`): quét repo, kiểm chứng từng lệnh build/test, lập khối `AGENTS.md` tinh gọn với pointer kích hoạt theo ngữ cảnh.
3. **Winston (`bmad-agent-architect`)** chạy `arch-spine` (chỉ ghi quy ước đang có trên code thật) hoặc `agent-readiness` (đánh giá mức sẵn sàng của codebase cho AI agent).
4. Giữ **`/domain-modeling`** của Matt để dựng `GLOSSARY.md` (hoặc `GLOSSARY-MAP.md` theo bounded context) và ADR, cùng **`/to-questionnaire`** để hỏi người cũ.

## 02. Xây sản phẩm mới từ ý tưởng

**Mức: Thay được, mạnh hơn.** Đây là thế mạnh trung tâm của BMAD v7 (Intent-Spec Tree).

```text
bmad-forge-idea (hoặc bmad-brainstorming)
  → Mary (brief / prfaq)
  → John (prd mỏng cho Initiative, kèm CAP-N & OKR-N)
  → Sally (ux-system: DESIGN.md + EXPERIENCE.md)
  → Winston (arch-spine: AD-n, Contract Index)
  → Sofia (cắt các Epic mỏng; tới từng Epic mới chạy Epic Inception → Refined Stories EARS + tickets.py trace)
  → Amelia (BUILD từng story hoặc ORCHESTRATE cả epic trên đa worktree)
```

- Không còn phải viết chi tiết toàn bộ các epic từ ngày đầu như v6: chỉ làm chi tiết từng epic khi sắp bắt đầu (*just-in-time*).
- `bmad-project-context` dựng sẵn khung `AGENTS.md` tinh gọn.
- **Trên Kiro:** dừng BMAD ở Refined Stories của Sofia, rồi giao từng story cho spec của Kiro thay vì Amelia.
- Giữ hàng rào repo của Matt nếu hợp stack (`/git-guardrails-claude-code` trên Claude Code, `/setup-ts-deep-modules` cho TypeScript). *(Lưu ý: `/setup-pre-commit` đã bị xoá khỏi bộ Matt.)*

## 03. QA trả về loạt bug

**Mức: Một phần.** BMAD v7 vẫn không có skill triage.

1. Phân loại bug trên tracker của team (hoặc dùng `/triage` của Matt với tracker local).
2. Bug rõ ràng: gọi **Amelia (`bmad-agent-dev`)** ở chế độ `DEBUG` / `BUILD`, đưa mô tả của QA. Amelia sẽ kiểm tra tái hiện trên `HEAD` trước khi sửa, thêm regression test, chạy review (`low`/`medium`) và xuất `*-result.md`.
   ```text
   /bmad-agent-dev DEBUG Bug QA-04: lọc đơn theo "Chờ duyệt" ra cả đơn đã huỷ. Bước tái hiện: ...
   ```
3. Bug thực chất là **yêu cầu mới** hoặc đổi phạm vi: gọi **Sofia (`bmad-agent-po`)** chạy **`REPLAN`** để đo ảnh hưởng lên PRD/UX/kiến trúc và điều phối cập nhật.
4. Xong đợt/epic: **`bmad-retrospective`** khai thác lỗi lặp lại thành automated check, `REVIEW.md` hoặc `AGENTS.md` và ghi nghiệm thu.

## 04. Bug chập chờn

**Mức: Một phần.** *(Ở v6 là Không có.)*

- Từ v7.3, **Amelia (`bmad-agent-dev`, `DEBUG`)** đã có quy tắc bắt buộc: tái hiện triệu chứng trên `HEAD` tại đúng seam lỗi trước khi sửa, tìm nguyên nhân, thêm regression test và lặp lại bước tái hiện gốc (dừng hỏi nếu không tái hiện được tại chỗ).
- Tuy nhiên với bug cực khó (flaky, race condition, tụt hiệu năng), **`/diagnosing-bugs`** của Matt vẫn vượt trội hơn hẳn nhờ kỷ luật 6 phase, 10 phương pháp dựng feedback loop chặt (bisect, fuzz, trace replay, differential, HITL script…) và bảng 3–5 giả thuyết bác bỏ được trước khi đổi code.

## 05. Refactor module cũ

**Mức: Một phần.**

- BMAD v7 làm tốt phần kế hoạch và thực thi an toàn: **Winston** (`arch-epic` hoặc `solution-design`) chốt ranh giới mới → **Amelia** chạy **`REFACTOR`** (từ nền test xanh) hoặc **`SIMPLIFY`** (tinh gọn diff đang chạy tốt, mặc định để chưa commit để bạn soi).
- BMAD vẫn **thiếu** bước chủ động quét codebase tìm *deepening opportunity* (deletion test, báo cáo HTML có sơ đồ trước/sau) và *design it twice* (≥3 subagent thiết kế interface theo ràng buộc đối lập). Giữ **`/improve-codebase-architecture`** và **`/codebase-design`** của Matt cho bước chẩn đoán và thiết kế interface.

## 06. Change request mơ hồ

**Mức: Thay được.** Đây là tình huống sát nhất với vai Techlead.

1. **`bmad-distill`** (nếu đầu vào là biên bản họp dài, chuỗi email, nhiều file rời): nén thành ghi chú có trích đoạn gốc, tách rõ kết luận, quyết định và câu hỏi mở.
2. **John (`bmad-agent-pm`)** cập nhật `prd` / tạo `prd-epic` (hoặc **Sofia (`bmad-agent-po`)** tạo/cập nhật story trong `backlog/` hoặc `epic-*`); mọi điểm chưa rõ được ghi thành câu hỏi mở thay vì tự bịa. Nếu đang giữa epic/sprint, bắt đầu bằng **Sofia (`REPLAN`)**.
3. **Soạn câu hỏi gửi customer/BA:** BMAD không có skill riêng; nhờ agent chuyển các câu hỏi mở thành bảng hỏi phi kỹ thuật, hoặc dùng **`/to-questionnaire`** của Matt.
4. Còn điểm customer và team bất đồng: **`bmad-forge-idea`** ("attack this"), **`bmad-party-mode`** (persona khách hàng, BA, QA), hoặc gõ **`AE`** ngay trong phiên viết tài liệu.
5. Chốt xong: **Sofia** cắt thành Refined Stories (EARS) kèm `tickets.py trace` rồi đưa vào backlog.

## 07. Chọn thư viện, công nghệ

**Mức: Thay được.**

1. **`bmad-deep-recon`**: so sánh các ứng viên bằng ma trận quyết định có trích nguồn (có thể kết hợp tài liệu chính thức, source code, PDF, dữ liệu benchmark CSV/SQLite).
   ```text
   /bmad-deep-recon So sánh thư viện A, B, C để xuất Excel trên 100 nghìn dòng trong Java:
   streaming, bộ nhớ, giấy phép, mức bảo trì. Chỉ dùng tài liệu chính thức và source code.
   ```
2. **Winston (`bmad-agent-architect`)**: dùng template `tech-evaluation` (build-vs-buy / đánh giá công nghệ) và `decision-record` (ADR) hoặc cập nhật `AD-n` trong `arch-spine`.
3. Cần chạy thử mới biết: giữ **`/prototype`** của Matt.

Lưu ý môi trường ngân hàng: chỉ đưa câu hỏi kỹ thuật công khai vào phần tra web; `bmad-deep-recon` vẫn hỗ trợ chế độ soạn sẵn prompt để bạn tự chạy trên công cụ được phép.

## 08. Nâng cấp lớn

**Mức: Một phần.**

- Đã rõ hướng: **Winston** (`migration-plan` có kế hoạch rollback + `arch-spine`) → **Sofia** (cây epic/story + `tickets.py trace`) → **Amelia** (`BUILD` từng story hoặc `ORCHESTRATE` chạy song song nhiều story độc lập trên các Git worktree riêng). Đổi hướng giữa chừng dùng **Sofia (`REPLAN`)**.
- Còn mù mờ, nhiều quyết định phụ thuộc nhau chưa thấy đích: **`/wayfinder`** của Matt vẫn phù hợp hơn.
- Bước cutover thủ công người phải bấm tay: **`/wizard`** của Matt.
- Amelia chỉ commit cục bộ (hoặc `workflow.commit = "none"`), không tự push.

## 09. Tự review trước MR

**Mức: Thay được.** (Mạnh hơn hẳn v6 sau bản viết lại ở v7.3.)

- Code làm bằng Amelia (`bmad-agent-dev`): đã có review tích hợp (`medium` mặc định, nâng lên `high` cho thay đổi nhạy cảm).
- Review độc lập PR, nhánh, diff, thay đổi staged/uncommitted hoặc audit cả repo: **`bmad-code-review`** v7.3 (`low` / `medium` / `high`, cấu hình `review_model` riêng, tự mở **Git worktree tạm** cho PR mà không cần stash việc đang làm, hỗ trợ re-review `since <sha>` và chế độ `report-only`).
- Soát tài liệu hoặc review theo lens cụ thể: **`bmad-review`** (`adversarial`, `edge-case-hunter`, `verification-gap`).
- Chuẩn bị đường đọc cho người review: **`bmad-walkthrough`**.
- Viết mô tả MR chuẩn (Summary + Evidence trước/sau + Merge Danger): BMAD không có skill riêng; giữ **`/pr`** của Matt.

## 10. Bàn giao việc

**Mức: Một phần.**

- **Trong các skill BMAD v7:** trạng thái nằm sẵn trên cây thư mục `_bmad-output/` (`tickets.toml`, `story-*.md`, `story-*-result.md` ghi rõ quyết định `Ruling:` và bước `NOT VERIFIED`), cộng `bmad-distill` để cô đọng ghi chú dài. Commit lên là người khác hoặc phiên mới đọc làm tiếp được ngay.
- **Việc ngoài flow BMAD** (một phiên chat điều tra tự do, chuyển công cụ gấp): dùng **`/handoff`** của Matt (bản mới có gắn ngày giờ và cảnh báo trạng thái có thể đã cũ).

## 11. Domain lạ

**Mức: Một phần.** Hợp với việc chuyển sang nghiệp vụ mới (ví dụ ngân hàng).

1. **`bmad-deep-recon`** (loại domain, có thể đọc thêm PDF/tài liệu công khai) + **`bmad-distill`** (nén tài liệu dài thành ghi chú có trích đoạn).
2. **`/teach`** của Matt để học bài bản qua nhiều buổi trong thư mục riêng. BMAD không có skill dạy học.
3. **`/domain-modeling`** của Matt để chốt và đưa thuật ngữ vào `GLOSSARY.md` của repo.

## 12. Agent lặp lại lỗi

**Mức: Thay được.** (Mạnh hơn v6 vì `bmad-retrospective` v7 đã cùng mục tiêu với `/retro` của Matt.)

- **`bmad-project-context`** (`record` để ghi pitfall vào `AGENTS.md`, `audit` để rà soát và bỏ dòng lỗi thời; ưu tiên đề xuất lint/hook/CI check thay vì viết lời dặn bằng chữ).
- **`bmad-retrospective`** (v7): chạy sau một phiên, story, nhánh, PR hoặc epic để biến ma sát lặp lại thành automated check, `REVIEW.md`, `CONTRIBUTING.md`, `TESTING.md`, `GLOSSARY.md`, `AGENTS.md`.
- Nếu lỗi lặp lại cần đóng gói hẳn thành một skill riêng cho team, BMAD v7 còn có module tuỳ chọn **Toolsmith** (`bmad-toolsmith` + `bmad-eval`).

## 13. Việc định kỳ

**Mức: Không có.** Amelia chế độ `auto` (và `bmad-build-auto` cũ) là chạy build code không cần người, không phải thiết kế quy trình thói quen cá nhân. Dùng **`/loop-me`** của Matt.

## 14. Viết bài nội bộ

**Mức: Một phần.**

- Tìm ý: `bmad-brainstorming` (xuất `ideas.md`).
- Phản biện nhanh một đoạn nháp: gõ **`AE`** (`bmad-advanced-elicitation`).
- Soát bố cục & câu chữ: **`bmad-review`** với lens `structure` và `prose`.
- Chia nhỏ tài liệu nội bộ quá dài cho agent/team dễ tra: **`bmad-shard-pro`**.
- Dựng bài có lập luận chặt từ mảnh ý rời: giữ `/writing-fragments`, `/writing-shape`, `/writing-beats` của Matt (và `perfect-docs` nếu là docs site của một thư viện).

---

## Tình huống chỉ BMAD v7 có (chưa có trong bộ Matt)

Các tình huống này nên thành case study riêng của BMAD khi chạy thật:

| Tình huống | Skill (v7.3.0) |
|---|---|
| Đánh giá chéo ý tưởng trước khi viết PRD | [case study 01](../bmad-method/case-studies/01-danh-gia-cheo-y-tuong-bang-party-mode.md) |
| Nén biên bản họp, chuỗi email, báo cáo dài thành ghi chú có trích nguồn | `bmad-distill` |
| Thẩm định BRD/PRD do BA hoặc khách hàng gửi | John (`bmad-agent-pm` — validate trên `bmad-facilitate`), `bmad-review` (`verification-gap`) |
| Kiểm tra độ phủ yêu cầu từ PRD đến Story và kết quả build | Sofia (`bmad-agent-po`) + `tickets.py trace` |
| Thay đổi phạm vi giữa epic/sprint | Sofia (`REPLAN`) |
| Audit toàn bộ codebase/service theo từng đợt (campaign có thể dừng/tiếp) | `bmad-code-review` (chế độ audit) |
| Viết bộ test black-box E2E/API/browser mà không chạm code sản phẩm | Amelia (`bmad-agent-dev`, action `TEST`) |
