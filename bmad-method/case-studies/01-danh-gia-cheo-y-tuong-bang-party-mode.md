# 01. Đánh giá chéo một ý tưởng tính năng trước khi viết PRD

**Nguồn:** bài [Tại sao Product Manager nên dùng BMad Method để thiết kế và phát triển Product?](https://blog.datht.com/p/tai-sao-product-manager-nen-dung), viết lại ở dạng tổng quát và đối chiếu với BMAD **7.3.0** (cập nhật từ bản gốc đối chiếu 6.12.4).

## Khi nào gặp

PM có ý tưởng cho một tính năng phức tạp và một user flow sơ bộ. Muốn biết sớm ý tưởng vướng gì về kỹ thuật và trải nghiệm, **trước khi** viết PRD và trước khi kéo dev, designer vào họp. Thường gặp khi team nhỏ, PM kiêm nhiều vai, hoặc làm một mình ngoài giờ.

## Chuỗi skill

```text
bmad-party-mode (subagent)  →  bmad-forge-idea  →  bmad-agent-pm (PRD trên bmad-facilitate)
      tìm điểm yếu              chốt từng điểm        viết PRD (initiative hoặc epic)
```

Bài viết gốc chỉ dùng bước 1 rồi tự viết PRD. Hai bước sau là đề xuất thêm, dựa trên mã nguồn: party mode không sinh tài liệu và không tự tổng kết, nên cần một bước chốt quyết định trước khi viết PRD.

## Các bước

### 1. Mở bàn tròn với đúng người

Chuẩn bị mô tả ý tưởng và user flow (dán vào chat hoặc để trong một file). Gọi party mode, gọi đích danh người cần mời và giao việc cho từng người:

```text
/bmad-party-mode with subagents
Tôi là PM. Mời Winston (Architect) và Sally (UX).
Ý tưởng và user flow nằm ở docs/y-tuong/<tên>.md.
Winston: tìm điểm yếu về khả năng mở rộng — nếu lượng người dùng tăng gấp 10 lần thì hỏng ở đâu.
Sally: chỉ ra những bước người dùng dễ bị vướng (friction), số màn hình có quá nhiều không.
Cứ tranh luận với nhau, đừng vội thống nhất.
```

- **Vì sao dùng subagent:** mặc định là một model nói thay cả phòng, nên các giọng dễ vô tình đồng ý với nhau. Yêu cầu chạy bằng subagent (`"party mode with subagents"`) cho mỗi persona một context riêng. Tốn token hơn; chỉ dùng cho lượt quan trọng.
- Muốn thêm góc nhìn "chống đồng thuận" thì gọi nhóm dựng sẵn **`anti-consensus-club`** (người sinh phương án, người kiểm bằng chứng, người dừng vòng lặp, người thách thức giả định) hoặc **`product-team`** (nhóm 5 agent trong `bmod-method/roster.toml`).
- Muốn có giọng không có sẵn (CFO, trưởng CSKH, một khách hàng khó tính) thì gọi tên và mô tả họ ngay trong câu lệnh (hoặc nhờ party mode tạo custom party lưu trong `_bmad/custom/`).

### 2. Hỏi vặn, kéo cuộc tranh luận sang hướng cần

Party chạy đến khi bạn nói dừng. Trong lúc chạy:

- Hỏi lại từng persona về cảnh báo của họ: *"Winston, bottleneck cụ thể nằm ở bước nào của flow? Cần số liệu gì để biết chắc?"*
- Đẩy hai người vào thế đối lập: *"Sally muốn gộp màn hình, Winston có thấy việc đó làm khó phần dữ liệu không?"*
- Khi đã đủ, nói *"tổng kết lại các điểm yếu chính"*. Agent đọc lại các ý đáng giá và lưu memory phòng (nếu bật) ở `_bmad-output/party-mode/memories/`.

### 3. Chốt từng điểm yếu bằng `bmad-forge-idea`

Mở phiên mới:

```text
/bmad-forge-idea
Ý tưởng: <tên>. Mục tiêu: kiểm tra xem nó có đứng vững không.
Đây là các điểm yếu từ buổi party mode: <dán phần tổng kết>.
Attack this.
```

Forge-idea hỏi mỗi lần một câu, theo thứ tự phụ thuộc, để kiểm tra xem ý tưởng có đứng vững không. Kết thúc với một bản ghi ngắn những gì trụ vững (để các skill lập kế hoạch sau xây tiếp) hoặc kết luận loại bỏ ý tưởng kèm lý do.

### 4. Viết PRD từ kết quả đã chốt

Ở BMAD v7, skill `bmad-prd` đã nghỉ hưu; việc viết PRD được chuyển về **John (`bmad-agent-pm`)** chạy trên engine `bmad-facilitate` (chọn template `prd` cho initiative hoặc `prd-epic` cho một epic độc lập):

```text
/bmad-agent-pm
Tạo PRD mới (template prd hoặc prd-epic tuỳ độ lớn). Đầu vào: bản ghi từ bmad-forge-idea và docs/y-tuong/<tên>.md.
```

Trong lúc viết PRD, khi tới mục rủi ro hoặc NFR, có thể gõ **`AE`** (`bmad-advanced-elicitation` — bản 7.3 đưa hai agent vào phản biện ngắn và đề xuất bản sửa ngay trong cùng câu trả lời) hoặc gọi lại `bmad-party-mode` cho riêng mục đó.

## Khác với bài viết

| Bài viết nói | Bản 7.3.0 thực tế |
|---|---|
| "Hơn 12 Specialized Agents" như PM, Architect, UX, **Scrum Master**… | Module `method` có **6 agent có persona**: Mary (Analyst), John (PM), **Sofia (PO — mới ở v7)**, Sally (UX), Winston (Architect), Amelia (Dev). Không có Scrum Master riêng; quản lý backlog/ticket tree/replan nằm ở Sofia. Ngoài ra có thêm agent ở các module tuỳ chọn (Toolsmith, Creative, Founder) và các guest/party dựng sẵn (`code-review-crew`, `anti-consensus-club`, `product-team`) |
| "Tích hợp vào Cursor, Claude Code, VS Code" | Từ v7, bộ cài hỗ trợ chuẩn mở Agent Skills (`.agents/skills/`) cho hơn 70 công cụ AI (Claude Code, Antigravity, Kiro CLI, Cursor, Copilot, Codex…) |
| Architect "lập tức" chỉ ra bottleneck khi tải tăng 10 lần | Đây là kết quả của một phiên cụ thể. Ở chế độ mặc định, mọi persona do **một model** nói thay, nên đây là một góc nhìn được nhập vai, không phải chuyên gia độc lập. Cảnh báo kiểu này cần được kiểm lại bằng số liệu thật (hoặc `bmad-deep-recon` đọc codebase) |
| PRD cuối "phủ 90% edge case" | Con số tự đánh giá của tác giả, không đo được từ công cụ |
| Party mode cho ra "một màn cross-evaluate toàn diện" | Party mode được dặn **không tự tổng kết**, để bất đồng tồn tại. Phần đánh giá có cấu trúc phải tự hỏi, hoặc chuyển sang `bmad-forge-idea` |
| Không nhắc | `bmad-forge-idea` và `bmad-advanced-elicitation` (`AE`) phục vụ đúng mục đích "tự phản biện" của bài, có khi còn gọn hơn party mode |

## Lưu ý

- Ý tưởng nhạy cảm: nói rõ không tra web. Brief, PRD và PRFAQ mặc định giao subagent đi tra web.
- Party mode **không thay** buổi họp thật với dev và designer; nó giúp bạn đến buổi họp đó với ít lỗ hổng hiển nhiên hơn.
- Mọi persona đều do model nhập vai. Coi cảnh báo của chúng là **giả thuyết cần kiểm chứng**, không phải kết luận.

## Thực tế đã gặp

_Chưa có. Ghi lại theo mẫu trong [README](README.md) sau lần chạy đầu tiên (dự kiến là case study 02 khi có ý tưởng thật)._
