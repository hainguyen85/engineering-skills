# Nghiên cứu & gói tích hợp Kiro + BMAD v7.3 + Matt Pocock

Thư mục này chứa cả **tài liệu nghiên cứu (living doc)** lẫn **bộ `skills/`, `steering/`, `hooks/` đã convert sẵn cho Kiro** — pull repo về máy làm việc là copy thẳng vào `.kiro/` để dùng, **không cần cài qua `npx`**.

- **Trục spec và thực thi duy nhất:** Kiro Specs (`.kiro/specs/`).
- **Phân vai:** BMAD v7.3 cho **PM / PO / Techlead** (thượng nguồn) · Matt Pocock cho **DEV** (0 Python).
- **Quản lý phiên bản:** living doc + Git + Changelog bên dưới.

## Trạng thái hiện tại

- **Phiên bản hiện hành:** `v0.4` (**28 skill dùng trực tiếp**: 16 DEV + 12 PM/PO/TL/BA, + 4 nền BMAD = **32 thư mục**; **3 Custom Agent** đang có: `bmad-planner`, `code-reviewer`, `release-cab` + đề xuất thiết kế `qa-designer`, `ba-analyst`; **5 file steering** gồm `db-migration-safety.md`; kèm workbook kiểm chứng thực địa `case-studies/01-kiem-chung-thuc-dia.md`).
- **Mốc nguồn:** Kiro IDE 1.7.x *(không dùng CLI)* · BMAD v7.3.0 · Matt Pocock `688f28b`.

## Cấu trúc

```text
kiro-integration/
├── README.md                              ← tổng quan, hướng dẫn copy nhanh, câu hỏi mở & Changelog
├── skills/                                ← 16 skill DEV Matt Pocock — 0 Python (copy vào .kiro/skills/)
│   └── grilling, to-questionnaire, domain-modeling, codebase-design,
│       improve-codebase-architecture, diagnosing-bugs, tdd, code-review,
│       pr, retro, writing-for-agents, handoff, research, perfect-docs,
│       prototype, teach
├── skill-packs/upstream/                  ← 16 thư mục BMAD cô lập (copy vào .kiro/skill-packs/upstream/)
│   ├── bmad-forge-idea, bmad-distill, bmad-shard-pro, bmad-deep-recon,
│   │   bmad-party-mode, bmad-advanced-elicitation, bmad-customize,
│   │   bmad-agent-analyst, bmad-agent-pm, bmad-agent-architect,
│   │   bmad-agent-po, bmad-walkthrough                         (12 skill PM/PO/TL/BA)
│   └── bmad, bmad-facilitate, bmod-core-tools, bmod-method     (4 thành phần nền BMAD)
├── agents/
│   ├── bmad-planner.md                    ← Custom Agent thượng nguồn (copy vào .kiro/agents/)
│   ├── code-reviewer.md                   ← Custom Agent review chỉ đọc, 3 trục + bmad-walkthrough
│   └── release-cab.md                     ← Custom Agent lập Hồ sơ Release / CAB & Postmortem
├── steering/                              ← 5 file steering phân tầng (copy vào .kiro/steering/, gồm db-migration-safety.md)
├── hooks/                                 ← banking-guardrails.json + các file mẫu permissions/kiroignore/rules
├── docs/
│   ├── ket-hop-kiro-bmad-matt-pocock.md   ← tài liệu kiến trúc, đánh giá trùng lặp & lộ trình (v0.4)
│   ├── kiro-custom-agents.md              ← tham chiếu Kiro Custom Agents (Kiro IDE 1.7.x)
│   ├── playbooks.md                       ← 7 playbook thực chiến + hướng dẫn domain-modeling / codebase-design
│   ├── bmad-planner.md                    ← kiến trúc Custom Agent bmad-planner + cơ chế knowledgeBase
│   ├── code-reviewer.md                   ← kiến trúc Custom Agent code-reviewer (chỉ đọc, QA Handoff, Spec Review)
│   ├── release-cab.md                     ← kiến trúc Custom Agent release-cab (Hồ sơ CAB & Postmortem)
│   ├── qa-designer.md                     ← thiết kế đề xuất qa-designer (chờ khảo sát thực tế QA)
│   ├── ba-analyst.md                      ← thiết kế đề xuất ba-analyst (chờ khảo sát thực tế BA + profile theo role)
│   └── he-sinh-thai-bo-kit-kiro.md        ← nghiên cứu hệ sinh thái kit Kiro (AWS, cộng đồng, AI-DLC, Kiro Powers, đối chiếu Custom Agents)
├── examples/
│   ├── 01-ba-analyst-examples.md          ← ví dụ giả lập CR nhỏ (Fast-Track) & BRD đầy đủ
│   └── 02-bmad-planner-example.md         ← ví dụ nối tiếp từ BRD sang AD-n, story EARS & Handoff Kiro Spec
└── case-studies/
    ├── README.md                          ← hướng dẫn ghi kết quả thực địa
    └── 01-kiem-chung-thuc-dia.md          ← workbook kiểm chứng thực địa Khối A–E (v0.4)
```

