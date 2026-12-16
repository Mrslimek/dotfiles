# Гибернация и zram

Системный пакет GNU Stow для текущей схемы Arch Linux: zram-generator с zstd,
swap-файл `/swapfile-hibernate` с приоритетом 10 и `image_size=0`. Приоритет
zram-generator по умолчанию — 100, поэтому zram используется раньше дискового
swap. В репозиторий не входят ни содержимое swap, ни `/etc/fstab` с UUID дисков.

Пакет рассчитан на ext4 внутри LUKS, systemd-initramfs с компонентами
`systemd-hibernate-resume`, UEFI и автоматическое определение образа через EFI,
как на исходной машине. На другой установке проверьте файловую систему,
шифрование, initramfs, настройки загрузки и доступное место; для Btrfs нужны
другие требования к созданию файла. Размер 16 ГиБ — конфигурация этой машины,
а не универсальный размер. Не используйте swap с эфемерным ключом шифрования
для гибернации.

## Новая установка

Установите `zram-generator`, убедитесь, что `/swapfile-hibernate` не существует
и что на **нужной зашифрованной файловой системе** достаточно места. Команда
ниже создаёт файл и размечает его как swap; не запускайте её поверх файла с
данными или не восстановленного образа гибернации:

```bash
sudo mkswap --file --size 16GiB /swapfile-hibernate
cd ~/dotfiles
sudo stow --no-folding --target=/ hibernation
sudo systemctl daemon-reload
sudo systemctl enable --now 'swapfile\x2dhibernate.swap'
```

`mkswap --file` требует достаточно новую версию util-linux. После загрузки
systemd-tmpfiles применит `image_size=0`. При необходимости применить сразу:

```bash
sudo systemd-tmpfiles --create /etc/tmpfiles.d/hibernate-image-size.conf
```

Затем перезагрузите систему и проверьте оба swap, приоритеты, `image_size` и
полный цикл гибернации с заранее сохранённой работой. Результат `CanHibernate`
подтверждает лишь доступность операции, а не успешное восстановление.

```bash
swapon --show
cat /sys/power/image_size
busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager CanHibernate
```

## Перенос текущей машины на Stow

В существующей установке эти два файла уже существуют. Убедитесь, что их
содержимое совпадает с репозиторием, прежде чем применять `--adopt`: эта опция
переносит содержимое существующего файла в репозиторий и может перезаписать
версию из dotfiles.

```bash
cd ~/dotfiles
cmp /etc/systemd/zram-generator.conf hibernation/etc/systemd/zram-generator.conf
cmp /etc/tmpfiles.d/hibernate-image-size.conf hibernation/etc/tmpfiles.d/hibernate-image-size.conf
sudo stow --adopt --no-folding --target=/ hibernation
sudo systemctl daemon-reload
sudo systemctl enable 'swapfile\x2dhibernate.swap'
```

На исходной машине тот же файл swap пока указан в `/etc/fstab`. После установки
и включения unit удалите **только** строку `/swapfile-hibernate ...` и её
комментарий из `/etc/fstab`, например через `sudoedit /etc/fstab`, затем:

```bash
sudo systemctl daemon-reload
systemctl status 'swapfile\x2dhibernate.swap' --no-pager
swapon --show
```

При наличии и unit-файла, и записи в fstab systemd отдаёт приоритет unit-файлу;
удаление старой записи оставляет единственный источник конфигурации. Уже
подключённый swap не нужно отключать ради переноса. Проверьте автоматическое
подключение после следующей обычной перезагрузки.

## Ограничения и удаление

`image_size=0` просит ядро минимизировать снимок, но не гарантирует гибернацию
при высокой нагрузке. Тест со Spider-Man завершился нехваткой RAM; следующая
попытка после закрытия игры зависла по неизвестной причине. Автоматическая
гибернация по крышке здесь не включается. Подробности исходных тестов: история
диагностики пользователя, файл `~/hibernation-status.md`, и журнал systemd.

Для отката отключите unit (`sudo systemctl disable --now
'swapfile\x2dhibernate.swap'`), затем `sudo stow --delete --no-folding --target=/
hibernation` и `sudo systemctl daemon-reload`. Перед отключением убедитесь, что
в swap достаточно свободной RAM и что нет образа, который нужно восстановить.
Swap-файл удаляйте только после `swapoff` и проверки через `swapon --show`.
Удаление пакета также убирает конфигурацию zram-generator, поэтому при желании
сохранить zram сначала предусмотрите его отдельную конфигурацию.
