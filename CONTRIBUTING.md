# Development / Разработка

Open an issue with measurements, part numbers and photos. Indicate the revision, side and test method. Keep guides and translations together. Include attribution and share changes under the relevant [terms](LICENSE.md).

В задаче укажите размеры, маркировку, ревизию, сторону и способ проверки. Приложите фотографии. Обновляйте инструкции вместе с переводами, сохраняйте авторство и [лицензии](LICENSE.md).

## Checks / Проверки

Run from the root with Python 3, a C compiler and qpdf. Edit `tools/design.py` for geometry, wiring and the default layout. Keep the board hooks and Vial keymap in their C files. When the Vial layout changes, update `firmware/vial-keycodes.json` (4 layers of 70 keycodes in matrix order) and rebuild the UF2.

Запускайте проверки из корня проекта с Python 3, компилятором C и qpdf. Геометрию, соединения и раскладку по умолчанию меняйте в `tools/design.py`, обработчики платы и раскладку Vial — в файлах C. При изменении раскладки Vial обновите `firmware/vial-keycodes.json` (4 слоя по 70 кодов в порядке матрицы) и пересоберите UF2.

```bash
python3 tools/design.py
python3 firmware/host_test.py
python3 firmware/check.py firmware/dist/Redox-1u-22-Vial.uf2
python3 tools/verify.py
git diff
```

[Build firmware](firmware/README.md) · [Сборка прошивки](firmware/README.ru.md)

## CAD

[Datum](ATTRIBUTION.md) · `datum check hardware/datum --fresh`. Use params/base.yaml for measurements. Inspect sections, re-export both formats through Datum and update tools/geometry.json if keys or posts move. The 15 outstanding assumptions require physical fit checks. Verify C6 at the left thumb post.

Размеры в params/base.yaml. После изменений проверьте сечения, выгрузите оба формата через Datum, обновите tools/geometry.json при смещении стоек или клавиш. Проверьте 15 допущений примеркой, особенно проход C6 у левой стойки.

## Manuals / Инструкции

Pycairo · Noto Sans · Noto Sans Mono · Liberation Sans · qpdf. Update Russian literals and tools/en.json together. Reuse supplied figures or render after CAD changes. Inspect both PDFs per language. / Обновите русские строки и tools/en.json. При изменении геометрии пересоберите иллюстрации. Просмотрите оба PDF на каждом языке.

```bash
# Optional / При изменении геометрии
blender -b -P tools/render_case.py -- stack L R mx usb pj close
blender -b -P tools/loom/render.py -- L R hero macro thumb side diodes rows
blender -b -P tools/loom/tray.py -- tray right open detail
# Both languages / Оба языка
python3 tools/manuals.py
```
