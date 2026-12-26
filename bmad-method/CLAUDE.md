# Tra cứu BMAD Method

Thư mục `bmad-method/` chứa tài liệu và case study để tra cứu, hỏi đáp về [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD), bản **7.3.0** (`core-tools` + `method`). Không có code ứng dụng. Người đọc chính là PM (Product Manager) và Techlead. Mã nguồn skill nằm chung ở gốc repo (`../.agents/skills/`), không nằm trong thư mục này. Đường dẫn `docs/`, `case-studies/` tính từ thư mục này; đường dẫn `.agents/skills/` và `skills-lock.json` tính từ gốc repo.

## Nguồn sự thật

- **Mã nguồn skill** (ở gốc repo): `../.agents/skills/bmad/SKILL.md`, `../.agents/skills/bmad-<tên>/SKILL.md`, `customize.toml`, `bmod.toml` và các file nó liên kết (`references/`, `help/`, `scripts/`, `assets/`). Trước khi khẳng định một skill làm gì, đọc `SKILL.md` của nó; tài liệu trong `docs/` có thể chậm hơn mã nguồn.
- **Bản đồ flow, routing và template**: `../.agents/skills/bmod-core-tools/help/routing.toml`, `../.agents/skills/bmod-method/help/routing.toml`, các hướng dẫn chủ đề trong `../.agents/skills/bmod-method/help/*.md` (gồm cả `v6-to-v7.md`), và 35 template tài liệu trong `../.agents/skills/bmod-method/doc-templates/`.
- **Danh sách agent & persona**: `../.agents/skills/bmod-method/roster.toml`. Danh sách skill đã nghỉ hưu/đổi tên: `../.agents/skills/bmod-*/retired.toml`.
- **Phiên bản và hash**: `../skills-lock.json` và `../.agents/skills/bmod-*/bmod.toml`. (Thư mục `_bmad/` chỉ sinh ra khi chạy `/bmad setup` trong một dự án thật nên không tồn tại trong repo tra cứu này.)
- Các skill ở đây chỉ để đọc. Không chạy chúng trong repo này, trừ khi người dùng yêu cầu.

## Tài liệu

- `docs/bmad-method.md`: tài liệu tham chiếu, gồm **những thay đổi lớn ở v7**, kiến trúc, 25 skill, flow, và nhật ký cập nhật.
- `docs/bmad-method-onboarding.md`: hướng dẫn nhập môn v7 cho PM và Techlead.
- `../docs/so-sanh-voi-matt-pocock.md`: chọn giữa BMAD và bộ Matt Pocock. Tài liệu bộ Matt Pocock nằm ở `../matt-pocock/`, mã nguồn của nó chung ở `../.agents/skills/` (skill không phải `bmad` và không có tiền tố `bmad-` / `bmod-`).
- `../docs/case-study-matt-pocock-voi-bmad.md`: 14 case study của bộ Matt Pocock, mỗi cái làm bằng BMAD v7 thế nào và chỗ nào vẫn giữ skill Matt. Người dùng kể một tình huống đã có trong bộ Matt thì đọc file này trước.
- `case-studies/NN-*.md`: mỗi file một tình huống, cuối file là mục "Thực tế đã gặp". Danh sách trong `case-studies/README.md`.

## Cách trả lời

- Trả lời bằng tiếng Việt. Giữ nguyên thuật ngữ gốc tiếng Anh (party mode, Intent-Spec Tree, altitude, EARS, bmod, headless, orchestrate…).
- Khi người dùng kể một tình huống thực tế, tìm case study khớp nhất và trả lời dựa trên nó cùng `SKILL.md` liên quan. Không có file khớp thì ghép skill theo `bmod-method/help/routing.toml`, và nói rõ khi không có skill nào phủ tình huống đó. Nếu bộ Matt Pocock hợp hơn, nói thẳng và dẫn sang tài liệu so sánh.
- Sau khi trả lời, đề nghị ghi kết quả vào mục "Thực tế đã gặp" của file khớp, hoặc tạo file tình huống mới, theo hướng dẫn trong `case-studies/README.md`.
- Không ghi tên khách hàng, tên công ty, mã nguồn nội bộ hay thông tin bí mật vào repo. Viết case study ở dạng tổng quát.
