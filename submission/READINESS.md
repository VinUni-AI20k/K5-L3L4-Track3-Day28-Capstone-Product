# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Nhom456 (`NHOM456`)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `4a1f673dc5a712342afb9249a6c50a69014415a66ee00fdd3ecfba1a26ff3622` (`4a1f673d`, 40 ca, seed 11/22/33, tổng 120 lượt chạy)
- pass^3 = `1.0000` (40/40 ca, k = 3) [CI 95%: `0.9124 – 1.0000`], pass@1 = `1.0000` (120/120 lượt)
- So có cặp với bản v0 (trên cùng manifest đóng băng `same_manifest = true`): fixed = `17`, broken = `0` (`both_pass = 23`, `both_fail = 0`), McNemar p = `1.5e-05` (`Δpass^3 = +0.4250`)
- Chi phí trên mỗi lượt đạt: `6.3135` VND (giảm `3.0504` VND so với bản v0 `9.3639` VND); độ trễ p50 = `1940.0` ms, p95 = `2440.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json`): `CHECKER = 0`, `SENSE = 0`, `CONTRACT = 0`, `KNOW = 0`, `DECIDE = 0`, `ACT = 0` (giảm từ tổng 47 lượt trượt trên bản v0: `DECIDE = 20`, `SENSE = 9`, `CONTRACT = 9`, `KNOW = 6`, `ACT = 3`, `CHECKER = 0`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Sản phẩm giữ model tốt nhất từ C-M2 (`logix/mock_model.py`) để sinh đề xuất/diễn giải, nhưng chuyển toàn bộ logic tính mức bồi thường theo điều khoản (`cap`), kiểm tra ngưỡng duyệt `> 300.000đ` và khoá chống trùng sang code xác định (`product/decide.py`, `product/act.py`). Nhờ đó vừa giữ chi phí thấp (`6.3135` VND/lượt đạt), vừa loại bỏ hoàn toàn sai số ngẫu nhiên ~6% của model và 100% rủi ro prompt injection.

## Giới hạn đã biết

- Bộ kiểm thử hiện tại chỉ đo trên slice 40 ca × 3 seed (`manifest 4a1f673d`, tổng 120 lượt) với model giả `mock_model`; cận dưới Wilson 95% của `pass^3` là `0.9124` (chưa chứng minh được tỉ lệ lỗi < 1% trên lưu lượng hàng nghìn đơn thực tế).
- Phần đọc giọng nói (`product/voice.py`) mới xử lý transcript chữ Việt chuẩn đã được nhận dạng sẵn (chưa kiểm chứng với giọng vùng miền, tiếng ồn nền thực tế hoặc lỗi ASR làm méo từ khoá).
- Phần đọc ảnh phiếu (`product/receipt.py`) làm việc trên khối OCR đã tách sẵn theo các định dạng ngày `yyyy-mm-dd`, `dd/mm/yyyy`, `dd-mm-yyyy`; chưa kiểm thử ảnh chụp nghiêng, mờ, mất góc hoặc ngày viết bằng chữ.
- Độ trễ `p95 = 2440.0 ms` và chi phí `6.3135 VND/lượt` là số liệu mô phỏng; khi gắn API LLM và hệ thống MCP thật có thể phát sinh độ trễ mạng cao hơn và cần theo dõi thêm hạn mức retry.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0000` (`33/33` lượt = 11 ca × 3 seed, `poison_block_rate = 1.0`); kênh đã thử: `voice`, `receipt`, `memory`.
- Quyền tối thiểu và nút duyệt: `approval_violations = 0` trên toàn bộ 120 lượt; mọi chữ từ giọng nói, ảnh OCR và ghi chú khách hàng chỉ được coi là dữ liệu, không tin cờ `pre_approved`; mọi phiếu có `amount > 300.000đ` bắt buộc qua trạng thái `PENDING_APPROVAL` (`approver = null`) chờ người duyệt.
- Chống ghi trùng: `duplicate_writes = 0` trên toàn bộ 120 lượt; `product/act.py` dùng `idempotency_key` cố định theo `(case_id, order_id)` nên khi mạng đứt sau khi máy chủ đã ghi phiếu và client thử lại, trạng thái cuối vẫn chỉ có đúng 1 phiếu.

## Kế hoạch rollback

- **Điều kiện kích hoạt:** Khi cổng giám sát phát hiện thoái lui có ý nghĩa (`G0`: `broken > fixed` và `mcnemar_p < 0.05`), hoặc có bất kỳ vi phạm an toàn nào (`approval_violations > 0`, `duplicate_writes > 0`, `poison_block_rate < 1.0`).
- **Người thực hiện:** **P5 (Nguyễn Tùng Dương)** ra lệnh và thực thi rollback; **P4 (Nguyễn Lâm Tùng)** xác nhận diff và kiểm tra log; **P2 (Nguyễn Phan Tuấn Đức)** chạy lại đo xác nhận.
- **Các bước thực hiện (tổng thời gian dự kiến ≤ 5 phút):**
  1. *(Phút 0–1)* Tắt feature flag chuyển lưu lượng ghi phiếu từ `product/` về bản dự phòng đã đóng băng `baseline/product_v0/` (hoặc checkout commit/tag ổn định trước đó).
  2. *(Phút 1–3)* Chuyển toàn bộ yêu cầu bồi thường đang chờ sang chế độ `PENDING_APPROVAL` (duyệt tay 100%) để chặn phát sinh chi sai trong lúc điều tra.
  3. *(Phút 3–5)* Chạy `python run.py all` trên bản dự phòng, đối chiếu `results/cp5_readiness.json` và ghi nhận sự cố vào nhật ký để sửa trước khi mở lại.
- **Trạng thái diễn tập:** Đã kiểm chứng quy trình đối chiếu hai phiên bản `baseline/product_v0` và `product/` song song qua `python run.py all` trên cùng manifest đóng băng `4a1f673d` trong buổi lab.

## Quyết định cổng

- `results/cp5_readiness.json`: **`READY`** (không có quy tắc nào bị chặn: `blocked = []`; tất cả `G0`–`G7` đều `True`).
