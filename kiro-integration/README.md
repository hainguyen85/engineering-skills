# Nghiên cứu & gói tích hợp Kiro + BMAD v7.3 + Matt Pocock

Thư mục này chứa cả **tài liệu nghiên cứu (living doc)** lẫn **bộ `skills/`, `steering/`, `hooks/` đã convert sẵn cho Kiro** — pull repo về máy làm việc là copy thẳng vào `.kiro/` để dùng, **không cần cài qua `npx`**.

- **Trục spec và thực thi duy nhất:** Kiro Specs (`.kiro/specs/`).
- **Phân vai:** BMAD v7.3 cho **PM / PO / Techlead** (thượng nguồn) · Matt Pocock cho **DEV** (0 Python).
- **Quản lý phiên bản:** living doc + Git + Changelog bên dưới.

## Trạng thái hiện tại

- **Phiên bản hiện hành:** `v0.3` (tách riêng **10 skill DEV** tại `skills/` và **8 skill BMAD + 4 nền** tại `skill-packs/upstream/`, dùng qua Custom Agent `agents/bmad-planner.md`; tổng **18 skill dùng trực tiếp**; chưa kiểm chứng thực địa).
- **Mốc nguồn:** Kiro IDE 1.x / CLI V3 · BMAD v7.3.0 · Matt Pocock `688f28b`.

## Cấu trúc

```text
kiro-integration/
├── README.md                              ← tổng quan, hướng dẫn copy nhanh, câu hỏi mở & Changelog
├── skills/                                ← 10 skill DEV Matt Pocock — 0 Python (copy vào .kiro/skills/)
│   └── grilling, to-questionnaire, domain-modeling, codebase-design,
│       diagnosing-bugs, tdd, code-review, pr, retro, writing-for-agents
├── skill-packs/upstream/                  ← 12 thư mục BMAD cô lập (copy vào .kiro/skill-packs/upstream/)
│   ├── bmad-forge-idea, bmad-distill, bmad-deep-recon, bmad-party-mode,
│   │   bmad-agent-pm, bmad-agent-architect, bmad-agent-po,
│   │   bmad-walkthrough                                        (8 skill PM/PO/TL)
│   └── bmad, bmad-facilitate, bmod-core-tools, bmod-method     (4 thành phần nền BMAD)
├── agents/
│   ├── bmad-planner.md                    ← Custom Agent thượng nguồn (copy vào .kiro/agents/)
│   └── code-reviewer.md                   ← Custom Agent review chỉ đọc, 3 trục + bmad-walkthrough
├── steering/                              ← 4 file steering phân tầng (copy vào .kiro/steering/)
├── hooks/                                 ← banking-guardrails.json + các file mẫu permissions/kiroignore/rules
├── docs/
│   ├── ket-hop-kiro-bmad-matt-pocock.md   ← tài liệu kiến trúc, đánh giá trùng lặp & lộ trình (v0.3)
│   ├── playbooks.md                       ← 6 playbook thực chiến + hướng dẫn domain-modeling / codebase-design
│   ├── bmad-planner.md                    ← kiến trúc Custom Agent bmad-planner + cơ chế knowledgeBase
│   └── code-reviewer.md                   ← kiến trúc Custom Agent code-reviewer (chỉ đọc, QA Handoff, Spec Review)
└── case-studies/
    └── README.md                          ← nhật ký kiểm chứng thực địa & tình huống áp dụng thật
```

Không tạo `CLAUDE.md` trong thư mục này (Kiro không dùng `CLAUDE.md`).

## Bảng tra cứu nhanh 18 skill dùng trực tiếp