Không tạo `CLAUDE.md` trong thư mục này (Kiro không dùng `CLAUDE.md`).

## Bảng tra cứu nhanh 28 skill dùng trực tiếp

| Vai / Vị trí | Skill | Dùng làm gì | Python / `uv` |
|---|---|---|---|
| **DEV** | `grilling` | Phỏng vấn làm rõ yêu cầu trước Kiro `Feature Spec` | Không |
| **DEV** | `to-questionnaire` | Gom mục `PENDING` thành bảng hỏi gửi BA / Risk / DBA | Không |
| **DEV** | `domain-modeling` | Giữ `GLOSSARY.md` và `docs/adr/` | Không |
| **DEV** | `codebase-design` | Skill core độc lập ngôn ngữ/kiến trúc: *deep module*, *interface*, *seam*, `DEEPENING.md`, `DESIGN-IT-TWICE.md` | Không |
| **DEV** | `improve-codebase-architecture` | Quét *hot spot* `git log`, xuất báo cáo HTML 100% offline (inline CSS/SVG), grill lát cắt refactor → Kiro `Design-First` Spec | Không |
| **DEV** | `diagnosing-bugs` | Dựng feedback loop đỏ + giả thuyết trước Kiro `Bugfix Spec` | Không |
| **DEV** | `tdd` | Kỷ luật seam & chống `mock drift` khi chạy `tasks.md` | Không |
| **DEV** | `code-review` | Review 2 trục Standards + `#spec:<slug>` trước MR | Không |
| **DEV** | `pr` | Viết mô tả MR có *Evidence* & *Merge Danger* cho CAB | Không |
| **DEV** | `retro` | Cải tiến checks, hooks, `AGENTS.md`, `.kiro/steering/` | Không |
| **DEV** | `writing-for-agents` | Giữ `AGENTS.md` và `.kiro/steering/` tinh gọn (đi cặp `retro`) | Không |
| **DEV** | `handoff` | Nén phiên chat dài đang làm dở để bàn giao sang phiên mới / đồng nghiệp | Không |
| **DEV** | `research` | Tra cứu nhanh *primary sources* lưu 1 file Markdown (điều tra sâu dùng `bmad-deep-recon`) | Không |
| **DEV / Docs** | `perfect-docs` | Chuẩn thiết kế & CI check cho docs site thư viện/platform nhiều team dùng | Không |
| **DEV / BA** | `prototype` | Dựng nhanh bản thử UI/logic trên dữ liệu giả lập để xem trước | Không |
| **Cá nhân** | `teach` | Học công nghệ/nghiệp vụ qua bài học HTML tương tác *(thư mục học riêng)* | Không |
| **PM/PO/TL/BA** (`upstream`) | `bmad-forge-idea` | Stress-test ý tưởng non → `HARDENED` / `KILLED` / `CLARIFIED` | Có (≥ 3.11) |
| **PM/PO/TL/BA** (`upstream`) | `bmad-distill` | Nén BRD/biên bản họp/email dài kèm trích đoạn gốc | Có (≥ 3.11) |
| **PM/PO/TL/BA** (`upstream`) | `bmad-shard-pro` | Tách không mất dữ liệu tài liệu quá dài thành mảnh nhỏ có mục lục | Có (≥ 3.11) |
| **PM/PO/TL/BA** (`upstream`) | `bmad-deep-recon` | Điều tra codebase, Git history, tài liệu nội bộ | Có (≥ 3.11) |
| **PM/PO/TL/BA** (`upstream`) | `bmad-party-mode` | Phản biện đa vai (*Hội đồng Ngân hàng*) | Có (≥ 3.11) |
| **PM/PO/TL/BA** (`upstream`) | `bmad-advanced-elicitation` | Gõ `AE` phản biện nhanh ngay trong phiên | Có (≥ 3.11) |
| **PM/PO/TL/BA** (`upstream`) | `bmad-customize` | Tuỳ biến override template BRD/CR chuẩn & rules trong `_bmad/custom/` | Có (≥ 3.11) |
| **BA** (`upstream`) | `bmad-agent-analyst` | Mary — phân tích nghiệp vụ, BRD/Brief/Business Case (sẵn cho `ba-analyst`) | Có (≥ 3.11) |
| **PM/PO/TL** (`upstream`) | `bmad-agent-pm` | John — PRD, scope nghiệp vụ | Có (≥ 3.11) |
| **PM/PO/TL** (`upstream`) | `bmad-agent-architect` | Winston — kiến trúc, API, security, migration (`Design-First`) | Có (≥ 3.11) |
| **PM/PO/TL** (`upstream`) | `bmad-agent-po` | Sofia — cắt `story-*.md` EARS + `INV-N`, `REPLAN` | Có (≥ 3.11) |
| **PM/PO/TL** (`upstream`) | `bmad-walkthrough` | Dẫn đường đọc MR lớn / module legacy | Có (≥ 3.11) |

