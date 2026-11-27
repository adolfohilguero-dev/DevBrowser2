"""
DevBrowser - navegador especializado para desarrolladores
Motor: QtWebEngine (Chromium) vía PySide6
"""
import sys
import os
from PySide6.QtCore import QUrl, Qt, QSize
from PySide6.QtGui import QIcon, QAction, QKeySequence
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QToolBar, QLineEdit,
    QWidget, QVBoxLayout, QMenu, QToolButton, QStatusBar, QLabel
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage


def resource_path(relative_path: str) -> str:
    """Devuelve la ruta correcta tanto en desarrollo como empaquetado con PyInstaller."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


HOME_URL = QUrl.fromLocalFile(resource_path("assets/home.html"))

# Atajos de búsqueda: prefijo -> plantilla de URL
SEARCH_SHORTCUTS = {
    "so": "https://stackoverflow.com/search?q={q}",
    "gh": "https://github.com/search?q={q}",
    "mdn": "https://developer.mozilla.org/es/search?q={q}",
    "npm": "https://www.npmjs.com/search?q={q}",
    "yt": "https://www.youtube.com/results?search_query={q}",
}
DEFAULT_SEARCH = "https://www.google.com/search?q={q}"

# Marcadores agrupados por categoría de informática
BOOKMARKS = {
    "Programación": [
        ("GitHub", "https://github.com"),
        ("Stack Overflow", "https://stackoverflow.com"),
        ("MDN Web Docs", "https://developer.mozilla.org"),
        ("DevDocs", "https://devdocs.io"),
    ],
    "Redes": [
        ("Cloudflare Learning", "https://www.cloudflare.com/learning/"),
        ("Wireshark", "https://www.wireshark.org"),
    ],
    "Ciberseguridad": [
        ("OWASP", "https://owasp.org"),
        ("Have I Been Pwned", "https://haveibeenpwned.com"),
    ],
    "Bases de datos": [
        ("PostgreSQL Docs", "https://www.postgresql.org/docs/"),
        ("MongoDB Docs", "https://www.mongodb.com/docs/"),
    ],
    "Sistemas": [
        ("Microsoft Learn", "https://learn.microsoft.com"),
        ("Arch Wiki", "https://wiki.archlinux.org"),
    ],
}


def build_url_from_input(text: str) -> QUrl:
    text = text.strip()
    if not text:
        return HOME_URL

    for prefix, template in SEARCH_SHORTCUTS.items():
        if text.startswith(prefix + ":"):
            query = text.split(":", 1)[1].strip()
            return QUrl(template.format(q=QUrl.toPercentEncoding(query).data().decode()))

    looks_like_url = (
        "." in text and " " not in text
    ) or text.startswith("http://") or text.startswith("https://")

    if looks_like_url:
        if not text.startswith("http://") and not text.startswith("https://"):
            text = "https://" + text
        return QUrl(text)

    return QUrl(DEFAULT_SEARCH.format(q=QUrl.toPercentEncoding(text).data().decode()))


class DevPage(QWebEnginePage):
    """Página personalizada que intercepta el pseudo-esquema devbrowser://navigate
    usado por el formulario de búsqueda del panel de inicio."""

    def __init__(self, browser_tab, parent=None):
        super().__init__(parent)
        self.browser_tab = browser_tab

    def acceptNavigationRequest(self, url, nav_type, is_main_frame):
        if url.scheme() == "devbrowser" and url.host() == "navigate":
            query = QUrl.fromPercentEncoding(
                bytes(url.query(QUrl.FullyDecoded).split("q=")[-1], "utf-8")
            ) if "q=" in url.query() else ""
            from urllib.parse import parse_qs
            params = parse_qs(url.query())
            q = params.get("q", [""])[0]
            self.browser_tab.navigate_to(q)
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)


class BrowserTab(QWebEngineView):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setPage(DevPage(self, self))
        self.urlChanged.connect(self._on_url_changed)
        self.titleChanged.connect(self._on_title_changed)

    def navigate_to(self, text: str):
        self.load(build_url_from_input(text))

    def _on_url_changed(self, qurl: QUrl):
        if self.main_window.current_tab() is self:
            if qurl == HOME_URL:
                self.main_window.url_bar.setText("")
            else:
                self.main_window.url_bar.setText(qurl.toString())
            self.main_window.url_bar.setCursorPosition(0)

    def _on_title_changed(self, title: str):
        index = self.main_window.tabs.indexOf(self)
        if index >= 0:
            short = title if len(title) < 22 else title[:19] + "..."
            self.main_window.tabs.setTabText(index, short or "Nueva pestaña")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DevBrowser")
        self.resize(1280, 820)
        icon_path = resource_path("assets/icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.setDocumentMode(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self._sync_url_bar)
        self.setCentralWidget(self.tabs)

        self._build_toolbar()
        self._build_statusbar()
        self._apply_style()

        self.new_tab(HOME_URL)

    # ---------- pestañas ----------
    def current_tab(self) -> BrowserTab:
        return self.tabs.currentWidget()

    def new_tab(self, qurl: QUrl = None):
        tab = BrowserTab(self)
        index = self.tabs.addTab(tab, "Nueva pestaña")
        self.tabs.setCurrentIndex(index)
        tab.load(qurl or HOME_URL)
        return tab

    def close_tab(self, index: int):
        if self.tabs.count() <= 1:
            self.new_tab(HOME_URL)
        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        widget.deleteLater()

    def _sync_url_bar(self):
        tab = self.current_tab()
        if tab is None:
            return
        qurl = tab.url()
        self.url_bar.setText("" if qurl == HOME_URL else qurl.toString())

    # ---------- barra de herramientas ----------
    def _build_toolbar(self):
        toolbar = QToolBar("Navegación")
        toolbar.setIconSize(QSize(18, 18))
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        back = QAction("←", self)
        back.setToolTip("Atrás")
        back.triggered.connect(lambda: self.current_tab().back())
        toolbar.addAction(back)

        forward = QAction("→", self)
        forward.setToolTip("Adelante")
        forward.triggered.connect(lambda: self.current_tab().forward())
        toolbar.addAction(forward)

        reload_btn = QAction("⟳", self)
        reload_btn.setToolTip("Recargar")
        reload_btn.triggered.connect(lambda: self.current_tab().reload())
        toolbar.addAction(reload_btn)

        home_btn = QAction("⌂", self)
        home_btn.setToolTip("Inicio")
        home_btn.triggered.connect(lambda: self.current_tab().load(HOME_URL))
        toolbar.addAction(home_btn)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText(
            "Buscar o escribir una URL  ·  so: gh: mdn: npm: yt:"
        )
        self.url_bar.returnPressed.connect(self._go)
        toolbar.addWidget(self.url_bar)

        new_tab_btn = QAction("+", self)
        new_tab_btn.setToolTip("Nueva pestaña (Ctrl+T)")
        new_tab_btn.setShortcut(QKeySequence("Ctrl+T"))
        new_tab_btn.triggered.connect(lambda: self.new_tab(HOME_URL))
        toolbar.addAction(new_tab_btn)

        bm_button = QToolButton()
        bm_button.setText("Marcadores")
        bm_button.setPopupMode(QToolButton.InstantPopup)
        bm_button.setMenu(self._build_bookmarks_menu())
        toolbar.addWidget(bm_button)

    def _build_bookmarks_menu(self) -> QMenu:
        menu = QMenu(self)
        for category, links in BOOKMARKS.items():
            submenu = menu.addMenu(category)
            for name, url in links:
                action = submenu.addAction(name)
                action.triggered.connect(
                    lambda checked=False, u=url: self.current_tab().load(QUrl(u))
                )
        return menu

    def _go(self):
        self.current_tab().navigate_to(self.url_bar.text())

    # ---------- barra de estado ----------
    def _build_statusbar(self):
        bar = QStatusBar()
        self.setStatusBar(bar)
        label = QLabel("devbrowser · modo desarrollador")
        bar.addPermanentWidget(label)

    # ---------- estilo ----------
    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow, QToolBar, QStatusBar { background-color: #0d131c; border: none; }
            QTabWidget::pane { border: none; }
            QTabBar::tab {
                background: #0d131c; color: #9aa5b3;
                padding: 8px 16px; border: 1px solid #1b2430;
                border-bottom: none; font-family: 'Segoe UI';
            }
            QTabBar::tab:selected { background: #121a25; color: #e9eef5; }
            QLineEdit {
                background: #121a25; color: #e9eef5;
                border: 1px solid #1b2430; border-radius: 4px;
                padding: 6px 10px; font-family: 'Consolas';
            }
            QToolButton, QPushButton {
                color: #e9eef5; background: transparent;
                border: none; padding: 6px 10px;
            }
            QToolButton:hover { background: #121a25; border-radius: 4px; }
            QMenu { background: #121a25; color: #e9eef5; border: 1px solid #1b2430; }
            QMenu::item:selected { background: #1b2430; }
            QStatusBar QLabel { color: #9aa5b3; font-family: 'Consolas'; font-size: 11px; }
        """)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("DevBrowser")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
