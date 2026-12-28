#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

BASE = Path(__file__).resolve().parent


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def detect():
    disks = json.loads(command("lsblk", "-J", "-o", "PATH,TRAN,LABEL,TYPE,MOUNTPOINT"))["blockdevices"]
    matches = []
    for disk in disks:
        parts = disk.get("children", [])
        if disk["tran"] == "usb" and any(p["label"] == "VTOYEFI" for p in parts):
            matches.extend(p for p in parts if p["label"] == "Ventoy" and p["type"] == "part")
    if not matches:
        raise ValueError("Không tìm thấy USB Ventoy. Dùng --target nếu đã đổi nhãn ổ.")
    if len(matches) > 1:
        for i, part in enumerate(matches, 1):
            print(i, part["path"], part["mountpoint"] or "Chưa gắn")
        index = int(input("Chọn số thứ tự USB: "))
        if not 1 <= index <= len(matches):
            raise ValueError("Lựa chọn không hợp lệ")
        part = matches[index-1]
    else:
        part = matches[0]
    device = part["path"]
    if not part["mountpoint"]:
        subprocess.run(["udisksctl", "mount", "-b", device], check=True)
    return Path(command("findmnt", "-n", "-o", "TARGET", "-S", device))


def apply(root, restore):
    folder = root / "ventoy"
    config = folder / "ventoy.json"
    assets = folder / "nerith"
    backup = folder / ".nerith-backup"
    if any(p.is_symlink() for p in (folder, config, assets, backup)):
        raise ValueError("Đường dẫn chứa liên kết tượng trưng")
    if restore:
        if not (backup / "state.json").is_file():
            raise ValueError("Chưa có bản sao lưu để khôi phục")
        state = json.loads((backup / "state.json").read_text())
        old = backup / "ventoy.json"
        if state["config"] != old.is_file() or state["assets"] != (backup / "nerith").is_dir():
            raise ValueError("Bản sao lưu thiếu dữ liệu")
        if not config.is_file() or not assets.is_dir():
            raise ValueError("Thiếu cấu hình hoặc giao diện đã cài")
        if json.loads(config.read_bytes()).get("theme") != json.loads((BASE / "theme.json").read_text()):
            raise ValueError("Giao diện hiện tại đã thay đổi. Hãy kiểm tra bản sao lưu.")
        if old.exists():
            old.replace(config)
        else:
            config.unlink(missing_ok=True)
        if assets.exists():
            shutil.rmtree(assets)
        if (backup / "nerith").exists():
            (backup / "nerith").rename(assets)
        (backup / "state.json").unlink()
        backup.rmdir()
        return
    if assets.exists() and not assets.is_dir():
        raise ValueError("Đường dẫn nerith đã được dùng cho một tệp")
    settings = json.loads(config.read_bytes()) if config.exists() else {}
    if not isinstance(settings, dict):
        raise ValueError("ventoy.json phải chứa một đối tượng JSON")
    if any(key.startswith("theme_") for key in settings):
        raise ValueError("USB có cấu hình theme riêng theo chế độ boot. Hãy kiểm tra ventoy.json.")
    settings["theme"] = json.loads((BASE / "theme.json").read_text())
    if backup.exists():
        raise ValueError("Đã có bản sao lưu. Chạy --restore trước khi cài lại.")
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        shutil.copytree(BASE / "nerith", stage / "nerith")
        (stage / "config").write_text(json.dumps(settings, indent=4, ensure_ascii=False) + "\n")
        backup.mkdir()
        moved = False
        try:
            state = {"config": config.exists(), "assets": assets.exists()}
            (backup / "state.json").write_text(json.dumps(state))
            if config.exists():
                shutil.copyfile(config, backup / "ventoy.json")
            if assets.exists():
                assets.rename(backup / "nerith")
            moved = True
            (stage / "nerith").rename(assets)
            (stage / "config").replace(config)
        except OSError:
            if moved and assets.exists():
                shutil.rmtree(assets)
            if (backup / "nerith").exists():
                (backup / "nerith").rename(assets)
            shutil.rmtree(backup)
            raise


def main():
    parser = argparse.ArgumentParser(description="Cài giao diện Nerith cho Ventoy")
    parser.add_argument("--target", type=Path, help="Đường dẫn tới thư mục gốc USB đã gắn")
    parser.add_argument("--restore", action="store_true", help="Khôi phục bản sao lưu")
    args = parser.parse_args()
    try:
        root = args.target.resolve(strict=True) if args.target else detect()
        if not root.is_dir() or root == Path("/"):
            raise ValueError("Thư mục USB không hợp lệ")
        print("USB", root)
        apply(root, args.restore)
        subprocess.run(["sync", "-f", root], check=True)
        print("Đã khôi phục." if args.restore else "Đã cài Nerith.")
    except (OSError, ValueError, EOFError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Lỗi: {error}\n")


if __name__ == "__main__":
    main()
