# Quản lý Gia Dụng – web app vận hành

Web app 1 file (`index.html`) chạy trên GitHub Pages, thay thế file Google Sheet "FILE MASTER GIA DỤNG".
Dữ liệu đồng bộ giữa các máy qua Google Drive (Apps Script). Miễn phí hoàn toàn.

- Link dùng hằng ngày: https://huynhminhsonwork-boop.github.io/gia-dung-quan-ly/
- Máy mới: mở **link kết nối** (có `#sync=<địa chỉ Web App>|<mã bảo mật>`), chỉ cần mở 1 lần. Link này giữ kín, không ghi vào repo. Lấy lại ở app: Cài đặt > Đồng bộ > "Sao chép link cho máy khác".

## Chức năng
Tổng quan · Thu/Chi · Dòng tiền (dự báo 8 tuần, kế hoạch thu/chi, báo động quỹ thấp) · Báo cáo LNR · Nhập hàng (đơn nhập, lọc hoàn thành/chưa hoàn thành, lịch hàng về, trả tiền, phân bổ ship, giá vốn) · Công nợ NCC · Vay/Nợ · Lời/Lỗ SKU (nhập file Shopee) · Cài đặt (phí sàn, nhóm danh mục, sao lưu, đồng bộ).

## Quy tắc nghiệp vụ quan trọng (khớp file cũ)
- Lợi nhuận ròng = Thu có lợi nhuận − Chi vận hành. Thu có LN = LN Shopee đã đối soát (**nhập tay mỗi tháng**) + LN bán lẻ ngoại sàn + Khác.
- Mỗi danh mục thuộc 1 trong 4 nhóm: thuLN, thuKhong, chiVH, chiKhong (đổi ở Cài đặt).
- Lời/lỗ SKU: lợi nhuận = giá sau giảm − giá vốn − phí sàn (13,5%+6%+1,5%) − voucher (5,5%, trần 50k) − phí hạ tầng 3.000 − ads − đóng gói − nhân sự 2.900/đơn.
- Trả tiền đơn nhập / "Đã trả" công nợ tự ghi 1 dòng chi NHẬP HÀNG vào sổ.

## Cập nhật chức năng mới
1. Mở Claude (claude.ai/code) với repo này, mô tả chức năng muốn thêm. Claude đọc `CLAUDE.md` để nắm cấu trúc.
2. Sửa `index.html`, chạy kiểm thử (`tools/test_ui.py`, `tools/test_sync.py`, cần Playwright + Chrome).
3. Commit và push lên `main`; GitHub Pages tự cập nhật sau 1–2 phút. Dữ liệu không bị mất vì nằm ở Drive.

## Dựng lại từ đầu (nếu mất Apps Script)
1. script.google.com > Dự án mới > dán `apps-script/Code.gs`, đổi `KEY` thành chuỗi ngẫu nhiên dài.
2. Triển khai > Ứng dụng web, Thực thi bằng "Tôi", Quyền truy cập "Bất kỳ ai", cấp quyền Drive.
3. Lấy URL dạng `https://script.google.com/macros/s/.../exec`, dán vào app (Cài đặt > Đồng bộ) cùng KEY.
4. Dữ liệu nằm trong file `gia-dung-du-lieu.json` ở Drive. Luôn tải sao lưu ở Cài đặt mỗi tuần.

## Lưu ý
- Repo công khai nên `seed.json` (dữ liệu cũ) ai cũng đọc được. Nên xóa `seed.json` sau khi các máy đã nạp xong.
- Số dư theo sổ lệch file cũ 15.843.287 ₫: dùng "Điều chỉnh số dư" ở Cài đặt.
- Một số đơn nhập cũ được đánh dấu "đã thanh toán đủ" vì file cũ không ghi rõ.
