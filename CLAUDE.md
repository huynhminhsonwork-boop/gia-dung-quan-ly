# Ghi chú cho Claude khi sửa repo này

Người dùng: chủ doanh nghiệp nhỏ bán gia dụng trên Shopee, nói tiếng Việt. Trả lời và viết giao diện bằng tiếng Việt, ưu tiên dễ thao tác trên điện thoại.

## Kiến trúc
- Toàn bộ app là `index.html` (HTML+CSS+JS thuần, không build, không framework). `seed.json` = dữ liệu import từ Google Sheet cũ (tải bằng fetch khi bấm "Nạp dữ liệu").
- State toàn cục `S` = {cfg, cats, tx, loans, pos, dues, skus, costs, shopee, del, lastBackup}. Mọi thay đổi gọi `markDirty()` rồi `render()`. Xóa bản ghi phải gọi `tomb(id)` (SKU: `'sku:'+sku`) để đồng bộ không làm sống lại.
- Lưu: localStorage (`gd_master_v1`) luôn có; nếu có `SYNC` (`gd_sync_v1`) thì đẩy cả `S` lên Apps Script (`syncNow`, gộp theo id bằng `mergeState`, khóa lạc quan bằng số phiên bản `v`). Khi chạy trong artifact của Claude thì dùng `claude.use('db')` thay cho sync.
- Giao diện: hàm `vDash, vTx, vReport, vPo, vDebt, vLoan, vSku, vSet` trả về chuỗi HTML; sự kiện xử lý bằng ủy quyền ở `document.addEventListener('click'/'change')` qua thuộc tính `data-*`. Luôn `esc()` dữ liệu người dùng.
- Dòng tiền: `S.plans` (kế hoạch thu/chi, lặp hằng tháng) + công nợ chưa trả + đơn nhập còn nợ → `forecast(days)` dự báo số dư theo ngày; `cashMonths()` tổng hợp thực tế theo tháng; view `vCash`. Cảnh báo quỹ thấp dùng `cfg.minCash`.
- Tính toán chính: `monthRep` (báo cáo tháng), `skuCalc` (lời/lỗ SKU), `poRemain` (còn nợ đơn nhập, ưu tiên lịch công nợ).
- `apps-script/Code.gs`: máy chủ đồng bộ (mẫu, KEY là placeholder). KHÔNG ghi mã bảo mật thật hay link `#sync=` vào repo công khai.
- `tools/`: `parse.py`+`seed.py` tạo `seed.json` từ file Master; `test_ui.py`, `test_sync.py` kiểm thử bằng Playwright (route giả cho app và Apps Script).

## Việc hay làm
- Thêm danh mục mặc định: sửa `DEFAULT_CATS`. Đổi phí sàn mặc định: `blank()` → `cfg`.
- Thêm cột/field vào bản ghi: thêm vào form, bảng, và đảm bảo bản ghi cũ thiếu field vẫn chạy (không có migration).
- Sau khi sửa: chạy `node -e` kiểm cú pháp script, chạy 2 file test, rồi push `main`.

- Nhập hàng có 2 tab (`PF.tab`): 'po' (đơn nhập, lọc `PF`, lịch tháng `poCalendar`; hoàn thành = `poDone`: đã nhận + hết nợ) và 'recv' (`vRecv`, lịch giao/nhận hàng đã xác nhận cho nhân viên trực, dữ liệu `S.recv` = {id,d,kind nhan|giao,who,time,pack,qty,note,po,done}; `recvForm`, `recvText` để sao chép gửi Zalo). `S.recv` đã nằm trong normalize/mergeState/docsFor/wipe. Test: tools/test_recv.py.
- Nhập sao kê MB Bank (nút ở tab Thu/Chi): `parseBank(rows)` đọc sổ phụ (cột Phát sinh nợ/có), `bankPrepare` gợi ý danh mục (lịch sử `keyOf` → `BANK_RULES` → CHƯA PHÂN LOẠI), bỏ qua dòng đã nhập (tx.bk = số bút toán) và cảnh báo dòng có thể trùng khoản ghi tay; `bankModal` xem trước/sửa danh mục. Thêm quy tắc mới: sửa `BANK_RULES`. Test: tools/test_bank.py <file.json các dòng sheet>.
- Đối chiếu số dư ngân hàng: `S.cfg.bankRef`={d,bal,from} (đặt khi nhập sao kê hoặc nhập tay), `balanceAt(d)`, `bankGap()`, `bankRecon()` (nút ở thanh số dư tab Thu/Chi); "Điều chỉnh để khớp" cộng vào `cfg.adj` (không ảnh hưởng báo cáo lãi lỗ).
- Chi phí cố định hàng tháng (tab `fixed`, `vFixed`): dùng chung `S.plans` với rep='m' và t='chi' (thêm field `c` danh mục, `paid`={'YYYY-MM':txId}); `occIn`, `fixedStatus(m)` (đã trả = đánh dấu tay hoặc tự khớp danh mục + số tiền), `fixedForm`, mẫu `FIX_TPL`. `forecast` đưa khoản chưa trả quá hạn của tháng hiện tại vào hôm nay và bỏ khoản đã trả. Cảnh báo ở tổng quan khi đến hạn trong 3 ngày. Test: tools/test_fixed.py.
- Xuất cho Salework (nút ở tab Thu/Chi): `swOpen/swDraw/swData/swTable`; gộp tx theo (kỳ gộp ngày/tháng/năm × tiêu đề) giống form "Thu/Chi khác" của Salework: Tiêu đề, Danh mục, Ngày tạo (cuối kỳ, không quá hôm nay), Số tiền, Kênh, Cửa hàng, Người tạo, Ghi chú (liệt kê `diễn giải: số tiền`). Lưu trong `cfg`: `sw` (cột cố định), `swSkip` (danh mục không xuất, mặc định `SW_SKIP`), `swMap` (đổi tên tiêu đề), `swDone` (đã nhập tay, khóa theo kỳ+tiêu đề → số tiền). Xuất CSV/Excel (`loadXLSX`) hoặc sao chép từng ô. Test: tools/test_salework.py.
