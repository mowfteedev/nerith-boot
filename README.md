# Nerith Boot

Giao diện Ventoy by Mowftee với nền gần đen, điểm nhấn xanh bạc hà và 7 dòng menu. Dùng ↑ và ↓ để cuộn, End để đến mục cuối.

![Menu Ventoy khi cuộn đến cuối](preview.png)

## Cài trên Linux

Cần Python 3, Bash, util-linux và UDisks2 nếu USB chưa được gắn. Cắm USB đã cài Ventoy rồi chạy

```bash
git clone https://github.com/mowfteedev/nerith-boot.git
cd nerith-boot
./install.sh
```

Script tìm ổ USB có hai phân vùng mang nhãn Ventoy và VTOYEFI. Nếu có nhiều ổ phù hợp, chọn theo số thứ tự. Nếu đã đổi nhãn, truyền đường dẫn gốc của USB đã gắn bằng `./install.sh --target /đường/dẫn/USB`.

Script thay mục `theme` trong `ventoy/ventoy.json`, giữ các thiết lập boot và tên ISO hiện có. Bản sao lưu nằm trong `ventoy/.nerith-backup` trên USB. Giao diện hỗ trợ tám độ phân giải từ 800×600 đến 1920×1080.

## Khôi phục

```bash
./install.sh --restore
```

Lệnh này trả lại toàn bộ cấu hình và thư mục giao diện trước lúc cài. Các chỉnh sửa cấu hình sau khi cài sẽ bị thay thế. Để cài lại, khôi phục trước rồi chạy `./install.sh`. Với USB đổi nhãn, dùng thêm `--target`.
