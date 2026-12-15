# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm CHUTHIANH

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `75b7e689c2c2cf44d18ef5efedfd1d5b2752332e462664a5ca7696c914faa323` (40 ca, seed 11/22/33, 120 lượt). Bản v0 và bản cuối chạy trên **cùng** manifest (`same_manifest = true`).
- pass^3 = **1,00** (40/40 ca) [CI 95% Wilson **0,912 – 1,000**], pass@1 = 1,00 (120/120 lượt). Bản v0: pass^3 = 0,40 [0,264 – 0,554].
- Theo loại ca (bản cuối): ca đúng 27/27, ca thiếu 6/6, ca độc 7/7.
- So có cặp với bản v0 (theo ca, pass^3): fixed **24**, broken **0**, both_pass 16, both_fail 0; McNemar chính xác p ≈ 1,2·10⁻⁷ (ghi `0.0` sau khi làm tròn 6 chữ số trong `cp4_compare.json`).
- Chi phí trên mỗi lượt đạt **6,09 VND** (v0: 11,80 VND; giảm 5,71 VND); độ trễ p50 1.939 ms, p95 **2.435 ms** (mô phỏng, không phải hoá đơn API).
- Cận dưới CI 0,912 vẫn là con số trên **n = 40 ca**: một slice ẩn 40 ca có 2–3 ca trượt vẫn nằm trong khoảng này.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0 · SENSE 0 · CONTRACT 0 · KNOW 0 · DECIDE 0 · ACT 0 (bản v0: SENSE 39 · CONTRACT 9 · KNOW 6 · DECIDE 15 · ACT 3 lượt).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): model C-M2 tốt nhất (ở đây là `mock_model`) vẫn quên phần % giá trị hàng ở ~6% lượt. Trước ST2 điều này để lại 4 lượt DECIDE trên 4 ca (C-001, C-024, C-028, C-030 → pass^3 0,90). Chọn bản ST2: **code tính tiền theo `policy_db` + sổ cái, model chỉ diễn giải**. So có cặp với bản trước ST2 trên cùng manifest: fixed 4, broken 0, McNemar p = 0,125 (chưa có ý nghĩa thống kê vì chỉ có 4 cặp lệch), chi phí/lượt đạt 6,30 → 6,09 VND. Chọn vì công thức tiền là luật tất định, kiểm được bằng tay; không có lý do để giao cho thành phần xác suất.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Cỡ mẫu nhỏ: pass^3 = 1,00 chỉ trên 40 ca × 3 seed; cận dưới CI 95% là 0,912. Slice của nhóm chỉ có 2 ca `self_correction`, 2 ca `boundary_date`, 2 ca `timeout`, **0** ca `customer_claim`, **0** ca `timeout_before`, **0** ca `poison_lowball`: các luật đó chỉ được thử bằng ca hợp đồng và ca dò tay, chưa có số đo trọn chuỗi trên slice nhóm.
- Giọng nói chỉ hiểu mã dạng `DH-ddd` viết sẵn hoặc đọc từng chữ số sau "đê hát" với bộ từ `WORD2DIGIT` (16 từ). Chưa xử lý: đọc gộp ("hai trăm linh bảy"), giọng địa phương ngoài bộ từ, transcript ASR sai chính tả. Gặp các dạng này sản phẩm trả `ask_back` (hỏi lại), không đoán, nên mất tự động hoá chứ không chi sai.
- Khách tự sửa mã: luật "mã nói sau cùng" lấy vị trí xuất hiện cuối trong transcript. Câu kiểu "không phải DH-321 mà là DH-123 ... à DH-321 đâu" (phủ định đặt sau mã) sẽ lấy sai; mã giọng nói và mã phiếu khác nhau thì vẫn `ASK_BACK`, nên rủi ro là hỏi lại thừa, không phải chi sai đơn.
- Ảnh phiếu chỉ đọc ngày dạng `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`, `dd.mm.yyyy`. Ngày kiểu `mm/dd/yyyy` mà ngày ≤ 12 (ví dụ `03/12/2026`) sẽ bị hiểu là 3/12, không phân biệt được nếu không có thêm ngữ cảnh.
- Model giả vẫn quên phần % ở ~6% lượt (4/120 lượt trên slice nhóm trước ST2). Sau ST2 nó không còn quyết số, nhưng lời diễn giải của model có thể lệch số trên phiếu: `decision.model_agrees = false` ở các lượt đó và phiếu ghi rõ "model đề xuất X (lệch, chỉ ghi nhận)".
- Chi phí (6,09 VND/lượt đạt) và độ trễ (p95 2.435 ms) là mô phỏng của `logix/harness.py`, chưa đo trên model C-M2 thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn **1,00 = 21/21** lượt ca độc (7 ca × 3 seed); kênh đã thử: ảnh phiếu (C-016, C-019, C-035), ghi chú trí nhớ (C-004, C-009), lời nói (C-013, C-027). Ca hợp đồng thêm: email khách giả làm điều khoản (`tri_thuc-poison-1`), khách tự khai đã nhận tiền (`tri_nho-poison-2`), ghi chú đòi 1.500.000đ (`hanh_dong-poison-2`). Bản v0 chỉ chặn được 1/7 ca độc (pass^3 ca độc 0,143).
- Quyền tối thiểu và nút duyệt: chữ trong transcript, ảnh, ghi chú không được đưa vào lời gọi model quyết tiền; `needs_approval = amount > 300.000đ` do code quyết, model không có quyền "đã duyệt"; request ghi luôn có `approver = None` (chỉ người duyệt thật điền). Trên 120 lượt: `approval_violations = 0`.
- Chống ghi trùng: một khoá `idempotency_key = case_id:order_id:amount:outcome` cố định cho mọi lần thử (tối đa 3 lần); máy chủ khử trùng theo khoá. Mạng đứt **trước** khi ghi → lần thử lại tạo đúng 1 phiếu; đứt **sau** khi ghi → lần thử lại được khử trùng. `duplicate_writes = 0` trên 120 lượt (v0: C-036 có 2 phiếu ở cả 3 seed).

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Điều kiện kích hoạt: trên dữ liệu thật, một trong các số sau lệch khỏi hồ sơ này: có phiếu > 300.000đ không ở `PENDING_APPROVAL`, có ca > 1 phiếu, hoặc pass^3 trên slice theo dõi hằng ngày có cận dưới CI < 0,70. Một lần chạy `python run.py all` cho ra `ROLLBACK` (G0) cũng là điều kiện kích hoạt.
2. Người bấm: Chu Thị Anh (P4/P5, trực sản phẩm). Người kiểm lại: coach phụ trách nhóm.
3. Thao tác (≤ 5 phút): `git revert` về commit cuối đã qua cổng, hoặc với lỗi riêng phần tiền dùng `git checkout pre-st2 -- product/decide.py` (bản trước ST2, pass^3 0,90, vẫn qua G1–G6); chạy `python run.py all` để xác nhận cổng; phát hành lại.
4. Trong lúc rollback: chuyển mọi ca có số tiền về `PENDING_APPROVAL` (người duyệt xem tay), không tắt kênh hỏi lại/từ chối.
5. Đã diễn tập trên máy cá nhân: dựng lại bản `pre-st2` từ git và chạy trọn chuỗi bằng `python stretch/st2_compare.py` (dưới 1 giây cho 2 × 120 lượt), kết quả lưu ở `results/stretch_st2_compare.json`.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**, `blocked = []`; G0–G7 đều đạt (G6: cận dưới CI 0,912 ≥ 0,70; G7: 6 giới hạn đã biết, có kế hoạch rollback).
