# Arch Linux dotfiles

**Interactive system architecture graph:** <https://mrslimek.github.io/dotfiles/>

`index.html` in this repo is a live map of my actual system: boot chain (UEFI → systemd-boot → UKI kernel → LUKS2 → systemd), system services, user session and the audio/media stack — laid out as a vertical tree. Click a node to highlight its connections, scroll to zoom, drag to pan. The source of truth for what runs on the machine is the graph itself; it is regenerated from the real system state, not from this README.

This dotfiles were written on the system with packages that are listed in the pkglist.txt.
They can be installed using pacman with this command:
```bash
sudo pacman -S --needed - < pkglist.txt
```

To deploy the Umbriel configuration and its session startup files:

```bash
cd ~/dotfiles
stow --no-folding -t "$HOME" umbriel
```

The package installs Umbriel's configuration, scratchpad startup script, and
KeePassXC's XDG autostart entry. It expects Python 3, Noctalia, Ghostty,
Luciole, Euphonica, Zen Browser, and KeePassXC to be installed. The `special`,
`browser`, and `passwords` scratchpads are bound to Super+S, Super+B, and
Super+K. Luciole's scratchpad window starts in `~/Projects`.

Noctalia generates `~/.config/umbriel/noctalia.toml` at runtime, so Stow
intentionally leaves that file alone. `--no-folding` prevents the generated
file from being linked indirectly through the containing directory. Existing
regular files at other target paths must be reconciled before Stow can create
its links.

The system-wide zram and hibernation configuration is in
[`hibernation/`](hibernation/README.md). Its deployment requires a prepared
swap file and root access; see the package README before applying it.
