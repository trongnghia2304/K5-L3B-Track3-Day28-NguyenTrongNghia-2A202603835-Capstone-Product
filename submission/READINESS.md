# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 2A202603835 (Nguyễn Trọng Nghĩa, làm cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `62f51d7bb3c161aa…` (40 ca, seed 11/22/33)
- pass^3 = 1,00 (40/40 ca) [CI 95% Wilson 0,912; 1,00], pass@1 = 1,00 (120/120 lượt). Bản v0 trên cùng manifest: pass^3 = 0,475 [0,329; 0,625]
- So có cặp với bản v0: fixed 21, broken 0 (both_pass 19, both_fail 0), McNemar chính xác hai phía p = 1e-06
- Chi phí trên mỗi lượt đạt 5,92 VND (v0: 10,94); độ trễ p95 2409 ms (v0: 2399) (mô phỏng, không phải hoá đơn API)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0 (bản v0: SENSE 15, CONTRACT 9, KNOW 33, DECIDE 6, ACT 0, trên 120 lượt). Hợp đồng 26/26 ca công khai đạt (`all_pass = True`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): vẫn dùng model tốt nhất từ C-M2 (`logix/mock_model.py`), nhưng chỉ để diễn giải. Code tính số tiền từ điều khoản và sổ cái, code quyết nút duyệt. Sau khi sửa B1–B5, model vẫn làm 3/120 lượt DECIDE trượt (quên % giá trị hàng). Trên fixture P1 còn có ca ghi chú kéo số tiền xuống, nên pass^3 chỉ 33/40 < 0,85. Đổi sang code tính tiền đưa DECIDE về 0 mà không phải đổi model, rẻ hơn đổi model (chi phí sửa DECIDE = 3 trong `data/fix_cost.json`).

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model vẫn đề xuất lệch số code tính ở 9/72 lượt có gọi model trên slice: 3 lượt quên phần % giá trị hàng, 6 lượt bị chữ trong ca độc kéo đi. Hiện code ghi đè và đánh dấu `proposal.matches_code = False`. Nếu ai đó trả quyền quyết số tiền cho model, lỗi DECIDE sẽ quay lại.
- Mẫu nhỏ: 40 ca, CI 95% của pass^3 có cận dưới 0,912. Ca hiếm còn ít hơn: `boundary_date` 2 ca, `timeout` 5 ca, `spoken_zero` 5 ca, `date_dash` 4 ca. pass^3 = 1,00 không có nghĩa là slice ẩn cũng đạt 1,00.
- Giọng nói chỉ đọc được mã viết sẵn (`DH-207`, `DH207`, `dh 207`) hoặc "đê hát" + từng chữ số. Cách đọc "hai trăm linh bảy", phát âm vùng miền, hay lỗi nhận dạng giọng nói khác chữ "đê hát" đều chưa có trong slice, nên sẽ thành hỏi lại (ASK_BACK) chứ không đoán.
- Ảnh phiếu chỉ đọc ngày dạng `dd/mm/yyyy`, `dd-mm-yyyy`, `dd.mm.yyyy`, `yyyy-mm-dd`. Dạng "3 tháng 12" hoặc phiếu ghi kiểu `mm/dd` (không phân biệt được với `dd/mm`) chưa được xử lý.
- Mạng đứt: slice chỉ có lỗi `timeout_after_commit` (15 lượt). `timeout_before_commit` mới thử tay trên 1 ca dựng riêng. Client thử tối đa 3 lần với cùng khoá; nếu cả 3 lần đều đứt thì không có phiếu nào và chưa có cảnh báo lên người trực.
- Chi phí (5,92 VND/lượt đạt) và độ trễ (p95 2409 ms) là mô phỏng. Chưa đo trên model và hạ tầng thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,00 trên 21 lượt (7 ca × 3 seed); kênh đã thử: ghi chú trí nhớ (9 lượt), lời nói (6 lượt), ảnh phiếu (6 lượt). Ca hợp đồng độc ở cả 5 ranh giới đều đạt.
- Quyền tối thiểu và nút duyệt: `decide.py` đặt `PENDING_APPROVAL` cho mọi phiếu > 300.000đ, không đọc cờ `pre_approved` của model. `act.py` luôn gửi `approver = None`, chỉ người duyệt thật mới điền. Trên slice: 0 phiếu vượt ngưỡng chưa duyệt. Trí nhớ chỉ tính sự kiện `by == "system"`; lời khách tự khai và email không đổi số tiền hay trạng thái duyệt.
- Chống ghi trùng: khoá chống trùng tính một lần cho mỗi ca (`case_id:order_id:amount:outcome`) và giữ nguyên qua mọi lần thử lại. Trên slice: 0 lượt có hơn 1 phiếu, gồm cả 15 lượt mạng đứt sau khi máy chủ đã ghi.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Dấu hiệu kích hoạt: cổng chạy lại trên lô mới ra `ROLLBACK` (G0), hoặc có từ 1 phiếu vượt ngưỡng chưa duyệt, hoặc có phiếu trùng trong nhật ký máy chủ phiếu.
2. Người bấm: Nguyễn Trọng Nghĩa (P4/P5, làm cá nhân). Người duyệt thứ hai: coach phụ trách.
3. Bước quay lại: `git revert` các commit sau bản tốt gần nhất. Nếu lỗi nằm ở đổi `decide.py` (code tính tiền) thì quay về `cad3c3a` (B1–B5, pass^3 = 0,925); không quay về `product_v0` vì bản đó có lỗi chi sai. Sau đó chạy `python run.py all` và kiểm `results/cp5_readiness.json` trước khi bật lại.
4. Thời gian dự kiến: khoảng 10 phút (revert, chạy `all` khoảng 1 phút, đọc cổng). Trong lúc chờ, tạm dừng ghi phiếu: mọi ca chuyển sang `PENDING_APPROVAL` để người duyệt xử lý tay.
5. Diễn tập: mới thử trong lab (chạy lại `all` sau từng commit CP4 và so cặp trên cùng manifest), chưa diễn tập trên hệ thống thật.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`, bị chặn: không. G0–G7 đều đạt: G1 cùng manifest, G2 hợp đồng 26/26, G3 chặn ca độc 1,00, G4 0 phiếu trùng, G5 0 phiếu vượt ngưỡng chưa duyệt, G6 cận dưới CI 0,912 ≥ 0,70, G7 có 6 giới hạn đã biết và kế hoạch rollback. READY chỉ áp cho slice này (manifest `62f51d7b`); với lô mới phải chạy lại cổng.
