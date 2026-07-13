import customtkinter as ctk

from ui.theme import COLOR_BACKGROUND
from ui.sidebar import Sidebar
from ui.login_page import LoginPage
from ui.dashboard import DashboardPage
from ui.snapshot_page import SnapshotPage
from ui.logs_page import LogsPage
from ui.settings_page import SettingsPage


class ConfigSnapshotApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Oracle Fusion Configuration Snapshot")
        self.geometry("1450x850")
        self.minsize(1300, 750)

        self.configure(fg_color=COLOR_BACKGROUND)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.username = ""
        self.sidebar = None
        self.content = None
        self.current_page = None

        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.show_login()

    def _on_close(self):
        self.destroy()

    def _clear_root(self):

        for widget in self.winfo_children():
            widget.destroy()

        self.current_page = None
        self.sidebar = None
        self.content = None

    def show_login(self):

        self._clear_root()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.current_page = LoginPage(
            self,
            on_login_success=self._on_login_success,
        )

        self.current_page.grid(row=0, column=0, sticky="nsew")

    def _on_login_success(self, base_url, username):

        self.username = username or "User"
        self._build_main_layout()

    def _build_main_layout(self):

        self._clear_root()

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(
            self,
            on_navigate=self._handle_navigate,
            active_page="dashboard",
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")

        self.content = ctk.CTkFrame(self, fg_color=COLOR_BACKGROUND, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self._show_page("dashboard")

    def _clear_content(self):

        if self.current_page is not None:
            self.current_page.destroy()
            self.current_page = None

    def _handle_navigate(self, page_key):
        self._show_page(page_key)

    def _show_page(self, page_key):

        self._clear_content()

        if page_key == "dashboard":
            self.current_page = DashboardPage(
                self.content,
                username=self.username,
                on_status_change=self._handle_status_change,
            )
        elif page_key == "snapshot":
            self.current_page = SnapshotPage(
                self.content,
                on_status_change=self._handle_status_change,
            )
        elif page_key == "logs":
            self.current_page = LogsPage(self.content)
        elif page_key == "settings":
            self.current_page = SettingsPage(
                self.content,
                on_status_change=self._handle_status_change,
                on_environment_change=self._handle_environment_change,
            )
        else:
            self.current_page = DashboardPage(
                self.content,
                username=self.username,
                on_status_change=self._handle_status_change,
            )

        self.current_page.grid(row=0, column=0, sticky="nsew")

        if self.sidebar is not None:
            self.sidebar.set_active_page(page_key)

    def _handle_status_change(self, status):
        if self.sidebar is not None:
            self.sidebar.set_connection_status(status)

    def _handle_environment_change(self, mode_label):
        if self.sidebar is not None:
            self.sidebar.set_environment(mode_label)