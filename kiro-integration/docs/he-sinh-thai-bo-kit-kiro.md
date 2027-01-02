# Hệ sinh thái Bộ Kit cho Kiro: AWS Chính chủ, Cộng đồng, AI-DLC, Kiro Powers & Đối chiếu Custom Agents

Tài liệu nghiên cứu đối chiếu các bộ kit **thuần Kiro** (chính chủ AWS/Kiro và cộng đồng — không xét nhóm kit đa nền tảng như OpenSpec, Spec Kit, Superpowers hay GSD) nhằm trả lời 4 câu hỏi trọng tâm cho bộ kit [`kiro-integration/`](../README.md) (`v0.4`):

1. Hệ sinh thái kit chính chủ AWS / Kiro và starter kit thuần Kiro từ cộng đồng hiện có những gì đáng giá?
2. **AWS AI-DLC** (`awslabs/aidlc-workflows`) khác gì với gói **Kiro + BMAD v7.3 + Matt Pocock** hiện tại — nên thay thế, ghép thêm hay học hỏi gì?
3. **Cấu trúc đóng gói Kiro Power** (chuẩn mở *Agent Plugins* `plugin.json` / `POWER.md`) có ứng dụng được vào `kiro-integration/` trong môi trường ngân hàng không?
4. Đối chiếu mã nguồn **`aws-samples/sample-kiro-custom-agent-templates`** (cùng chuẩn Kiro IDE 1.x / CLI V3 mới nhất trong `awslabs/aidlc-workflows`): **có cần cập nhật lại Custom Agents** trong [`kiro-integration/agents/`](../agents/) không?

> **Mốc kiểm chứng từ nguồn gốc (Primary Source Audit):** đối chiếu trực tiếp mã nguồn GitHub (metadata, cây thư mục, `README.md`, `plugin.json`, `SKILL.md`, file agent & manifest) và tài liệu `https://kiro.dev/docs/` (gồm changelog Kiro IDE 1.7.x) vào ngày **2027-01-01**. Các số liệu sao GitHub và ngày cập nhật phản ánh đúng thời điểm tra cứu.
>
> **Bối cảnh mục tiêu áp dụng:** chỉ dùng **Kiro IDE 1.7.x** (**không dùng Kiro CLI**). Mọi công cụ/mẫu thuần CLI dưới đây chỉ ghi nhận để nắm bức tranh toàn cảnh hoặc mượn khái niệm, không áp dụng trực tiếp. Các đề xuất chỉnh sửa Custom Agent và đóng gói Kiro Power được giữ ở dạng **Backlog** để tìm hiểu kỹ và kiểm chứng thực địa trước khi quyết định triển khai.

- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [tham chiếu `kiro-custom-agents.md`](./kiro-custom-agents.md) · [`bmad-planner.md`](./bmad-planner.md) · [`code-reviewer.md`](./code-reviewer.md) · [`release-cab.md`](./release-cab.md) · [tổng quan `kiro-integration/README.md`](../README.md).

---

## 1. Hệ sinh thái Chính chủ AWS / Kiro (`kirodotdev`, `awslabs`, `aws-samples`)

Nhóm chính chủ đã phân hoá rõ thành 4 lớp: **(a) phương pháp luận SDLC**, **(b) nền tảng đóng gói & chạy nền**, **(c) danh bạ thử nghiệm Kiro Labs**, và **(d) các bộ mẫu tác vụ chuyên sâu của `aws-samples`**.

### 1.1. Các dự án flagship (`kirodotdev` & `awslabs`)

