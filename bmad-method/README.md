# BMAD Method: tra cứu và hỏi đáp

Thư mục này (trong repo [`engineering-skills`](../README.md)) gom các tài liệu tiếng Việt viết về bộ skill [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD). Mã nguồn skill và bản ghi module (`bmod-*`) nằm chung ở gốc repo, trong `../.agents/skills/` và được quản lý qua `../skills-lock.json`. Người đọc chính là **PM (Product Manager) và Techlead**. Dùng để:

- **tra cứu** một skill hoặc agent làm gì, gọi thế nào, nằm ở đâu trong flow;
- **nắm các thay đổi lớn của BMAD v7** so với v6 (kiến trúc module `bmod`, Intent-Spec Tree, Sofia PO, `bmad-facilitate`, Amelia hợp nhất build/test/orchestrate, viết lại `bmad-code-review`…);
- **hỏi về tình huống thực tế**: kể bối cảnh, agent đề xuất cách ghép skill và đọc mã nguồn để trả lời;
- **chọn giữa BMAD và bộ Matt Pocock** cho từng vai và từng loại việc;
- **gửi tài liệu nhập môn** cho người mới.

Phiên bản: BMAD **7.3.0** (module `core-tools` và `method`), **25 skill** (gồm 12 skill của `core-tools`, 13 skill của `method`, trong đó có 2 bản ghi module `bmod-core-tools` và `bmod-method`). Chi tiết trong `../skills-lock.json`, `../.agents/skills/bmod-*/bmod.toml` và tài liệu tham chiếu.

## Cấu trúc

```text
bmad-method/
├── CLAUDE.md                       ← chỉ đường cho agent khi hỏi về BMAD
├── docs/
│   ├── bmad-method.md              ← tài liệu tham chiếu: những thay đổi lớn ở v7, kiến trúc, 25 skill, flow, nhật ký cập nhật
│   └── bmad-method-onboarding.md   ← hướng dẫn nhập môn v7 cho PM và Techlead
└── case-studies/                   ← tình huống thực tế (mẫu trong README của thư mục)
```

Mã nguồn 25 skill (chỉ để đọc) nằm ở gốc repo: `../.agents/skills/bmad/`, `../.agents/skills/bmad-*/` và `../.agents/skills/bmod-*/`. Từ v7, bộ cài `npx bmad-method` cài thẳng qua chuẩn mở Agent Skills (`skills-lock.json`) và **không** tạo sẵn thư mục `_bmad/` cho đến khi chạy `/bmad setup` trong một dự án thật.

Tài liệu so sánh với bộ Matt Pocock nằm ở `docs/` của gốc repo: [`so-sanh-voi-matt-pocock.md`](../docs/so-sanh-voi-matt-pocock.md) và [`case-study-matt-pocock-voi-bmad.md`](../docs/case-study-matt-pocock-voi-bmad.md).

## Gửi tài liệu nhập môn

Gửi link tới [`docs/bmad-method-onboarding.md`](docs/bmad-method-onboarding.md). Người đang dùng bộ Matt Pocock thì gửi thêm [tài liệu so sánh](../docs/so-sanh-voi-matt-pocock.md).

## Cập nhật bản BMAD

Từ v7, BMAD cài và cập nhật trực tiếp qua CLI `bmad-method` (dùng chung `.agents/skills/` và `skills-lock.json` với bộ Matt Pocock):

```bash
# chạy ở gốc repo, nơi có .agents/skills và skills-lock.json
npx bmad-method@latest update                                # cập nhật skill BMAD đã cài
# hoặc cài mới / đổi module (mặc định chọn universal → .agents/skills):
npx bmad-method@latest install -m method -t universal -y
git diff --stat .agents/skills skills-lock.json              # xem skill nào đổi
```

Sau đó đọc `git diff` của từng skill BMAD (`bmad`, `bmad-*`, `bmod-*`), đối chiếu `bmod-*/retired.toml` xem có skill nào bị gỡ hay đổi tên, cập nhật `docs/` ở thư mục này và thêm một mục vào nhật ký trong [tài liệu tham chiếu](docs/bmad-method.md). Nếu cài kèm cho `claude-code` hoặc `kiro-cli`, các thư mục `.claude/skills/` và `.kiro/` đã được bỏ qua trong `.gitignore` ở gốc.
