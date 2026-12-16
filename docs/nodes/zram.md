---
node: zram
title: zram-generator
section: System services
status: done
---

# zram-generator

## Role

Creates a compressed RAM swap device (zram0) at boot, alongside a disk swap file used for hibernation.

## Facts

- zram0 is 4 GiB with priority 100; `/swapfile-hibernate` is 16 GiB with priority 10.
- Hibernation configuration and deployment: `hibernation/README.md`.

## Links

- [zram-generator GitHub](https://github.com/systemd/zram-generator)
- [ArchWiki: zram](https://wiki.archlinux.org/title/Zram)