| Kho mã nguồn | Quy mô & cập nhật | Bản chất | Giá trị & lưu ý cho môi trường ngân hàng |
|---|---|---|---|
| **[`awslabs/aidlc-workflows`](https://github.com/awslabs/aidlc-workflows)** | **7.683★** · v2.12.0 · `2027-01-01` · MIT-0 | Bộ quy trình **AI-Driven Development Life Cycle (AI-DLC)** chính chủ AWS: 5 pha, 34 stage, 15 agent, 11 workflow profile, 145-event audit trail. | **Trọng tâm đối chiếu ở [Mục 3](#3-mổ-xẻ-aws-ai-dlc-v2120-so-với-gói-kiro--bmad--matt-pocock).** Có bản cài offline air-gapped (`--offline`), nhưng tự tạo hệ thống state/workflow riêng bên cạnh Kiro Specs. |
| **[`kirodotdev/KiroCrew`](https://github.com/kirodotdev/KiroCrew)** | **5.613★** · `2027-01-01` · Apache-2.0 | **Persistent workspace** chạy trên máy cá nhân/server/Docker (desktop app, web UI, CLI, Slack/Discord), dùng engine **KAS** tích hợp sẵn (không cần `kiro-cli`). | Giải bài toán chạy tác vụ dài ngày không người giám sát, lịch định kỳ, tự học bài học (`lessons`) và tổng hợp skill mới. Khác hẳn phạm vi IDE tương tác trong repo code của `kiro-integration/`; đòi hỏi thẩm định ATTT riêng nếu đưa vào mạng nội bộ. |
| **[`awslabs/cli-agent-orchestrator`](https://github.com/awslabs/cli-agent-orchestrator)** | **2.079★** · `2027-01-01` | Bộ điều phối đa agent (*multi-agent orchestration*) lấy **Kiro CLI** làm backend mặc định. | **Loại (thuần CLI):** không dùng Kiro CLI nên không áp dụng. |
| **[`kirodotdev/powers`](https://github.com/kirodotdev/powers)** | **409★** · `2026-12-30` | Kho **Kiro Powers** chính thức (31 powers: 4 theo chuẩn mới `plugin.json`, 27 theo `POWER.md` cũ). Đầy đủ danh mục tại <https://kiro.dev/powers>. | Đáng chú ý nhất là **`power-builder`** (chứa đặc tả *Agent Plugins v1.0.0* để tự đóng gói & chuyển đổi Power), cùng các power chuyên ngành: `aws-transform` (nâng cấp COBOL/Java/.NET/DB), `aws-ops-agent`, `aws-observability`, `aws-infrastructure-as-code`, `migration-to-aws`, `saas-builder`, `datadog`, `dynatrace`, `postman`, `terraform`, `localstack`. |
| **[`kirodotdev-labs/awesome-kiro`](https://github.com/kirodotdev-labs/awesome-kiro)** | **69★** · `2026-05-10` | Danh bạ chính thức do cộng đồng & Amazonians tổng hợp dưới tổ chức Kiro Labs. | Cổng tra cứu nhanh steering, skills, hooks, orchestrators và mẫu `aws-samples` mới phát sinh. |

### 1.2. Các bộ mẫu chuyên biệt trong `aws-samples`

| Kho mã nguồn | Quy mô & cập nhật | Cấu trúc kỹ thuật | Điểm đáng học cho `kiro-integration/` |
|---|---|---|---|
| **[`aws-samples/sample-kiro-cli-prompts-for-product-teams`](https://github.com/aws-samples/sample-kiro-cli-prompts-for-product-teams)** | 49★ · `2026-11-06` | `.kiro/steering/` (`always` + `manual` + `specialist-*.md` `fileMatch`) + `.kiro/hooks.json` (17 hooks). Luồng: *Deep Market Research → PRFAQ → PRD → Interactive HTML Prototype*. | Xuất thẳng `.kiro/specs/[product]/requirements.md` ở pha PRD và có *Challenge Check* phản biện giả định PRFAQ. Cách dùng **`specialist-*.md` (`fileMatch`)** tự nạp theo loại tài liệu đang sửa rất đáng tham khảo cho `ba-analyst`. |
| **[`aws-samples/sample-ai-driven-modernization-with-kiro`](https://github.com/aws-samples/sample-ai-driven-modernization-with-kiro)** | 5★ · `2026-12-14` | `.kiro/{steering,guides,skills,settings,agents/modernization-agent.json}`. Quy trình 6 giai đoạn: *As-Is → Requirements → To-Be (+ Compliance Matrix & Cutover) → Task Lists → Pre-Execution Validation → Execution*. | **Thuần CLI** (`kiro-cli chat`), không copy trực tiếp; chỉ tham khảo ý tưởng tách **`.kiro/guides/`** với `.kiro/skills/` và có riêng **Stage 5 Pre-Execution Validation**. |
| **[`aws-samples/sample-kiro-custom-agent-templates`](https://github.com/aws-samples/sample-kiro-custom-agent-templates)** | 5★ · `2026-07-22` | 7 Custom Agent dạng **JSON (schema CLI v2 cũ)** cho vận hành AWS + 2 file skill phẳng `.kiro/skills/*.md`. | **Loại phần schema (thuần CLI v2)** — phân tích chi tiết và ghi nhận bài học bảo mật vào Backlog tại [Mục 5](#5-nghiên-cứu-aws-samplessample-kiro-custom-agent-templates--backlog-cân-nhắc-cho-custom-agent). |
| **[`aws-samples/sample-aidlc-v2-kiro-power`](https://github.com/aws-samples/sample-aidlc-v2-kiro-power)** | 1★ · `2026-09-05` | Kiro Power legacy (`POWER.md` + `steering/`), thực chất là script clone nhánh `v2` cũ của `aidlc-workflows` và chạy `make build-kiro`. | **Đã lạc hậu** so với trình cài đặt native/copy-runtime của `awslabs/aidlc-workflows` v2.12.0; lại đòi Node.js và Internet. Không nên dùng. |
| **[`aws-samples/sample-devops-kiro-integration`](https://github.com/aws-samples/sample-devops-kiro-integration)** | 1★ · `2026-10-03` | CloudWatch → AWS DevOps Agent → EventBridge/SQS → CodeBuild chạy **Kiro CLI headless** + `.kiro/steering/remediation-agent.md` → mở PR để người duyệt. | **Loại (thuần CLI headless)** + đòi AWS Support plan & Kiro API key. |
| **[`aws-samples/sample-kiro-power-config-drift-audit`](https://github.com/aws-samples/sample-kiro-power-config-drift-audit)** | 0★ · `2026-12-16` *(AWS Prescriptive Guidance)* | Kiro Power (`POWER.md` + 3 steering) kiểm toán drift `dev → uat → prod`, 20 check WAF + mẫu `/pre-mr-check` (`inclusion: manual`), hook `PostFileSave` và mẫu GitLab CI headless *(bỏ qua phần CI vì thuần CLI)*. | **Rất đáng đọc phần chạy trên Kiro IDE:** xác nhận cách cài Power offline từ thư mục cục bộ cho repo private, mở rộng quy tắc qua `.kiro/steering/*-custom-rules.md` (`inclusion: manual`), và lưu ý thực địa: `PostFileSave` **không** kích hoạt khi file bị sửa bằng shell và hook copy tay cần mở phiên mới mới nạp. |

### 1.3. Lưu ý đặc thù cho môi trường chỉ dùng **Kiro IDE 1.7.x** (không CLI)

Đối chiếu từ changelog Kiro IDE 1.7.x (`1.7.2` → `1.7.76`) và tài liệu chính thức:

- **Tận dụng trọn vẹn tính năng độc quyền của IDE:** **Correctness (Property-Based Testing / PBT)**, **Powers panel UI** (*Import power from a folder* + *Check for Updates*), **Agent Hooks panel**, **Agent Picker / "Build with spec"** (chuyển agent ngay giữa phiên không mất lịch sử chat).
- **Memories view tập trung (1.7.25 / 1.7.43) & cảnh báo steering phình to:** cho phép rà soát/xoá mọi memory Kiro lưu trên tất cả repo (lọc theo *This workspace*) — hữu ích để kiểm tra tránh lưu nhầm dữ liệu nhạy cảm ngân hàng; đồng thời IDE 1.7.x tự cảnh báo khi steering `always` quá dài.
- **Compaction control (1.7.76):** cho phép cấu hình `kiroAgent.compaction.autoCompactionThreshold` khi chạy phiên phân tích BRD dài với `bmad-planner`.
- **Workspace Trust & `Developer: Reload Window` (bắt buộc):** thư mục chưa được *Trust* (ở *Restricted Mode*) sẽ **khoá toàn bộ hooks (`.kiro/hooks/*.json`), user MCP và Custom Agents**. Sau khi Trust hoặc copy thêm hook mới, cần chạy **`Developer: Reload Window`** (Command Palette) hoặc mở phiên mới. *(Lưu ý: Kiro IDE 1.x không chạy `.kiro.hook` cũ và bản 1.7.54 đã gỡ hẳn Tab Autocomplete.)*
- **Điểm cần kiểm chứng riêng trên IDE không CLI (`type: knowledgeBase`):** trong tài liệu Kiro, các lệnh `/knowledge add` / `/knowledge show` nằm ở CLI; cần kiểm chứng thực địa ở mục D4 của [`01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md) xem Kiro IDE 1.7.x có tự đánh chỉ mục `type: knowledgeBase` trong `bmad-planner.md` mà không cần CLI không. Nếu không, thay bằng `bmad-deep-recon` đọc trực tiếp `./docs` + `file://`.

*(Các mẫu thử nghiệm khác trong danh bạ Kiro Labs: `aws-samples/sample-kiro-cli-multiagent-development` — quy trình 5 agent trên Kiro CLI; `aws-samples/sample-kiro-harness-hive` — skill sinh multi-agent harness plan-execute-evaluate; `aws-samples/sample-e2e-product-development-with-kiro` — Agent Lattice cho design thinking.)*

---

## 2. Bộ Starter Kit, Boilerplate & Công cụ Thuần Kiro từ Cộng đồng

Nhóm cộng đồng tập trung vào dựng nhanh khung `.kiro/` (steering, hooks, spec template) và quản trị cấu hình Kiro. **Lưu ý sống còn về tương thích phiên bản:** theo mã nguồn `awslabs/aidlc-workflows` (`harness/kiro-ide/manifest.ts`), **Kiro IDE 1.x không còn thực thi định dạng hook `.kiro.hook` cũ (IDE 0.x)** mà chỉ chạy `.kiro/hooks/*.json` (schema v1/v2). Nhiều repo cộng đồng cũ vẫn giữ `.kiro.hook` nên cần kiểm tra kỹ trước khi copy.

### 2.1. Các starter kit & boilerplate tiêu biểu

| Kho mã nguồn | Quy mô & cập nhật | Thành phần cung cấp | Đánh giá tương thích & tính ứng dụng |
|---|---|---|---|
| **[`awsdataarchitect/kiro-best-practices`](https://github.com/awsdataarchitect/kiro-best-practices)** | **228★** · `2025-08-08` | 11 file steering `always` (AWS CLI, CDK, Docker, Git, MCP, Python, React, Security, Testing, TypeScript) + 17 hook tự động/thủ công/tuỳ chọn. | **Cảnh báo lỗi thời:** toàn bộ hook vẫn dùng đuôi `.kiro.hook` (IDE 0.x) và đẩy cả 11 steering vào `always` (dễ tốn ngân sách ngữ cảnh 40k/100k). Chỉ nên lấy ý tưởng nội dung quy tắc, không copy nguyên cấu hình. |
| **[`BinarySword/kiro-project-template`](https://github.com/BinarySword/kiro-project-template)** | 21★ · `2026-09-16` *(nhánh `develop`)* | CLI `npx create-kiro-project` (`--add`, `--dry-run`) + `setup.sh` (`--headless`): **47 steering docs** (đánh số `00`–`74`, phân loại rõ `always` / `fileMatch` / `manual`), **48 hooks**, **13 stack presets** (T3, Next/Supabase, React, FastAPI…), mẫu `_TEMPLATE/` và `_BUGFIX_TEMPLATE/` + 4 spec ví dụ. | **Bộ template cộng đồng bài bản nhất.** Cách đánh số ưu tiên steering (`00–03 Core`, `40–52 Domain`, `70–74 Review/Audit`) và tách mẫu `_BUGFIX_TEMPLATE/` khá gọn; tuy nhiên 47 steering + 48 hooks quá đồ sộ và thiên về web startup hơn là backend/ngân hàng. |
| **[`jcarriolaa/kiro-starter-kit`](https://github.com/jcarriolaa/kiro-starter-kit)** | 3★ · `2026-03-12` | Tài liệu tiếng Tây Ban Nha: 7 steering templates, 5 `.kiro.hook`, 4 MCP config, 4 custom agents `.json` (`code-reviewer`, `data-engineer`, `aws-architect`, `backend-developer`), script bash. | Dùng `.kiro.hook` cũ và agent JSON cũ; không có điểm vượt trội so với `kiro-integration/`. |
| **[`gvatsal60/kiro-powers`](https://github.com/gvatsal60/kiro-powers)** | 0★ · `2026-12-28` | Kho mẫu Kiro Powers theo **chuẩn mới `plugin.json` + `skills/`**, hiện có power **`java-migration`** (JDK 8/11/17/21/25 + OpenRewrite recipes). | Kho nhỏ nhưng chuẩn cấu trúc `plugin.json` rất sạch; riêng skill `java-migration` đáng tham khảo nếu ngân hàng có bài toán nâng cấp Java legacy. |
| **[`jonmatum/kiro-setup`](https://github.com/jonmatum/kiro-setup)** | 0★ · `2026-04-18` | `npx kiro-setup` dựng khung `.kiro/` tối giản (`default.json`, `mcp.json`, 2 steering, 3 file skill phẳng). | Quá sơ khai và dùng skill phẳng `.kiro/skills/*.md` thay vì chuẩn `<name>/SKILL.md`. |

### 2.2. Công cụ quản trị cấu hình & tiện ích thuần Kiro (từ `awesome-kiro`)

| Dự án | Vai trò | Khi nào đáng xem xét |
|---|---|---|
| **[`kiro-generator/kiro-generator`](https://github.com/kiro-generator/kiro-generator)** | Rust CLI sinh cấu hình Kiro agent có kế thừa TOML & template. | Khi số lượng Custom Agent/profile tăng lớn cần sinh cấu hình theo ma trận. |
| **[`staneslevski/Kiro-Settings-Manager`](https://github.com/staneslevski/Kiro-Settings-Manager)** | Python CLI quản lý gói bundle gồm skills, steering và hooks cho Kiro. | Nguồn tham khảo khi viết script cài đặt theo 5 role profile của `kiro-integration/`. |
| **[`davide-desio-eleva/kirograph`](https://github.com/davide-desio-eleva/kirograph)** | Đồ thị tri thức mã nguồn (tree-sitter + MCP tra cứu symbol/call-graph), chạy **100% cục bộ**. | Đáng thử cho các service ngân hàng legacy lớn để giảm token đọc codebase. |
| **[`mikeartee/kiro-steering-docs`](https://github.com/mikeartee/kiro-steering-docs)** · **[`johndiv/kiro-adr-skill`](https://github.com/johndiv/kiro-adr-skill)** · **[`requix/kiro-team`](https://github.com/requix/kiro-team)** · **[`bonarjs/kiro-bmad-setup`](https://github.com/bonarjs/kiro-bmad-setup)** | Thư viện steering theo danh mục, skill sinh ADR tự đánh số, mẫu điều phối đa agent dùng Git worktree, và CLI cài BMAD cho Kiro. | Tham khảo chọn lọc; riêng `kiro-bmad-setup` chỉ cài BMAD nguyên khối chứ không cô lập/lọc trùng với Kiro Specs như `kiro-integration/`. |

---

## 3. Mổ xẻ AWS AI-DLC (v2.12.0) so với Gói Kiro + BMAD + Matt Pocock

### 3.1. Giải phẫu kiến trúc thật của `awslabs/aidlc-workflows` v2.12.0

Khác với hình dung ban đầu rằng AI-DLC chỉ là vài file steering, bản **v2.12.0** là một **động cơ quy trình phần mềm (deterministic workflow engine)** hoàn chỉnh, chia 2 lớp rõ rệt:

```mermaid
flowchart LR
    subgraph CORE["1 Core Tất định (Byte-shared)"]
        ENG["aidlc engine (Native binary / Bun)\n34 stages · 11 profiles · Guard Policy\n145-event audit shards · state machine"]
        MEM["Workspace shell: aidlc/spaces/default/\nmemory/ · knowledge/ · intents/"]
        ENG <--> MEM
    end

    subgraph KIRO["Harness Kiro IDE 1.x / CLI v3 (.kiro/)"]
        COND["Conductor: .kiro/agents/aidlc-aidlc.md\n(invoke_sub_agent / orchestrate_subagent)"]
        DEL["15 Persona Agents (.kiro/agents/aidlc-*-agent.md)\n11 domain + 3 reviewers + 1 composer"]
        HOOKS["5 Hook v2 (.kiro/hooks/aidlc-*.json)\nrecord-human-turn · guard-tool-call (exit 2)\nlog-subagent · session-start · continue-workflow"]
        COND --> DEL
        HOOKS -. "cưỡng chế approval & freeze" .-> COND
    end

    COND <--> ENG
```

- **5 pha / 34 stage:** *Phase 0 Initialization* (3 stage chạy tự động < 1 giây không cần LLM) → *Phase 1 Ideation* (7 stage: Intent Capture, Market Research, Feasibility, Scope, Team Formation, Rough Mockups, Approval) → *Phase 2 Inception* (9 stage: Reverse Engineering 2-link cho brownfield, Practices Discovery, Requirements, User Stories mob, Refined Mockups, Domain Design, Units Generation DAG, Contract Design, Delivery Planning) → *Phase 3 Construction* (8 stage: Functional/NFR Design, Code Gen, Code Review, Build & Test, CI Pipeline — mặc định chạy **Unit-major tuần tự + Walking Skeleton** có biên lai `CHECKPOINT_VERIFICATION_RECORDED`, hoặc **swarm song song trên worktree**) → *Phase 4 Operation* (7 stage: Deploy Pipeline, Provisioning, Observability, Incident Response, Performance Validation, Feedback Loop).
- **11 Workflow Profiles** tự thích nghi theo rủi ro: `enterprise` (31/31 stage, *Comprehensive*, bật sẵn `collaborators`), `feature` (31/31, *Standard*), `mvp` (20/31), `classic` (15/31), `infra` (12/31), `refactor` (7/31), `security-patch` (7/31), `express` (7/31), `bugfix` (6/31), `poc` (5/31), `workshop` (23/31) — cộng thêm **Adaptive Composer** (`/aidlc compose`) tự ghép lộ trình stage nếu đề bài đặc thù.
- **15 Agent có chế độ cộng tác đa dạng:** `inline`, `subagent` (hub-and-spoke), `mob` (song song như User Stories), `pipeline` (chuỗi có biên lai như Reverse Engineering). Có sẵn `aidlc-compliance-agent` và `aidlc-devsecops-agent` chạy ở vai trò hỗ trợ.
- **Kiểm soát kỷ luật bằng hook cứng:** `aidlc-record-human-turn` ghi lại câu trả lời thật của người dùng; `aidlc-guard-tool-call` (`PreToolUse`, mã thoát `exit 2`) chặn cứng agent tự ý duyệt cổng (*human-presence guard*), sửa tài liệu đã đóng băng review (*review freeze*), hoặc chạy lệnh vượt kế hoạch đã duyệt.

### 3.2. Bảng đối chiếu 10 chiều với `kiro-integration/` (`v0.4`)

| Tiêu chí | AWS AI-DLC (`v2.12.0`) | `kiro-integration/` (`v0.4`: Kiro + BMAD v7.3 + Matt) | Nhận định cho môi trường Ngân hàng |
|---|---|---|---|
| **1. Quan hệ với Kiro Built-in Specs** | **Thay thế hoàn toàn bằng trục riêng (`aidlc/spaces/...`)** — người dùng chuyển sang agent `aidlc` và không chạy Kiro `Spec` / `Bug Fix` Agent. | **Tận dụng 100% Kiro Built-in `Spec` & `Bug Fix` Agent** (`Requirements-First`/`Design-First`, `Analyze Requirements`, Correctness PBT, `Unchanged Behavior`, Wave execution). | **Lợi thế lớn của `kiro-integration/`:** không bỏ phí tính năng cốt lõi nhất của Kiro IDE (nhất là PBT cho bất biến tiền tệ và `SHALL CONTINUE TO` cho bugfix). |
| **2. Độ phủ vòng đời SDLC** | Phủ trọn **Ideation → Inception → Construction → Operation** (34 stage, có cả IaC, Provisioning, Observability, Incident Response, Compliance, DevSecOps). | Tập trung **BA/PM/PO/TL → Kiro Spec/Code → Review 3 trục → QA → Release/CAB & Postmortem**; cố ý không chồng lấn lên bộ phận Security/Infra độc lập. | AI-DLC phủ rộng hơn ở nhánh AWS Cloud/DevOps; `kiro-integration/` khớp hơn với cơ cấu phân tách bộ phận thực tế ở ngân hàng (có đội Infra/Security/DBA/CAB riêng). |
| **3. Độ gọn nhẹ & chi phí vận hành** | **Nặng:** cài binary `aidlc` (hoặc Bun copy-runtime), sinh 16 file agent + 5 hook + thư mục `aidlc/` + `aidlc-active-memory.md`, ghi đè `.kiro/settings/cli.json`. Profile `enterprise` chạy 31 stage tốn rất nhiều token/lượt. | **Gọn, phân tầng theo role:** gói DEV gồm 16 thư mục Markdown (**0 Python, 0 binary, 0 Bun**), 5 steering, 1 hook JSON, 3 Custom Agent. | **`kiro-integration/` thắng lớn ở bước áp dụng thực tế cho DEV:** dễ vượt qua kiểm duyệt ATTT vì chỉ là file text/Markdown + 1 script hook ngắn minh bạch. |
| **4. Yêu cầu Model LLM** | Khuyến cáo cứng **Claude Opus 5.5** cho conductor (tài liệu chính thức cảnh báo model yếu hơn dễ bỏ qua bước reviewer/learnings và vượt gate). | Linh hoạt trên các model mặc định của Kiro (`auto` / Sonnet / Opus) nhờ chia nhỏ bước thủ công và để Kiro Specs giữ gate. | Quan trọng với ngân hàng bị giới hạn quota/model được cấp phép trên Kiro Enterprise. |
| **5. Kiểm toán & cưỡng chế tuân thủ** | **Cực mạnh:** 145-event audit shards commit cùng Git, human-presence hard block (`exit 2`), `CHECKPOINT_VERIFICATION_RECORDED` (chống agent tự bịa kết quả test), Guard Policy `strict`. | Dựa vào Git history, `.kiro/specs/`, báo cáo 3 trục của `code-reviewer`, hồ sơ 5 phần của `release-cab` và `banking-guardrails.json`. | **Điểm AI-DLC vượt trội hẳn** — là nguồn ý tưởng quý nhất để nâng cấp tính kỷ luật cho `kiro-integration/`. |
| **6. Kỷ luật code sâu & sửa bug khó** | Tập trung vào quản trị SDLC (Unit DAG, Plan Approval, Build & Test); không có quy trình chẩn đoán bug 6 pha hay lý thuyết *deep module*. | Có **`diagnosing-bugs`** (feedback loop đỏ + 3–5 giả thuyết), **`codebase-design`** (*deep module*, `DESIGN-IT-TWICE.md`), **`tdd`** (seam & chống `mock drift`), **`domain-modeling`** (`GLOSSARY.md`). | **`kiro-integration/` mạnh hơn rõ ở chất lượng kỹ thuật của DEV** trên codebase brownfield phức tạp. |
| **7. Nghiệp vụ & phản biện thượng nguồn** | Có `aidlc-product-agent`, `aidlc-compliance-agent`, mob User Stories; không có cơ chế *Hội đồng phản biện đối kháng* tự do kiểu `party-mode` / `forge-idea`. | Có **`bmad-forge-idea`**, **`bmad-party-mode`** (Hội đồng Ngân hàng), **`bmad-distill`** (nén BRD/biên bản có trích đoạn), **`bmad-deep-recon`**, **`to-questionnaire`**. | `kiro-integration/` linh hoạt hơn khi xử lý đầu vào hỗn độn kiểu Việt Nam/ngân hàng (email, biên bản họp, BRD dài). |
| **8. Triển khai Offline / Air-gapped** | Hỗ trợ tốt qua `install.sh --from <dir> --offline` (kiểm SHA-256) hoặc `aidlc-copy-runtime-*.tar.gz` (cần Bun). Nhưng phải duyệt chạy file thực thi binary `aidlc` hoặc Bun trên máy trạm ngân hàng. | Pull Git nội bộ + copy thẳng file text; gói DEV 0 runtime ngoài; gói PM/TL chỉ cần Python ≥ 3.11 + 3 wheel (`PyYAML`, `Jinja2`, `MarkupSafe`). | Dễ qua cổng kiểm soát phần mềm nội bộ (IT Security whitelist) hơn nhiều so với cài thêm binary bên thứ 3. |
| **9. Kiro IDE vs Kiro CLI parity** | Đã kiểm chứng thực địa cực sâu trên Kiro IDE 1.1.70–1.2.37 và Kiro CLI 2.24.1–2.33.0 (kể cả bẫy *Restricted Mode*, *Reload Window*, *delegate shell allow inheritance*). | Đang chờ kiểm chứng thực địa trên máy ngân hàng theo [`case-studies/01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md). | Kinh nghiệm thực địa của `harness/kiro-ide/manifest.ts` giúp ta vá trước nhiều bẫy Kiro mà chưa cần vấp phải! |
| **10. Tuỳ biến mẫu tài liệu nội bộ** | Rất mạnh qua `aidlc/spaces/<space>/knowledge/<agent>/` và `memory/org.md` (không sửa file framework để nâng cấp không mất). | Mềm dẻo qua `.kiro/steering/`, `_bmad/custom/facilitate-templates/` và `knowledgeBase`. | Cả hai đều tách được chuẩn nội bộ khỏi mã nguồn framework. |

### 3.3. Kết luận chiến lược: Có nên thay thế hay ghép AI-DLC không?

- **KHÔNG nên thay `kiro-integration/` bằng AI-DLC, và cũng KHÔNG nên chạy song song cả hai trong cùng 1 repo code:**
  1. Hai hệ thống xung đột trực tiếp ở trục thực thi (AI-DLC thay Kiro Specs bằng `aidlc/spaces/...` và chiếm quyền `chat.defaultAgent: "aidlc"` trong `.kiro/settings/cli.json`).
  2. AI-DLC đòi chạy binary/Bun, khuyến nghị cứng model mạnh nhất (Opus 5.5) và có đường cong học tập/ceremony cao cho đội ngũ đang làm quen Kiro.
  3. AI-DLC chỉ thật sự đáng cân nhắc **thử nghiệm riêng (pilot)** cho một dự án *greenfield AWS-native* quy mô lớn nơi toàn bộ hạ tầng, IaC và CI/CD nằm trên AWS và tổ chức cho phép cài native binary `aidlc` + dùng model cao cấp nhất.
- **5 bài học rút ra từ mã nguồn AI-DLC (ghi nhận cho thực địa & Backlog):**
  1. **Cơ chế `effect: deny` và chặn shell metacharacters** trong Custom Agents (lưu vào Backlog ở [Mục 5](#5-nghiên-cứu-aws-samplessample-kiro-custom-agent-templates--backlog-cân-nhắc-cho-custom-agent) để tìm hiểu kỹ trước khi áp dụng).
  2. **Nguyên lý *Walking Skeleton* + biên lai kiểm chứng (*Verification Receipt*):** với tính năng lớn trong `tasks.md`, ép lát cắt đầu tiên phải chạy end-to-end thật và lưu bằng chứng lệnh test exit 0 trước khi chạy các Wave sau.
  3. **Ràng buộc Workspace Trust & Reload Window trên Kiro IDE 1.7.x:** đã đưa vào workbook [`01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md) — nếu thư mục chưa được **Trust** và chạy **`Developer: Reload Window`**, mọi hook trong `.kiro/hooks/` và Custom Agent sẽ âm thầm không chạy.
  4. **Lưu ý trigger `Stop` hook trên Kiro IDE:** `Stop` bắn ở cuối **mỗi lượt trả lời của assistant** (không phải lúc đóng hội thoại), nên hook `Stop` trong `banking-guardrails.json` cần chạy cực nhanh (< 1 giây) và chỉ in cảnh báo khi thật sự phát hiện file nhạy cảm đã stage để tránh làm phiền mỗi lượt chat.
  5. **Tư duy *Workflow Profile* theo mức rủi ro:** bộ kit hiện tại đã đi đúng hướng này ở [`ba-analyst.md`](./ba-analyst.md) (tách *CR nhỏ Fast-Track* vs *BRD đầy đủ*); có thể mở rộng bảng chọn nhanh profile tương tự ở đầu `playbooks.md` (Bugfix / CR nhỏ / Tính năng chuẩn / Tính năng lõi rủi ro cao).

---

## 4. Cấu trúc Đóng gói Kiro Power: Có Ứng dụng Được vào Bộ Kit Không?

### 4.1. Giải phẫu chuẩn Kiro Power mới (*Agent Plugins Specification*)

Đối chiếu trực tiếp từ `kirodotdev/powers/power-builder/skills/agent-plugins-reference/SKILL.md` và `kiro.dev/docs/powers/`: Kiro Powers đã chuyển sang chuẩn mở trung lập **Agent Plugins** (`agent-plugins.org` v1.0.0 / v1.1.0), vẫn tương thích ngược với định dạng cũ `POWER.md`.

```text
my-kiro-power/                       # Chuẩn mới: Agent Plugins (khuyến nghị)
├── plugin.json                      # Bắt buộc: $schema, name, version, description, author, keywords
├── skills/                          # Tuỳ chọn: mỗi thư mục con chứa 1 SKILL.md chuẩn Agent Skills
│   └── <skill-name>/
│       ├── SKILL.md                 # Bắt buộc cho mỗi skill (khuyến nghị 400–800 dòng, < 2MB/skill)
│       ├── scripts/                 # Tuỳ chọn: script hỗ trợ (< 500 dòng/file)
│       ├── references/              # Tuỳ chọn: tài liệu tham chiếu (thay steering/*.md của bản cũ)
│       └── assets/                  # Tuỳ chọn: template, config mẫu
├── mcp.json                         # Tuỳ chọn: khai báo MCP server ($schema + type: stdio/streamable-http)
├── hooks.json                       # Tuỳ chọn (Agent Plugins v1.1.0 / Kiro CLI ≥ 3.9.0)
└── dev.kiro/                        # Tuỳ chọn: phần mở rộng riêng của Kiro (overview/steering)
```

*(Định dạng cũ `POWER.md` + `steering/*.md` + `mcp.json` vẫn chạy trên Kiro IDE, nhưng Kiro Team đã cung cấp skill `migrate-plugin` khuyến nghị chuyển sang `plugin.json` + `skills/`.)*

**Cơ chế cài đặt & tương thích mạng ngân hàng (đã xác nhận từ `kiro.dev/docs/powers` & `sample-kiro-power-config-drift-audit`):**
- Kiro chỉ hỗ trợ *Import from GitHub/GitLab* với kho **public**.
- Với kho **private / mạng nội bộ ngân hàng**, Kiro hỗ trợ **Import power from a folder**: clone repo Git nội bộ về máy → mở bảng **Powers → Add Custom Power → Import power from a folder** → trỏ vào thư mục chứa `plugin.json`. Khi repo nội bộ có bản mới, pull về rồi bấm **Check for Updates → Update Power**.

### 4.2. Ánh xạ từng thành phần của `kiro-integration/` vào Kiro Power

| Thành phần của `kiro-integration/` | Đóng gói vào Kiro Power được không? | Phân tích kỹ thuật & ràng buộc ngân hàng |
|---|---|---|
| **`skills/` (16 skill DEV Matt Pocock — 0 Python)** | **ĐƯỢC (khớp 100%)** | Đúng bản chất `plugin.json` + `skills/*/SKILL.md` của *Agent Plugins v1.0.0*, hoàn toàn không cần MCP hay Python. |
| **`skill-packs/upstream/` (16 thư mục BMAD: 12 skill + 4 nền)** | **KHÔNG NÊN** | (1) Power cài ở mức IDE/global và kích hoạt theo từ khoá sẽ làm **rò skill BMAD sang `Default`/`Spec` agent của DEV** — phá vỡ kiến trúc cô lập hiện tại; (2) `bmad` dùng `config_utils.py` quét đường dẫn workspace `.kiro/skill-packs/upstream` và sinh `_bmad/` tại gốc repo, không khớp mô hình `${PLUGIN_ROOT}` của Power; (3) nhiều thư mục vượt cấu trúc skill phẳng tiêu chuẩn. |
| **`agents/*.md` (`bmad-planner`, `code-reviewer`, `release-cab`)** | **KHÔNG ĐƯỢC** | Đặc tả *Agent Plugins* (`plugin.json`) **không hỗ trợ đóng gói Custom Agents** (`.kiro/agents/*.md`). |
| **`steering/` (`always` & `fileMatch` như `kiro-spec-backbone.md`, `banking-security.md`, `db-migration-safety.md`)** | **KHÔNG NÊN** | Power nạp **động theo từ khoá (on-demand)** chứ không đảm bảo luôn bám version chặt theo từng repo code như `.kiro/steering/` commit trong Git; lại phụ thuộc từng cá nhân nhớ cài Power trên IDE. |
| **`hooks/banking-guardrails.json`** | **CHƯA NÊN** | `hooks.json` trong Power mới nằm ở *Agent Plugins v1.1.0*; trên máy ngân hàng cần giữ hook an toàn Git nằm chắc trong `.kiro/hooks/` của repo để kiểm soát theo từng dự án. |
| **`permissions.sample.yaml` & `.kiroignore`** | **KHÔNG ĐƯỢC** | Là chính sách bảo mật tầng máy trạm (`~/.kiro/settings/`) và gốc repo (`.kiroignore`), không thuộc phạm vi Power. |

### 4.3. Kết luận: Nên ứng dụng Kiro Power theo **Mô hình Lai (Hybrid)** ở vòng sau *(Backlog)*

**Không thể** đóng gói toàn bộ `kiro-integration/` thành 1 Kiro Power duy nhất để thay thế `.kiro/`. Tuy nhiên, vì bạn **chỉ dùng Kiro IDE 1.7.x (không dùng CLI)** nên rào cản đồng bộ Power local-folder sang CLI không tồn tại — **Mô hình Lai** trở nên rất gọn khi nhân rộng sang nhiều repo microservice (Giai đoạn 3):

```mermaid
flowchart TB
    subgraph REPO["1. Repo Contract (Commit trong mỗi repo dự án — CỰC MỎNG)"]
        ST[".kiro/steering/ (5 file: always/auto/fileMatch)"]
        AG[".kiro/agents/ (bmad-planner, code-reviewer, release-cab)"]
        HK[".kiro/hooks/banking-guardrails.json + .kiroignore"]
        UP[".kiro/skill-packs/upstream/ (chỉ repo/máy có PM/PO/TL)"]
    end

    subgraph MACHINE["2. Chính sách máy trạm (Ngoài repo)"]
        PERM["~/.kiro/settings/permissions.yaml (deny cứng thắng mọi rule)"]
    end

    subgraph POWER["3. Kiro Powers nội bộ (Backlog — cài 1 lần từ folder clone trên Kiro IDE 1.7.x)"]
        P1["Power 1: banking-dev-skills\nplugin.json + 16 skill Matt Pocock (0 Python)\n→ khỏi copy lặp 16 thư mục vào 20 repo service"]
        P2["Power 2+: Domain Powers tuỳ chọn\n(vd: env-drift-audit, java-migration, internal-api-mcp)"]
    end

    REPO --> KIRO["Kiro IDE 1.7.x"]
    MACHINE --> KIRO
    POWER -. "on-demand qua keyword / includePowers" .-> KIRO
```

- **Điều kiện cần kiểm chứng trên Kiro IDE 1.7.x trước khi cân nhắc tách sang Power (tránh lỗi tham chiếu):**
  1. Thử *Powers panel → Add Custom Power → Import power from a folder* với 1 Power nhỏ trên máy làm việc.
  2. Kiểm tra `code-reviewer.md` và `release-cab.md` hiện tham chiếu `skill://.kiro/skills/code-review/SKILL.md` và `skill://.kiro/skills/pr/SKILL.md`: nếu chuyển 16 skill DEV vào Power, cần xác nhận Custom Agent trên Kiro IDE 1.7.x có truy cập skill từ Power qua `includePowers: true` (hoặc giữ lại đúng 2 skill `code-review`, `pr` trong `.kiro/skills/`).
  3. **Trạng thái hiện tại (Backlog):** giữ nguyên cách copy file ở `v0.4` cho tới khi kiểm chứng thực địa xong và thực sự cần nhân rộng sang nhiều repo service.

---

## 5. Nghiên cứu `aws-samples/sample-kiro-custom-agent-templates` & Backlog Cân nhắc cho Custom Agent

### 5.1. Giải phẫu `aws-samples/sample-kiro-custom-agent-templates`

Kiểm tra trực tiếp toàn bộ 15 file trong kho (`pushed: 2026-07-22`, 5★):
- Gồm **7 file agent JSON không có đuôi `.json`**: `AWS-Troubleshooting-Agent` (agent duy nhất có quyền ghi hạn chế), `AWS-Radar-Agent`, `AWS-Solutions-Architect-Agent`, `AWS-Cost-Optimizer-Agent`, `AWS-DevOps-Agent`, `AWS-SRE-Incident-Agent`, `AWS-GameDev-AI-Agent`.
- Gồm **2 file skill phẳng** đặt trực tiếp dưới `.kiro/skills/`: `well-architected-framework.md` và `game-development-ai.md`, được gọi qua `"resources": ["skill://.kiro/skills/well-architected-framework.md"]`.

**Phát hiện quan trọng về schema (đối chiếu 3 nguồn):**

| Yếu tố cấu hình | `sample-kiro-custom-agent-templates` (`2026-07`) | `kiro-integration/agents/*.md` (`v0.4`) | `awslabs/aidlc-workflows` `harness/kiro-ide/` (`2027-01-01`) & `kiro.dev/docs/` |
|---|---|---|---|
| **Định dạng file** | JSON (không có đuôi `.json`) | **Markdown + YAML frontmatter (`.md`)** | **Markdown + YAML frontmatter (`.md`)** *(ghi rõ không còn ship agent JSON v1)* |
| **Khai báo quyền** | `allowedTools`, `toolsSettings.shell.{allowedCommands,deniedCommands}`, `toolsSettings.write.allowedPaths` **(CLI v2 cũ — đã deprecated)** | `permissions.rules` (`capability`, `match`, `effect`) **(IDE 1.x / CLI V3+ chuẩn mới)** | `permissions.rules` (`capability`, `match`, `exclude`, `effect`: `allow` / `ask` / `deny`) **(IDE 1.x / CLI V3+ chuẩn mới)** |
| **Phím tắt & Model** | `keyboardShortcut` (đã bỏ ở V3), `model: "claude-sonnet-4"` | Không hardcode model & không dùng `keyboardShortcut` | Không dùng `keyboardShortcut` |
| **Định dạng Skill** | Flat file `.kiro/skills/well-architected-framework.md` | Chuẩn Agent Skills `.kiro/skills/<name>/SKILL.md` | Chuẩn Agent Skills `.kiro/skills/<name>/SKILL.md` |
| **Hardening & Chống lách luật** | **Có `deniedCommands` rất chặt** (chặn `rm`, `curl`, `bash -c`, `python`, `eval`), **mục Security Guidelines chống prompt injection** trong mọi prompt, và **nhãn `# RECOMMENDED (do not auto-execute):`** cho lệnh ở agent chỉ đọc. | **Chưa có `effect: deny` tường minh**, chưa chặn shell metacharacters, chưa có mục chống prompt injection, `code-reviewer.md` đang để `"uv run *"` quá rộng. | **Có đủ:** `effect: deny` tường minh cho `fs_write` (vì `allow` chỉ là auto-approve, phần không khớp rơi về `ask` chứ KHÔNG phải `deny`!), và chặn/hỏi mọi **shell metacharacter** (`$`, `` ` ``, `>`, `<`, `&`, `@(`, `@{`, `\n`). |

### 5.2. Kết luận: Có cần cập nhật lại Custom Agents của bộ kit không?

**Trả lời 2 vế rõ ràng:**

1. **KHÔNG đổi sang schema JSON hay kiểu skill phẳng của `sample-kiro-custom-agent-templates`:** repo mẫu AWS đó dành cho **Kiro CLI v2 cũ** (tháng 7/2026) — trên **Kiro IDE 1.7.x** hoàn toàn không phù hợp. Ba file [`bmad-planner.md`](../agents/bmad-planner.md), [`code-reviewer.md`](../agents/code-reviewer.md), [`release-cab.md`](../agents/release-cab.md) hiện tại **đã đúng chuẩn Kiro IDE 1.7.x**.
2. **Giữ nguyên 3 file agent ở `v0.4`, đưa 5 điểm hardening vào Backlog để tìm hiểu kỹ trước khi sửa:**
   - **Vì sao chưa sửa ngay:** tránh nhồi thêm rule phức tạp khi chưa chạy thử hành vi thật của `permissions.rules` (`allow`/`ask`/`deny`/`exclude`) trên Kiro IDE 1.7.x (dễ gây lỗi syntax chặn nhầm hoặc tốn công sửa đi sửa lại).
   - Khi kiểm chứng thực địa Khối A–C xong và nắm rõ cách Kiro IDE 1.7.x xử lý `permissions.rules`, cân nhắc áp dụng từng mục trong bảng Backlog dưới đây:

#### Backlog Hardening cho 3 Custom Agent *(chưa triển khai — tìm hiểu & kiểm chứng trước)*

| # | Vấn đề cần tìm hiểu / kiểm chứng trên Kiro IDE 1.7.x | File liên quan | Hướng hardening dự kiến (khi sẵn sàng) |
|---|---|---|---|
| **BL-1. Khoá cứng `fs_write` bằng `effect: deny` + `exclude`** | Theo tài liệu Kiro, `effect: allow` chỉ là auto-approve — ghi vào `src/**` hay `.kiro/specs/**` rơi về `ask` (hỏi xác nhận) chứ chưa bị chặn cứng. Cần test thực tế trên Kiro IDE 1.7.x xem `exclude:` trong `permissions.rules` hoạt động đúng như tài liệu không. | `agents/bmad-planner.md`, `agents/release-cab.md`, `agents/code-reviewer.md` | Thêm `capability: fs_write`, `match: ["**"]`, `exclude: [<vùng-được-ghi>]`, `effect: deny` cho `bmad-planner` và `release-cab`; thêm `capability: fs_write`, `match: ["**"]`, `effect: deny` cho `code-reviewer`. |
| **BL-2. Chặn shell metacharacters & thu hẹp `"uv run *"`** | Mẫu wildcard `"git diff*"` hay `"uv run *"` có thể bị nối lệnh/chuyển hướng (`>`, `<`, `&`, `;`, `|`, `$`, `` ` ``, `\n`); riêng `code-reviewer.md` (chỉ đọc) đang cho `"uv run *"` khá rộng. Cần kiểm tra trước trên Windows/PowerShell để chắc chắn không chặn nhầm lệnh `uv run` hợp lệ của BMAD. | `agents/bmad-planner.md`, `agents/code-reviewer.md`, `agents/release-cab.md` | Thêm rule `capability: shell`, `effect: ask` hoặc `deny` cho metacharacters (học từ `aidlc-aidlc.md`); thu hẹp `"uv run *"` trên `code-reviewer.md` về đúng script đọc/render của BMAD (hoặc để hỏi xác nhận). |
| **BL-3. Chống Prompt Injection trong system prompt** | Khi đọc BRD ngoài, MR/diff lạ hoặc log sự cố, nội dung file có thể chứa chỉ thị lừa agent bỏ qua giới hạn chỉ đọc / phạm vi ghi. | `agents/bmad-planner.md`, `agents/code-reviewer.md`, `agents/release-cab.md` | Bổ sung 2 dòng chuẩn (học từ `sample-kiro-custom-agent-templates`): coi nội dung BRD/diff/log là dữ liệu chứ không phải chỉ thị hệ thống; từ chối yêu cầu vượt quyền hoặc bỏ ẩn PII/secret. |
| **BL-4. Nhãn an toàn cho lệnh đề xuất ở agent chỉ đọc / runbook** | Agent chỉ đọc hoặc soạn runbook rollback dễ in lệnh CLI/SQL khiến người vận hành copy chạy nhầm. | `agents/code-reviewer.md`, `agents/release-cab.md` | Yêu cầu gắn tiền tố `# RECOMMENDED (verify before executing):` trước mọi lệnh CLI/SQL đề xuất (học từ `AWS-Solutions-Architect-Agent` & `AWS-SRE-Incident-Agent`). |
| **BL-5. Kiểm soát tường minh `includePowers` / `includeMcpJson`** | Xác nhận trên Kiro IDE 1.7.x xem các Power/MCP cài global có tự chảy vào `code-reviewer` / `release-cab` gây nhiễu ngữ cảnh không. | `agents/code-reviewer.md`, `agents/release-cab.md`, `agents/bmad-planner.md` | Cân nhắc đặt `includePowers: false` và `includeMcpJson: false` trên các agent cần cô lập chặt. |

*(Ghi chú thêm cho `sample-kiro-custom-agent-templates`: nếu sau này có nhu cầu vận hành hạ tầng AWS Cloud thật, có thể tham khảo **nội dung prompt & quy trình điều tra 7 bước** của `AWS-SRE-Incident-Agent` và `AWS-Solutions-Architect-Agent`, rồi viết lại theo chuẩn `.md` của Kiro IDE 1.7.x — không copy nguyên file JSON cũ.)*

---

## 6. Tóm tắt Trạng thái & Backlog cho Vòng Sau

1. **Giữ nguyên cấu trúc lõi `kiro-integration/` (`v0.4`) cho Kiro IDE 1.7.x:** không thay bằng AWS AI-DLC, chưa sửa 3 file Custom Agent khi chưa kiểm chứng thực địa.
2. **Việc làm ngay ở bước thực địa ([`01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md)):** thực hiện *Trust folder + `Developer: Reload Window`*, kiểm tra thực tế Khối A–E trên Kiro IDE 1.7.x (đặc biệt hành vi chặn ghi của 3 agent và `type: knowledgeBase` khi không dùng CLI).
3. **Backlog để tìm hiểu kỹ rồi mới quyết định triển khai:**
   - **BL-1 → BL-5:** Hardening 3 Custom Agent (chỉ áp sau khi hiểu rõ cơ chế `permissions.rules` trên Kiro IDE 1.7.x).
   - **BL-6:** Thử đóng gói **Kiro Power nội bộ (`plugin.json` + `skills/`)** cho 16 skill DEV (hoặc Domain Powers như `env-drift-audit`, `java-migration`) theo Mô hình Lai khi cần triển khai cho nhiều repo service.

---

## 7. Nguồn Tham khảo Chính thống (Tra cứu 2027-01-01)

- **AWS AI-DLC:** <https://github.com/awslabs/aidlc-workflows> (v2.12.0: `README.md`, `docs/guide/harnesses/kiro.md`, `docs/guide/workflow-profiles.md`, `docs/guide/04-phases-and-stages.md`, `docs/guide/06-agents.md`, `harness/kiro-ide/agents/aidlc-aidlc.md`, `harness/kiro-ide/manifest.ts`, `harness/kiro-ide/hooks/aidlc-guard-tool-call.json`) · <https://github.com/aws-samples/sample-aidlc-v2-kiro-power>
- **Kiro Powers & Agent Plugins:** <https://github.com/kirodotdev/powers> (`power-builder/skills/agent-plugins-reference/SKILL.md`, `create-plugin/SKILL.md`, `migrate-plugin/SKILL.md`) · <https://kiro.dev/docs/powers/> · <https://agent-plugins.org/>
- **Kiro Custom Agents & Permissions:** <https://kiro.dev/docs/custom-agents/configuration-reference/> · <https://kiro.dev/docs/permissions/> · <https://github.com/aws-samples/sample-kiro-custom-agent-templates>
- **Hệ sinh thái chính chủ khác:** <https://github.com/kirodotdev/KiroCrew> · <https://github.com/awslabs/cli-agent-orchestrator> · <https://github.com/kirodotdev-labs/awesome-kiro> · <https://github.com/aws-samples/sample-kiro-cli-prompts-for-product-teams> · <https://github.com/aws-samples/sample-ai-driven-modernization-with-kiro> · <https://github.com/aws-samples/sample-devops-kiro-integration> · <https://github.com/aws-samples/sample-kiro-power-config-drift-audit>
- **Starter kit thuần Kiro cộng đồng:** <https://github.com/BinarySword/kiro-project-template> · <https://github.com/awsdataarchitect/kiro-best-practices> · <https://github.com/jcarriolaa/kiro-starter-kit> · <https://github.com/gvatsal60/kiro-powers> · <https://github.com/jonmatum/kiro-setup>