*(4 thư mục nền BMAD `bmad`, `bmad-facilitate`, `bmod-core-tools`, `bmod-method` chạy ngầm — `config_utils.py` đã sửa tự quét `.kiro/skill-packs/upstream` và `.kiro/skills`.)*

## Copy nhanh vào dự án Kiro (PowerShell, không cần `npx`)

```powershell
# Thay <TARGET_REPO> bằng đường dẫn repo dự án trên máy làm việc
$target = "<TARGET_REPO>"

# 1. Gói DEV — Steering, Hooks, 16 skill Matt Pocock (0 Python) & Custom Agent code-reviewer / release-cab
New-Item -ItemType Directory -Force "$target\.kiro\steering","$target\.kiro\hooks","$target\.kiro\skills","$target\.kiro\agents" | Out-Null
Copy-Item "kiro-integration\steering\*.md" "$target\.kiro\steering\" -Force
Copy-Item "kiro-integration\hooks\banking-guardrails.json" "$target\.kiro\hooks\" -Force
Copy-Item "kiro-integration\hooks\kiroignore.sample" "$target\.kiroignore" -Force
Copy-Item "kiro-integration\skills\*" "$target\.kiro\skills\" -Recurse -Force
Copy-Item "kiro-integration\agents\code-reviewer.md" "$target\.kiro\agents\" -Force
Copy-Item "kiro-integration\agents\release-cab.md" "$target\.kiro\agents\" -Force

# 2. Tuỳ chọn cho PM/PO/TL (và bật bmad-walkthrough cho MR lớn trong code-reviewer) — cần Python >= 3.11 / uv
# New-Item -ItemType Directory -Force "$target\.kiro\skill-packs\upstream","$target\_bmad\custom" | Out-Null
# Copy-Item "kiro-integration\skill-packs\upstream\*" "$target\.kiro\skill-packs\upstream\" -Recurse -Force
# Copy-Item "kiro-integration\agents\bmad-planner.md" "$target\.kiro\agents\" -Force
# Copy-Item "kiro-integration\hooks\bmad-rules.sample.toml" "$target\_bmad\custom\rules.toml" -Force
```

