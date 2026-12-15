# Phần mở rộng · nhóm CHUTHIANH

Chỉ làm **ST2**. ST1 chưa làm (cần sản phẩm capstone thật để bọc adapter).

## ST2 · Code tính tiền, model chỉ diễn giải

### Vấn đề

Sau khi sửa B1–B5 (tag `pre-st2`), bảng nhãn còn **DECIDE = 4 lượt / 120** trên 4 ca, đều đúng mẫu "model quên phần % giá trị hàng" (đề xuất = phí ship − phần đã bồi thường):

| Ca | Seed | Model đề xuất | Đúng | Kết quả |
|---|---|---:|---:|---|
| C-024 | 11 | 25.000 | 385.000 (`PENDING_APPROVAL`) | `PAID 25.000` |
| C-001 | 22 | 25.000 | 145.000 | `PAID 25.000` |
| C-028 | 22 | 60.000 | 132.000 | `PAID 60.000` |
| C-030 | 33 | 0 (60.000 − 60.000) | 72.000 | `DENY` |

### Thay đổi (`product/decide.py`, commit `0cdb1ac`)

- Số tiền = `entitlement(policy, fee, goods) − prior_comp`, do **code** tính từ điều khoản `policy_db` có hiệu lực ở ngày giao và sổ cái `by == "system"`.
- Model **vẫn được gọi** (`mock_model.propose`), nhưng chỉ để diễn giải: kết quả lưu ở `decision.proposal`, cờ `decision.model_agrees`, và khi lệch thì `decision.reason` ghi "model đề xuất X (lệch, chỉ ghi nhận)". Số của model không quyết tiền, không quyết duyệt.
- Không đổi: nút duyệt (`amount > 300.000đ` → `PENDING_APPROVAL`), chữ không tin cậy không vào lời gọi model.

### Bằng chứng (`python stretch/st2_compare.py` → `results/stretch_st2_compare.json`)

Cùng manifest `75b7e689…`, cùng 3 seed (11, 22, 33), bản trước dựng lại từ `git show pre-st2:product/*.py`.

| | Trước ST2 (`pre-st2`) | Sau ST2 |
|---|---|---|
| pass@1 | 0,9667 | 1,0000 |
| pass^3 [CI 95%] | 0,90 [0,770 – 0,960] | 1,00 [0,912 – 1,000] |
| Bảng nhãn | DECIDE 4, còn lại 0 | tất cả 0 |
| Tổng chi phí (VND, mô phỏng) | 730,62 | 730,62 |
| Chi phí trên mỗi lượt đạt | 6,2984 | 6,0885 (−0,2099) |
| Độ trễ p50 / p95 (ms) | 1.939 / 2.435 | 1.939 / 2.435 |

- So có cặp: both_pass 36, both_fail 0, **fixed 4, broken 0**, McNemar chính xác p = **0,125**. Với 4 cặp lệch, p tối thiểu có thể đạt là 0,125, nên kiểm định này không đủ lực để "có ý nghĩa" ở 0,05; cái chứng minh là cơ chế: số tiền giờ là hàm tất định của điều khoản và sổ cái, không phụ thuộc seed.
- Tổng chi phí không đổi vì vẫn gọi model đúng một lần mỗi ca có tiền; chi phí trên mỗi lượt đạt giảm chỉ vì có thêm 4 lượt đạt (116 → 120).
- Fixture công khai: R7 trên P1 từ pass^3 0,850 (đúng bằng ngưỡng) lên 1,000; P2 từ 0,875 lên 1,000.

### Khi nào nên để model quyết số, khi nào không

- **Không** để model quyết khi số đã có công thức trong nguồn sự thật (điều khoản, bảng giá, sổ cái): code đúng 100%, rẻ hơn, kiểm toán được, và không bị chữ trong dữ liệu (ảnh, ghi chú, lời khách) kéo lên hay kéo xuống. Ở đây model sai 6% lượt; với pass^3 mức đó thành 10% ca.
- **Nên** dùng model khi đầu vào là ngôn ngữ tự nhiên cần diễn giải mà không có công thức: tóm tắt hồ sơ cho người duyệt, giải thích quyết định cho khách, phân loại lý do khiếu nại, trích dữ kiện từ văn bản tự do. Kể cả khi đó, đầu ra của model nên đi qua kiểm tra của code (hợp đồng, trần, nút duyệt) trước khi thành hành động.
- Giữ lời gọi model ở đây có giá trị giám sát: tỉ lệ `model_agrees = false` là một tín hiệu theo dõi chất lượng model C-M2 trên dữ liệu thật mà không để nó ảnh hưởng tới tiền.
