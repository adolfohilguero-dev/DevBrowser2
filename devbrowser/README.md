# DevBrowser

Navegador de escritorio para Windows, especializado en recursos de informática.
Motor Chromium real vía QtWebEngine (PySide6).

## Qué incluye

- Pestañas, atrás/adelante/recargar, barra de direcciones con búsqueda.
- Atajos de búsqueda: `so:` Stack Overflow, `gh:` GitHub, `mdn:` MDN, `npm:` npm, `yt:` YouTube.
- Menú de marcadores agrupado por categoría (Programación, Redes, Ciberseguridad,
  Bases de datos, Sistemas) — edítalos en `main.py`, diccionario `BOOKMARKS`.
- Página de inicio propia (`assets/home.html`) con paleta de comandos y lista de
  atajos, en lugar de una plantilla genérica.
- Icono de la app generado desde tu logo (`assets/icon.ico`).

## Cómo ejecutarlo en desarrollo (Windows)

1. Instala Python 3.11+ desde python.org (marca "Add to PATH" al instalar).
2. Abre una terminal en esta carpeta y ejecuta:
   ```
   pip install -r requirements.txt
   python main.py
   ```

## Cómo generar el .exe

1. Con las dependencias ya instaladas (paso anterior), ejecuta:
   ```
   build.bat
   ```
2. El ejecutable final queda en `dist\DevBrowser.exe`. Es standalone: se puede
   copiar a otro PC Windows sin instalar Python allí.

Nota: el primer arranque del .exe puede tardar unos segundos (descomprime
Chromium en una carpeta temporal). Es normal en apps con QtWebEngine.

## Personalizar

- **Marcadores**: diccionario `BOOKMARKS` en `main.py`.
- **Atajos de búsqueda**: diccionario `SEARCH_SHORTCUTS` en `main.py`.
- **Página de inicio**: `assets/home.html` (HTML/CSS plano, sin dependencias externas).
- **Logo/icono**: sustituye `assets/logo.svg` y regenera `assets/icon.ico`
  (16/32/48/64/128/256 px) con cualquier conversor SVG→ICO si cambias el diseño.
