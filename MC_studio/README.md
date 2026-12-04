# MC studio
Магазин услуг (Windows). Первый запуск: создаётся аккаунт владельца.
Владелец управляет всеми услугами и добавляет пользователей; пользователи — только своими.
Данные: `%APPDATA%\MCStudio\shop.db`.

## Сборка .exe
Залей файлы в GitHub → вкладка **Actions** → *Build MC studio EXE* → артефакт `MC_studio_exe`.
Релиз с exe: создай тег `v1.0` (`git tag v1.0 && git push --tags`).