Áp thêm [`hooks/permissions.sample.yaml`](hooks/permissions.sample.yaml) vào `~/.kiro/settings/permissions.yaml` (ngoài repo code). Không có rule chặn web vì allow-list mạng doanh nghiệp đã kiểm soát sẵn.

## Câu hỏi mở & trọng tâm các vòng tinh chỉnh tới

1. Chạy kiểm chứng thực địa trên máy làm việc (**Kiro IDE 1.7.x**, không CLI) theo workbook [`case-studies/01-kiem-chung-thuc-dia.md`](case-studies/01-kiem-chung-thuc-dia.md) (bắt đầu từ bước *P0: Trust folder + Reload Window*, Khối A–E).
2. Khảo sát quy trình & nhu cầu thực tế của bộ phận QA ([`docs/qa-designer.md`](docs/qa-designer.md)) và BA ([`docs/ba-analyst.md`](docs/ba-analyst.md)) trước khi quyết định dựng `agents/qa-designer.md` và `agents/ba-analyst.md`.
3. Viết script cài/đồng bộ tự động tách profile theo từng role (`BA`, `PM/PO/TL`, `DEV`, `QA`, `Release/Ops` — xem mục 6 của [`docs/ba-analyst.md`](docs/ba-analyst.md)) sau khi chốt kiểm chứng thực địa.

## Backlog cân nhắc sau kiểm chứng (chưa triển khai)

Các hạng mục dưới đây được ghi nhận từ nghiên cứu [`docs/he-sinh-thai-bo-kit-kiro.md`](docs/he-sinh-thai-bo-kit-kiro.md) nhưng **cố ý chưa đụng vào cấu hình hiện tại** cho tới khi tìm hiểu sâu và chạy xong kiểm chứng thực địa trên Kiro IDE 1.7.x (tránh thêm rule phức tạp khi chưa rõ hành vi thật):

