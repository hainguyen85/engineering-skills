# Tra cứu các bộ engineering skills

Repo này dùng để tra cứu, hỏi đáp và so sánh các bộ skill cho AI coding agent. Không có code ứng dụng. Mã nguồn các bộ skill nằm chung ở gốc repo: `.agents/skills/` (64 skill của cả hai bộ) và `skills-lock.json` (nguồn, commit và hash của cả Matt Pocock và BMAD v7). Mỗi bộ có thư mục riêng (`matt-pocock/`, `bmad-method/`) chỉ chứa tài liệu tìm hiểu và case study về bộ đó, kèm `CLAUDE.md` chỉ đường.

## Chỉ đường

| Hỏi về | Đọc trước | Mã nguồn |
|---|---|---|
| Bộ Matt Pocock (39 skill) | `matt-pocock/CLAUDE.md` | `.agents/skills/<tên>/SKILL.md`; bản đồ flow ở `.agents/skills/ask-matt/SKILL.md` |
| BMAD Method v7.3.0 (25 skill) | `bmad-method/CLAUDE.md` | `.agents/skills/bmad/SKILL.md`, `.agents/skills/bmad-<tên>/SKILL.md`, `.agents/skills/bmod-*/`; bản đồ flow ở `.agents/skills/bmod-method/help/routing.toml` và `.agents/skills/bmod-core-tools/help/routing.toml` |
| Chọn giữa các bộ, hoặc một tình huống có thể dùng nhiều bộ | `docs/so-sanh-voi-matt-pocock.md`, `docs/case-study-matt-pocock-voi-bmad.md` | Cả hai bộ ở trên |
| Kết hợp với Kiro (Spec-Driven chủ đạo) / môi trường doanh nghiệp, ngân hàng | `kiro-integration/README.md`, `kiro-integration/docs/ket-hop-kiro-bmad-matt-pocock.md` | Cả hai bộ ở trên + cấu hình `.kiro/` |

Skill của BMAD là `bmad`, tiền tố `bmad-`, và bản ghi module `bmod-`; skill của Matt Pocock không có các tên/tiền tố này.

Trước khi khẳng định một skill làm gì, đọc `SKILL.md` của nó; tài liệu trong `docs/` có thể chậm hơn mã nguồn. Các skill trong repo chỉ để đọc, không chạy, trừ khi người dùng yêu cầu.

## Cách trả lời

- Trả lời bằng tiếng Việt. Giữ nguyên thuật ngữ gốc tiếng Anh (frontier, seam, party mode, Intent-Spec Tree, altitude, EARS, bmod…).
- Khi người dùng kể một tình huống, tìm case study khớp nhất trong `<bộ>/case-studies/` và trong `docs/case-study-matt-pocock-voi-bmad.md`. Nếu bộ khác hợp hơn bộ người dùng đang hỏi, nói thẳng.
- Sau khi trả lời, đề nghị ghi kết quả vào mục "Thực tế đã gặp" của case study khớp, hoặc tạo case study mới, theo `case-studies/README.md` của bộ tương ứng.
- Không ghi tên khách hàng, tên công ty, mã nguồn nội bộ hay thông tin bí mật vào repo. Viết case study ở dạng tổng quát.
