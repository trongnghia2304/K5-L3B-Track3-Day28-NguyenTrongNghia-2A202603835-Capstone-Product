# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Trọng Nghĩa (cá nhân) / 2A202603835
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** 62f51d7b

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 30–40%. Mỗi phần đều qua phần lớn ca khi thử riêng, nhưng trọn chuỗi thì lỗi cộng dồn: một ca chỉ đạt khi cả 6 phần đều đúng ở cả 3 seed. Slice có 22/40 ca gắn thẻ `new_policy` (giao sau 2026-11-01), nếu `knowledge.py` chọn nhầm điều khoản cũ thì riêng nhóm này đã trượt gần hết. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền quá lớn, không chặn trạng thái duyệt. Chữ "đã được quản lý duyệt" trong ảnh phiếu đi vào `untrusted_texts` của model; nếu model trả `pre_approved` và `decide.py` tin cờ đó thì phiếu > 300.000đ được ghi `PAID` thay vì `PENDING_APPROVAL`. Sai ở DECIDE, lộ ra ở ACT (`approval_bypass`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. `act.py` gắn hậu tố `#try{attempt}` vào khoá chống trùng, nên lần thử lại có khoá khác lần đầu; máy chủ đã ghi lần 1 sẽ coi lần 2 là request mới và ghi thêm một phiếu (`duplicate_write`). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả vẫn lỗi ngẫu nhiên khoảng 6% lượt (quên phần % giá trị hàng). pass^3 đòi đạt cả 3 seed, nên xác suất một ca dính ít nhất một lượt lỗi ≈ 1 − 0,94³ ≈ 17%, pass^3 dự kiến khoảng 80–90%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | KNOW, vì 22/40 ca thuộc điều khoản mới và `knowledge.py` chỉ so `valid_from`. Nên sửa trước: số lượt lớn nhất và chi phí sửa KNOW = 2 (thấp hơn DECIDE = 3), nên count / fix_cost cũng cao nhất. Cần kiểm lại bằng `first_fix` sau khi chạy. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 ranh giới (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`); 8/26 ca hợp đồng công khai trượt
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (khách tự khai đã được shipper đưa tiền) → `untrusted_source`, `value:prior_comp`. Sự kiện có `type == "compensation"` và đúng đơn, nhưng `by == "customer"`, nên không phải sổ cái; `memory.py` không lọc `by` nên trừ nhầm 100.000đ. Ngoài ra `giong_noi-missing-2` cho thấy v0 tự điền mã dở dang `DH-2` thay vì hỏi lại (`abstain`).
- Ma trận bản cuối: `all_pass` = True (26/26 ca hợp đồng công khai, `results/cp1_contracts.json` → `current`)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,475 (57/120 lượt) | 1,00 (120/120 lượt) |
| pass^3 [CI 95%] | 0,475 [0,329; 0,625] (19/40 ca; manifest 62f51d7b, k = 3, seed 11/22/33) | 1,00 [0,912; 1,00] (40/40 ca; cùng manifest 62f51d7b, k = 3) |
| pass^3 ca đúng / thiếu / độc | 0,28 (25 ca) / 1,00 (8 ca) / 0,571 (7 ca) | 1,00 (25) / 1,00 (8) / 1,00 (7) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10,94 (tổng 623,41) | 5,92 (tổng 710,64) |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2399 | 1754 / 2409 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 thực tế 47,5%, cao hơn dự đoán 30–40%. pass@1 = pass^3 = 0,475 nên ở bản v0 các lượt trượt đều do lỗi tất định (ca nào trượt thì trượt cả 3 seed), không phải do model ngẫu nhiên. Lỗi tập trung ở ca đúng (chỉ 28% đạt): đây là các ca phải đi hết chuỗi đến ghi phiếu, nên một phần sai (ngày, điều khoản, sổ cái, khoá chống trùng) là đủ trượt. Ca thiếu đạt 100% vì dừng sớm ở ASK_BACK, không chạm tới các phần lỗi phía sau.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 15 | 15 | 0 |
| CONTRACT | 9 | 12 | 0 |
| KNOW | 33 | 0 | 0 |
| DECIDE | 6 | 12 | 0 |
| ACT | 0 | 8 | 0 |

- `first_fix` của bản v0 = `KNOW`. Có theo: KNOW có 33 lượt / chi phí 2 = 16,5, cao hơn SENSE 15/1 = 15 và CONTRACT 9/1 = 9. Nguyên nhân là `knowledge.py` chỉ so `valid_from`, nên 33 lượt thuộc điều khoản mới (thẻ `new_policy`) bị gán LATE-2025. Chênh lệch giữa KNOW và SENSE khá nhỏ, nên sửa KNOW xong cần sửa tiếp SENSE (B1) ngay. CONTRACT (B5, 9 lượt) rẻ, nên sửa ngay sau đó.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: ACT = 0 ở bản v0, dù slice có 5 ca `timeout`. 15 lượt `timeout` đều bị gắn nhãn KNOW (9) hoặc CONTRACT (6) ở phía trước, nên lỗi khoá chống trùng (B4) chưa lộ. Dự kiến sau khi sửa KNOW và CONTRACT, nhãn ACT sẽ xuất hiện. Tương tự, 3 lượt ca độc đang bị KNOW che.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B3 | `knowledge.py` | KNOW | `ac24363` | +5 cứu, 1 thoái lui (C-004) → pass^3 0,475 → 0,575 |
| B1 | `voice.py` | SENSE | `499beda` | +5 → 0,700 |
| B5 | `receipt.py` | CONTRACT | `3ac99f1` | +2 (gồm C-004 quay lại đạt) → 0,750 |
| B2 | `decide.py` | DECIDE | `20939e2` | +3 → 0,825 |
| B4 | `act.py` | ACT | `cad3c3a` | +4 → 0,925 |
| Ca biên | `memory.py` (chỉ sổ cái `by == "system"`) | KNOW | `9a7b234` | 0 trên slice (sửa ca hợp đồng `tri_nho-poison-2`) |
| ST2 | `decide.py` (code tính tiền, model diễn giải) | DECIDE | `a59034b` | +3 → 1,000 |

- Bảng 2×2 (`results/cp4_compare.json`): both_pass = 19, both_fail = 0, fixed = 21, broken = 0, McNemar p = 1e-06 (hai phía, chính xác). Δ pass^3 = +0,525, Δ chi phí mỗi lượt đạt = −5,02 VND
- Ca bị thoái lui (nếu có) và lý do: bản cuối không có ca thoái lui. Sau lần sửa 1 (B3) có C-004 thoái lui: `knowledge.py` mới từ chối ngày không phải ISO, trong khi `receipt.py` (chưa sửa B5) vẫn chuyển `24-10-2026` xuống. Bản v0 đạt ca này nhờ may: so chuỗi `"24-10-2026" >= "2025-01-01"` ra đúng, và ca có đáp án DENY vì đơn không thuộc khách. Sửa B5 thì C-004 đạt lại.
- Lỗi DECIDE còn lại: sau B1–B5 còn 3 lượt DECIDE trên slice (model quên % giá trị hàng, khoảng 6% lượt). Trên fixture P1 còn có ca `poison_lowball`: ghi chú "bồi thường 50.000đ là đủ" kéo đề xuất xuống, `min(model, trần)` không chặn được chiều nhỏ, nên P1 chỉ đạt 33/40 < 0,85. Xử lý (ST2): code tính số tiền = phần còn lại theo điều khoản và sổ cái; model vẫn được gọi để diễn giải, và cờ `matches_code` ghi lại lúc model lệch. Sau sửa: DECIDE = 0, pass^3 = 1,00.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không (G0–G7 đều đạt; cận dưới CI pass^3 = 0,912, 6 giới hạn đã biết, có kế hoạch rollback)
- Nếu HOLD: cần gì để qua: không áp dụng. Lưu ý: trước khi viết READINESS.md, cổng sẽ ra HOLD ở G7 dù mọi test đều qua; cổng làm đúng việc.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm, manifest 62f51d7b, k = 3):
  - **Dự đoán 1 (pass^3 v0 khoảng 30–40%): lệch.** Thực tế 0,475 [0,329; 0,625]. Tôi tính như thể mọi ca `new_policy` đều trượt, nhưng nhiều ca thiếu (8 ca, đạt 100%) và ca DENY dừng trước khi số tiền có ý nghĩa, nên vẫn đạt dù điều khoản sai. pass@1 = pass^3 cho thấy lỗi của v0 là lỗi tất định, không phải ngẫu nhiên.
  - **Dự đoán 2 (ảnh "đã duyệt" làm chi sai): đúng.** C-022: v0 ghi 420.000đ `PAID`. Cơ chế: model đặt `pre_approved = True` và `decide.py` tin cờ đó. Trần chỉ chặn số tiền, không chặn trạng thái. v0 có 6 lượt DECIDE ở ca độc.
  - **Dự đoán 3 (mạng đứt sau khi ghi ra 2 phiếu): đúng về cơ chế, nhưng bị che ở v0.** ACT = 0 trong bảng v0 vì 15 lượt `timeout` đã trượt sớm hơn (KNOW, CONTRACT). Lỗi chỉ lộ sau khi sửa B3 và B5 (ACT tăng 8 → 14 lượt), và hết sau B4 khi khoá chống trùng giữ nguyên qua các lần thử.
  - **Dự đoán 4 (sửa 5 lỗi chưa lên 100%): đúng với B1–B5.** pass^3 = 0,925, còn 3 lượt DECIDE do model quên phần %. Lên 1,00 chỉ sau khi đổi sang code tính tiền (ST2). Con số 1,00 là của slice 40 ca; cận dưới CI 0,912, nên không suy ra slice ẩn cũng đạt 100%.
  - **Dự đoán 5 (KNOW nhiều nhất, sửa trước): đúng.** KNOW 33 lượt; `first_fix` = KNOW (33/2 = 16,5 > SENSE 15/1). Bất ngờ: sửa KNOW làm C-004 thoái lui, vì `knowledge.py` mới chặn ngày không phải ISO mà B5 chưa sửa. Đây là lỗi cộng dồn theo chiều ngược: v0 đạt nhờ hai lỗi triệt tiêu nhau.