- **BL-1 → BL-5 — Hardening 3 Custom Agent (`bmad-planner`, `code-reviewer`, `release-cab`):** tìm hiểu kỹ cơ chế `permissions.rules` (`effect: deny` + `exclude:` cho `fs_write`, chặn shell metacharacters, thu hẹp `uv run *` trên `code-reviewer`, mệnh đề chống prompt injection, nhãn `# RECOMMENDED`, và `includePowers` / `includeMcpJson`). Chi tiết tại [mục 5.2 của `he-sinh-thai-bo-kit-kiro.md`](docs/he-sinh-thai-bo-kit-kiro.md#52-kết-luận-có-cần-cập-nhật-lại-custom-agents-của-bộ-kit-không).
- **BL-6 — Đóng gói Kiro Power nội bộ (`plugin.json` + `skills/`) theo Mô hình Lai:** giữ phần *Repo Contract* mỏng trong từng repo (`.kiro/steering/`, `.kiro/agents/`, `.kiro/hooks/`, `.kiroignore`), còn 16 skill DEV Matt Pocock hoặc các Domain Powers (`env-drift-audit`, `java-migration`) có thể đóng gói thành Power cài offline qua *Import power from a folder* trên Kiro IDE 1.7.x khi nhân rộng sang nhiều repo service. Chi tiết tại [mục 4.3 của `he-sinh-thai-bo-kit-kiro.md`](docs/he-sinh-thai-bo-kit-kiro.md#43-kết-luận-nên-ứng-dụng-kiro-power-theo-mô-hình-lai-hybrid-ở-vòng-sau-backlog).

## Nhật ký tinh chỉnh (Changelog)

### v0.4 — 2027-01-01

- Thêm steering `fileMatch` [`steering/db-migration-safety.md`](steering/db-migration-safety.md) (expand-and-contract, an toàn lock bảng T+0, phân loại `two-way`/`one-way`, cấm rollback làm mất dữ liệu tài chính).
- Thêm Custom Agent [`agents/release-cab.md`](agents/release-cab.md), tài liệu [`docs/release-cab.md`](docs/release-cab.md) và **Playbook 7** trong [`docs/playbooks.md`](docs/playbooks.md) (tổng hợp nhiều MR thành Hồ sơ Release / CAB 5 phần + nháp Postmortem/RCA).
- Thêm tài liệu thiết kế đề xuất [`docs/qa-designer.md`](docs/qa-designer.md) (chưa dựng file agent, kèm bộ câu hỏi khảo sát thực tế bộ phận QA).
- Thêm tài liệu thiết kế đề xuất [`docs/ba-analyst.md`](docs/ba-analyst.md) (luồng **CR nhỏ Fast-Track** tách riêng với luồng **BRD đầy đủ** dùng template cắm rời chờ mẫu chuẩn công ty, kèm bộ câu hỏi khảo sát BA và định hướng tách gói cài đặt theo 5 role).
- Thêm tài liệu tham chiếu [`docs/kiro-custom-agents.md`](docs/kiro-custom-agents.md) (chuẩn Kiro Custom Agents IDE 1.0+ / CLI V3+, bảng trường cấu hình, kế thừa, ưu tiên quyền và checklist chống phình).
- Thêm thư mục ví dụ giả lập nối tiếp nhau: [`examples/01-ba-analyst-examples.md`](examples/01-ba-analyst-examples.md) (CR nhỏ + BRD đầy đủ) và [`examples/02-bmad-planner-example.md`](examples/02-bmad-planner-example.md) (từ BRD → `party-mode` → `AD-n` → story EARS + `INV-N` → Handoff Kiro `Spec` Agent).
- Đưa lại **`improve-codebase-architecture`** vào gói DEV (`skills/`): chuyển `HTML-REPORT.md` sang **100% offline** (inline CSS/SVG, bỏ CDN Tailwind/Mermaid), bỏ `disable-model-invocation`, nối vào **Playbook 4** và bàn giao Kiro Built-in `Spec` Agent (`Design-First`).
- Bổ sung 7 skill theo yêu cầu (`handoff`, `prototype`, `teach`, `bmad-shard-pro`, `bmad-customize`, `bmad-advanced-elicitation`, `bmad-agent-analyst`) cùng **`research`** và **`perfect-docs`** (tổng bộ lên **28 skill dùng trực tiếp**: **16 DEV** trong `skills/` + **12 BMAD** trong `skill-packs/upstream/` + 4 nền = **32 thư mục**), đồng bộ `bmod.toml`.
- Thêm workbook kiểm chứng thực địa [`case-studies/01-kiem-chung-thuc-dia.md`](case-studies/01-kiem-chung-thuc-dia.md) (Khối A–E).
- Không thêm agent Security riêng (đã có quy trình độc lập ngoài bộ kit); script cài đặt tự động hoãn sang vòng sau.

### v0.3 — 2027-01-01

- Tách vật lý toàn bộ BMAD (11 thư mục cũ + bổ sung **`bmad-forge-idea`** = 12 thư mục) sang `skill-packs/upstream/`; giữ `skills/` chỉ còn đúng **10 skill DEV Matt Pocock** (0 Python).
- Tạo Custom Agent [`agents/bmad-planner.md`](agents/bmad-planner.md) (nạp `skill://.kiro/skill-packs/upstream/*/SKILL.md`, `knowledgeBase` `indexType: fast`, khoá `fs_write` không cho sửa `src/` và `.kiro/specs/`, tích hợp giao thức handoff sang Kiro Built-in `Spec` Agent).
- Tạo Custom Agent chỉ đọc [`agents/code-reviewer.md`](agents/code-reviewer.md) kèm tài liệu [`docs/code-reviewer.md`](docs/code-reviewer.md) (review 3 trục tách biệt: Standards, `#spec:<slug>`, Security & Banking Gate; `## QA Handoff Notes`; chế độ review Spec & Tasks trước khi code; tích hợp **`bmad-walkthrough`** khi MR lớn hoặc chạm module legacy).
- Bổ sung **Playbook 6** (Review Spec & Tasks trước khi giao Implement) vào [`docs/playbooks.md`](docs/playbooks.md).
- Cập nhật `config_utils.py` quét cả `.kiro/skill-packs/upstream` và `.kiro/skills`; cập nhật `bmod-core-tools/bmod.toml`, bỏ nhắc `bmad-advanced-elicitation` trong `bmad-forge-idea/SKILL.md`.
- Đồng bộ toàn bộ tài liệu (`ket-hop-kiro-bmad-matt-pocock.md`, `playbooks.md`, `bmad-planner.md`, `steering/kiro-spec-backbone.md`, `README.md`) sang `v0.3` (tổng 18 skill dùng trực tiếp + 4 nền BMAD).

### v0.2 — 2026-12-30

- Bổ sung 3 thư mục sẵn sàng copy: `skills/` (21 thư mục: 10 DEV Matt + 7 PM/PO/TL BMAD + 4 nền BMAD), `steering/` (4 file phân tầng), `hooks/` (`banking-guardrails.json`, `permissions.sample.yaml`, `kiroignore.sample`, `bmad-rules.sample.toml`).
- Đánh giá so sánh và loại bỏ trùng lặp (chỉ chọn 1): `code-review` (Matt), `retro` (Matt), `writing-for-agents` (Matt), `bmad-deep-recon` (BMAD), `grilling` (1-1) + `bmad-party-mode` (đa vai).
- Rút gọn từ 47 xuống **17 skill dùng trực tiếp** (+ 4 nền BMAD); giữ lại **`codebase-design`** là skill core độc lập ngôn ngữ/kiến trúc (được `tdd` gọi trực tiếp).
- Vá `kiro-integration/skills/bmad/scripts/config_utils.py` chỉ tìm `.kiro/skills`, cắt gọn `bmod.toml`, siết `description` chống auto-trigger sai trên Kiro và bổ sung **giao thức gọi / handoff sang Kiro Built-in `Spec` / `Bug Fix` Agent** (`steering/kiro-spec-backbone.md`, `bmad-agent-pm`, `bmad-agent-architect`, `bmad-agent-po`, `bmad-rules.sample.toml`).
- Tách 5 playbook thực chiến (kèm prompt mẫu) và hướng dẫn dùng `domain-modeling` / `codebase-design` theo pha Kiro Spec sang file riêng [`docs/playbooks.md`](docs/playbooks.md).
- Bổ sung tài liệu thiết kế [`docs/bmad-planner.md`](docs/bmad-planner.md) mô tả kiến trúc cô lập BMAD vào `skill-packs/upstream/`, luồng bàn giao `story-<slug>.md` → `.kiro/specs/<slug>/requirements.md` và cơ chế `knowledgeBase`.
- Bỏ rule chặn web trong `permissions.sample.yaml` và `bmad-rules.sample.toml` (allow-list mạng doanh nghiệp đã lọc sẵn).
- Viết lại kế hoạch triển khai: pull trực tiếp từ GitHub repo này và copy từ `kiro-integration/`, không qua `npx`; giải thích rõ vai trò 2 loại script Python trong BMAD.

### v0.1 — 2026-12-29

- Tách `docs/ket-hop-kiro-bmad-matt-pocock.md` sang thư mục riêng `kiro-integration/` làm điểm xuất phát cho các vòng tinh chỉnh.
- Gom kiến trúc cầu nối EARS 3 tầng, phân loại đủ 64 skill, 5 playbook ngân hàng, cấu hình bảo mật mẫu và lộ trình 4 giai đoạn.
