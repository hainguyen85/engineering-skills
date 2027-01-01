---
inclusion: fileMatch
fileMatchPattern: ["**/*Test*.java", "**/*Spec*.java", "**/*.test.ts", "**/*.spec.ts", "**/test_*.py", "**/*_test.go"]
---

# Quy ước Kiểm thử, Seam & Chống Mock Drift

- **Ưu tiên seam công khai cao nhất** còn nhanh và tất định; không test chi tiết hàm private hay mock collaborator nội bộ.
- **Chống `mock drift`:** dữ liệu mock cho hệ thống lõi / cổng thanh toán / API đối tác phải lấy từ contract hoặc response mẫu đã ẩn PII, không tự bịa payload.
- **Tránh tautological test:** giá trị kỳ vọng phải lấy từ nguồn độc lập (spec, ví dụ tính tay, literal cố định), không tính lại bằng cùng logic của code sản phẩm.
- **Làm theo vertical slice:** một seam → một test đỏ → code tối thiểu cho xanh → lặp lại; không viết hàng loạt test hình thức trước.
- **Luồng tiền tệ / hạch toán / idempotency:** bổ sung Property-Based Test (PBT) cho bất biến số dư, làm tròn và xử lý trùng khoá giao dịch.
