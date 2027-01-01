# Engineering skills: tra cứu và hỏi đáp

Repo nghiên cứu các bộ skill cho AI coding agent (Claude Code, Antigravity, Kiro, Copilot…): gom mã nguồn đã cài để đọc, viết tài liệu tiếng Việt, ghi case study khi dùng thật, và so sánh các bộ với nhau.

| Bộ skill | Thư mục | Người đọc chính | Bắt đầu từ |
|---|---|---|---|
| [Matt Pocock](https://github.com/mattpocock/skills) (39 skill, bản 2026-12-23, commit `688f28b`) | [`matt-pocock/`](matt-pocock/README.md) | Dev | [Nhập môn](matt-pocock/docs/matt-pocock-skills-onboarding.md) |
| [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) (25 skill, bản **7.3.0**, `core-tools` + `method`) | [`bmad-method/`](bmad-method/README.md) | PM (Product Manager), Techlead | [Nhập môn](bmad-method/docs/bmad-method-onboarding.md) · [Thay đổi ở v7](bmad-method/docs/bmad-method.md#2-những-thay-đổi-lớn-ở-bmad-v7-so-với-v6) |

Tài liệu so sánh giữa các bộ nằm ở [`docs/`](docs/):

- [`so-sanh-voi-matt-pocock.md`](docs/so-sanh-voi-matt-pocock.md): BMAD v7.3 và Matt Pocock, khi nào dùng cái nào, theo vai PM, Techlead, Dev và theo Agile Scrum.
- [`case-study-matt-pocock-voi-bmad.md`](docs/case-study-matt-pocock-voi-bmad.md): 14 case study của bộ Matt Pocock, mỗi cái làm bằng BMAD v7.3 thế nào.

Nghiên cứu kết hợp với Kiro (đang tinh chỉnh qua nhiều vòng) nằm ở [`kiro-integration/`](kiro-integration/README.md):

- [`kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md`](kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md): living doc (`v0.4`) về gói tích hợp tinh gọn (**28 skill dùng trực tiếp**: 16 DEV tại `skills/` + 12 PM/PO/TL/BA cô lập tại `skill-packs/upstream/`, + 4 nền = 32 thư mục), **3 Custom Agent** (`bmad-planner`, `code-reviewer`, `release-cab`), **5 file steering** (gồm `db-migration-safety.md`), Kiro Built-in `Spec` Agent làm trục duy nhất.
- [`kiro-integration/docs/playbooks.md`](kiro-integration/docs/playbooks.md): sổ tay 7 playbook thực chiến (gồm review Spec & Tasks, tổng hợp Release/CAB & Postmortem) và cách dùng `domain-modeling` / `codebase-design` theo pha Kiro Spec.
- [`kiro-integration/docs/bmad-planner.md`](kiro-integration/docs/bmad-planner.md): thiết kế Custom Agent `bmad-planner` (cô lập BMAD vào `skill-packs/upstream/`, luồng bàn giao EARS và cơ chế `knowledgeBase`).
- [`kiro-integration/docs/code-reviewer.md`](kiro-integration/docs/code-reviewer.md): thiết kế Custom Agent `code-reviewer` (chỉ đọc, 3 trục + `QA Handoff Notes`, chế độ review Spec & Tasks, `bmad-walkthrough` cho MR lớn).
- [`kiro-integration/docs/release-cab.md`](kiro-integration/docs/release-cab.md): thiết kế Custom Agent `release-cab` (tổng hợp nhiều MR thành Hồ sơ CAB 5 phần và nháp Postmortem/RCA).
- [`kiro-integration/docs/qa-designer.md`](kiro-integration/docs/qa-designer.md): thiết kế đề xuất Custom Agent `qa-designer` (chờ khảo sát quy trình thực tế của bộ phận QA).
- [`kiro-integration/docs/ba-analyst.md`](kiro-integration/docs/ba-analyst.md): thiết kế đề xuất Custom Agent `ba-analyst` (hoàn thiện ý tưởng → phân tích → BRD chuẩn, định hướng tách gói cài đặt theo 5 role, chờ khảo sát thực tế BA).
- [`kiro-integration/docs/kiro-custom-agents.md`](kiro-integration/docs/kiro-custom-agents.md): tài liệu tham chiếu Kiro Custom Agents (IDE 1.0+ / CLI V3+) và bản đồ agent của bộ kit.
- [`kiro-integration/examples/`](kiro-integration/examples/01-ba-analyst-examples.md): ví dụ giả lập nối tiếp [`ba-analyst`](kiro-integration/examples/01-ba-analyst-examples.md) (CR nhỏ + BRD) → [`bmad-planner`](kiro-integration/examples/02-bmad-planner-example.md) (`AD-n`, story EARS, Handoff Kiro `Spec`).
- [`kiro-integration/case-studies/01-kiem-chung-thuc-dia.md`](kiro-integration/case-studies/01-kiem-chung-thuc-dia.md): workbook kiểm chứng thực địa Khối A–E trên máy làm việc.

## Cấu trúc

```text
.
├── README.md, CLAUDE.md     ← chỉ đường chung
├── .agents/skills/          ← mã nguồn skill của mọi bộ (64 skill), dùng chung
├── skills-lock.json         ← nguồn, commit và hash của cả Matt Pocock (39) và BMAD v7 (25)
├── docs/                    ← tài liệu so sánh giữa các bộ
├── kiro-integration/        ← gói tích hợp sẵn cho Kiro + nghiên cứu (living doc v0.4)
│   ├── README.md            ← hướng dẫn copy nhanh, câu hỏi mở, Changelog
│   ├── skills/, skill-packs/upstream/, agents/
│   ├── steering/, hooks/
│   └── docs/, examples/, case-studies/
├── matt-pocock/             ← chỉ tài liệu về bộ Matt Pocock
│   ├── README.md, CLAUDE.md
│   └── docs/, case-studies/
└── bmad-method/             ← chỉ tài liệu về BMAD v7
    ├── README.md, CLAUDE.md
    └── docs/, case-studies/
```

Các thư mục `matt-pocock/` và `bmad-method/` chỉ chứa tài liệu tìm hiểu; mã nguồn nằm chung ở gốc, đúng như một dự án thật cài các bộ này. Skill BMAD là `bmad`, `bmad-*` và bản ghi module `bmod-*`; skill Matt Pocock không có các tên/tiền tố này nên không trùng tên. (Từ BMAD v7, thư mục `_bmad/` chỉ được tạo khi chạy `/bmad setup` ở dự án thật nên không tồn tại trong repo tra cứu này.)

Vì `.agents/skills/` nằm ở gốc, công cụ nào đọc chuẩn này (Antigravity, Copilot…) khi mở repo ở gốc **có thể nạp cả 64 skill**. Claude Code đọc `.claude/skills/` (thư mục này bị `.gitignore` bỏ qua), nên không tự nạp trừ khi bộ cài tạo symlink ở đó. Một số skill tự commit, push hoặc ghi ra ngoài (xem cảnh báo ở mục 11 của [onboarding Matt Pocock](matt-pocock/docs/matt-pocock-skills-onboarding.md#11-bản-đồ-tình-huống)), nên trong repo này vẫn **chỉ đọc, không chạy** trừ khi người dùng yêu cầu.

Thêm một bộ skill mới: chép mã nguồn vào `.agents/skills/` (và thư mục cấu hình riêng của bộ, nếu có) ở gốc, tạo thư mục `<tên-bộ>/` chứa tài liệu theo cùng khuôn (README, CLAUDE.md, docs, case-studies), rồi thêm một dòng vào bảng trên và vào `CLAUDE.md` ở gốc.

## Dùng với Claude

**Claude Code** (trên máy hoặc trên web): mở repo ở gốc, `CLAUDE.md` được nạp tự động. Hỏi thẳng, ví dụ: *"Tôi nhận một change request mơ hồ, phải hỏi BA. Nên dùng BMAD hay Matt Pocock, làm thế nào?"*.

**Project trên claude.ai:**

1. Tạo project, thêm repo này làm knowledge (kết nối GitHub, hoặc tải lên `docs/` ở gốc, `docs/` và `case-studies/` của từng bộ, cùng `.agents/skills/` và `skills-lock.json` ở gốc).
2. Chép nội dung `CLAUDE.md` ở gốc vào phần **Project instructions**.
3. Khi repo thay đổi, đồng bộ lại knowledge của project.

## Cập nhật từng bộ

Xem mục "Cập nhật" trong README của [Matt Pocock](matt-pocock/README.md#cập-nhật-bộ-skill) và [BMAD](bmad-method/README.md#cập-nhật-bản-bmad). Lệnh cập nhật chạy **ở gốc repo**, vì mã nguồn và `skills-lock.json` nằm ở đó.