| Vai / Vị trí | Skill | Dùng làm gì | Python / `uv` |
|---|---|---|---|
| **DEV** | `grilling` | Phỏng vấn làm rõ yêu cầu trước Kiro `Feature Spec` | Không |
| **DEV** | `to-questionnaire` | Gom mục `PENDING` thành bảng hỏi gửi BA / Risk / DBA | Không |
| **DEV** | `domain-modeling` | Giữ `GLOSSARY.md` và `docs/adr/` | Không |
| **DEV** | `codebase-design` | Skill core độc lập ngôn ngữ/kiến trúc: *deep module*, *interface*, *seam*, `DEEPENING.md`, `DESIGN-IT-TWICE.md` | Không |
| **DEV** | `diagnosing-bugs` | Dựng feedback loop đỏ + giả thuyết trước Kiro `Bugfix Spec` | Không |
| **DEV** | `tdd` | Kỷ luật seam & chống `mock drift` khi chạy `tasks.md` | Không |
| **DEV** | `code-review` | Review 2 trục Standards + `#spec:<slug>` trước MR | Không |
| **DEV** | `pr` | Viết mô tả MR có *Evidence* & *Merge Danger* cho CAB | Không |
| **DEV** | `retro` | Cải tiến checks, hooks, `AGENTS.md`, `.kiro/steering/` | Không |
| **DEV** | `writing-for-agents` | Giữ `AGENTS.md` và `.kiro/steering/` tinh gọn (đi cặp `retro`) | Không |
| **PM/PO/TL** (`upstream`) | `bmad-forge-idea` | Stress-test ý tưởng non → `HARDENED` / `KILLED` / `CLARIFIED` | Có (≥ 3.11) |
| **PM/PO/TL** (`upstream`) | `bmad-distill` | Nén BRD/biên bản họp/email dài kèm trích đoạn gốc | Có (≥ 3.11) |
| **PM/PO/TL** | `bmad-deep-recon` | Điều tra codebase, Git history, tài liệu nội bộ | Có (≥ 3.11) |
| **PM/PO/TL** | `bmad-party-mode` | Phản biện đa vai (*Hội đồng Ngân hàng*) | Có (≥ 3.11) |
| **PM/PO/TL** | `bmad-agent-pm` | John — PRD, scope nghiệp vụ | Có (≥ 3.11) |
| **PM/PO/TL** | `bmad-agent-architect` | Winston — kiến trúc, API, security, migration (`Design-First`) | Có (≥ 3.11) |
| **PM/PO/TL** | `bmad-agent-po` | Sofia — cắt `story-*.md` EARS + `INV-N`, `REPLAN` | Có (≥ 3.11) |
| **PM/PO/TL** | `bmad-walkthrough` | Dẫn đường đọc MR lớn / module legacy | Có (≥ 3.11) |

*(4 thư mục nền BMAD `bmad`, `bmad-facilitate`, `bmod-core-tools`, `bmod-method` chạy ngầm — `config_utils.py` đã sửa tự quét `.kiro/skill-packs/upstream` và `.kiro/skills`.)*

## Copy nhanh vào dự án Kiro (PowerShell, không cần `npx`)

```powershell
# Thay <TARGET_REPO> bằng đường dẫn repo dự án trên máy làm việc
$target = "<TARGET_REPO>"

# 1. Gói DEV — Steering, Hooks, 10 skill Matt Pocock (0 Python) & Custom Agent code-reviewer
New-Item -ItemType Directory -Force "$target\.kiro\steering","$target\.kiro\hooks","$target\.kiro\skills","$target\.kiro\agents" | Out-Null
Copy-Item "kiro-integration\steering\*.md" "$target\.kiro\steering\" -Force
Copy-Item "kiro-integration\hooks\banking-guardrails.json" "$target\.kiro\hooks\" -Force
Copy-Item "kiro-integration\hooks\kiroignore.sample" "$target\.kiroignore" -Force
Copy-Item "kiro-integration\skills\*" "$target\.kiro\skills\" -Recurse -Force
Copy-Item "kiro-integration\agents\code-reviewer.md" "$target\.kiro\agents\" -Force

# 2. Tuỳ chọn cho PM/PO/TL (và bật bmad-walkthrough cho MR lớn trong code-reviewer) — cần Python >= 3.11 / uv
# New-Item -ItemType Directory -Force "$target\.kiro\skill-packs\upstream","$target\_bmad\custom" | Out-Null
# Copy-Item "kiro-integration\skill-packs\upstream\*" "$target\.kiro\skill-packs\upstream\" -Recurse -Force
# Copy-Item "kiro-integration\agents\bmad-planner.md" "$target\.kiro\agents\" -Force
# Copy-Item "kiro-integration\hooks\bmad-rules.sample.toml" "$target\_bmad\custom\rules.toml" -Force
```

Áp thêm [`hooks/permissions.sample.yaml`](hooks/permissions.sample.yaml) vào `~/.kiro/settings/permissions.yaml` (ngoài repo code). Không có rule chặn web vì allow-list mạng doanh nghiệp đã kiểm soát sẵn.

## Câu hỏi mở & trọng tâm các vòng tinh chỉnh tới

1. Kiểm chứng thực địa trên máy làm việc theo checklist [mục 6.2](docs/ket-hop-kiro-bmad-matt-pocock.md#62-checklist-kiểm-chứng-thực-địa-trên-máy-ngân-hàng) (đặc biệt: `/bmad setup` tự nhận `.kiro/skills`, không có skill tự bật nhầm khi gọi Kiro Spec, hook `PreToolUse` với `python` trên Windows).
2. Ghi lại phản hồi thật vào [`case-studies/`](case-studies/README.md) sau 1 tính năng, 1 bug và 1 MR lớn đầu tiên để tinh chỉnh thêm description/steering nếu cần.

## Nhật ký tinh chỉnh (Changelog)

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
