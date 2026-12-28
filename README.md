# Nerith Boot

A monochrome Ventoy theme by Mowftee. The menu shows six entries at a time. Use ↑ and ↓ to scroll.

![Nerith boot menu showing six entries](preview.png)

## Install on Linux

You’ll need Bash, Python 3, and util-linux. If your USB drive isn’t mounted, the installer uses UDisks2 to mount it.

Plug in your Ventoy USB drive and run

```bash
git clone https://github.com/mowfteedev/nerith-boot.git
cd nerith-boot
./install.sh
```

The installer detects the drive and backs up your configuration before applying the theme. If you changed the partition labels, specify the mount point with `./install.sh --target /path/to/usb`.

Run `./install.sh --restore` to restore the original configuration and theme.
