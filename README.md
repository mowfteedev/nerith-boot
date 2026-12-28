# Nerith Boot

Giao diện Ventoy by Mowftee với nền đen, điểm nhấn xanh bạc hà và 7 mục mỗi trang. Dùng ↑ ↓ để cuộn.

![Menu Ventoy Nerith khi cuộn đến cuối danh sách ISO](preview.png)

## Cài trên Linux

Cắm USB Ventoy rồi chạy các lệnh sau. Cần Bash, Python 3, util-linux và UDisks2 nếu USB chưa được gắn.

```bash
git clone https://github.com/mowfteedev/nerith-boot.git
cd nerith-boot
./install.sh
```

Script tự tìm USB và sao lưu cấu hình trước khi đổi giao diện. Nếu đã đổi nhãn USB, dùng `./install.sh --target /đường/dẫn/USB`.

Chạy `./install.sh --restore` để khôi phục cấu hình và giao diện trước khi cài.
