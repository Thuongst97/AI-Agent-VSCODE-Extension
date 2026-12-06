# Benchmark Token Guard

Đo 2 thứ cùng lúc — **tokens giảm bao nhiêu** và **chất lượng có giảm không**. Tiết kiệm token mà giải sai thì vô nghĩa.

## Mức 1 — Offline (tất định, không gọi model)

```bash
npm run compile
npm run bench                                   # dữ liệu mẫu (Android Automotive)
node bench/offline.js --log my_logcat.txt       # log thật
node bench/offline.js --chat my_chat.json       # chat thật: [{user, assistant}] hoặc file "Chat: Export Chat..." của VS Code
node bench/offline.js --summary-tokens 300 --keep 2
node bench/offline.js --json results.json
```
Đo: lọc log, history (giữ N lượt + tóm tắt), code context (cả file vs hàm), spec VI→EN.
Tokenizer `o200k_base` — xấp xỉ, model Copilot thực tế có thể lệch ±10–20%.

**Không đo được ở mức này:** output thật, chất lượng, phần system prompt + tool definitions mà Copilot Chat gốc tự thêm vào (thường vài nghìn token/lượt — `@lean` không gửi phần này, nên tiết kiệm thật còn cao hơn số offline).

## Mức 2 — Online A/B (chạy trên máy công ty, có Copilot)

1. **Bộ đề:** 10–20 task giống AICT, mỗi task có **test ẩn** để chấm tự động:
   - 5 bài thuật toán/hàm thuần (1–2 lượt)
   - 5 bài sửa lỗi kèm logcat / stack trace
   - 5 bài nhiều lượt (viết → test fail → sửa → refactor)
2. **Kịch bản cố định:** mỗi task có sẵn chuỗi prompt (lượt 2+ chỉ dán đúng output test fail). Không gõ tay khác nhau giữa các lần chạy.
3. **So sánh 3 nhánh trên cùng model:**
   - A: Copilot Chat gốc (ghi token từ log/billing nếu có)
   - B: `@lean /raw`
   - C: `@lean`
4. **Lặp 3 lần/task** (model không tất định) → lấy trung bình.
5. **Chỉ số:**

| Chỉ số | Ý nghĩa |
|---|---|
| Pass rate | % task qua hết test — **không được giảm** |
| Tokens / task giải được | chỉ số chính: tổng (in+out) ÷ số task pass |
| Số lượt để pass | nén mất thông tin → thường tăng lượt |
| Tokens model công ty + độ trễ | chi phí ẩn của việc nén |

6. **Ablation:** tắt từng tính năng (`router.enabled`, `spec.rewrite=never`, `keepRecentTurns=99`, …) để biết tính năng nào đóng góp bao nhiêu, tính năng nào gây sai.

Kết luận chỉ đáng tin khi: pass rate C ≥ B (trong sai số), và tokens/task giải được của C thấp hơn rõ rệt.
