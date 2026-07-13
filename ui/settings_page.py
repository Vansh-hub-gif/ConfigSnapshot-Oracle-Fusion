import os
import customtkinter as ctk
from tkinter import filedialog, messagebox

import threading

from config import settings
from connectors.oracle_connector import test_connection
from ui.log_bus import LogBus

from ui.theme import (
    COLOR_BACKGROUND,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_SUCCESS,
    COLOR_ERROR,
    COLOR_WARNING,
    FONT_FAMILY,
    FONT_SIZE_TITLE,
    FONT_SIZE_LABEL,
    FONT_SIZE_BODY,
    PADDING_LARGE,
    PADDING_MEDIUM,
    PADDING_SMALL,
    card_style,
    entry_style,
    primary_button_style,
    secondary_button_style,
)


class SettingsPage(ctk.CTkFrame):

    def __init__(self, master, on_status_change=None, on_environment_change=None):
        super().__init__(master, fg_color=COLOR_BACKGROUND)

        self.on_status_change = on_status_change
        self.on_environment_change = on_environment_change

        self._is_busy = False

        self.grid_columnconfigure(0, weight=1)

        self.default_output_folder = os.path.abspath(
            getattr(settings, "OUTPUT_FOLDER", "output")
        )

        self.build_header()
        self.build_settings()
        self.load_settings()

        # Reflect current environment on the sidebar as soon as the page loads.
        self._notify_environment_change()

    def build_header(self):

        header = ctk.CTkFrame(self, fg_color="transparent")

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=PADDING_LARGE,
            pady=PADDING_LARGE,
        )

        title = ctk.CTkLabel(
            header,
            text="Settings",
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Application Configuration",
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle.pack(anchor="w")

    def build_settings(self):

        card = ctk.CTkFrame(self, **card_style())

        card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=PADDING_LARGE,
            pady=(0, PADDING_LARGE),
        )

        card.grid_columnconfigure(0, weight=1)

        mode_label = ctk.CTkLabel(
            card,
            text="Connection Mode",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        mode_label.grid(
            row=0,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(PADDING_MEDIUM, PADDING_SMALL),
            sticky="w",
        )

        self.mode = ctk.CTkOptionMenu(
            card,
            values=["Mock", "Production"],
        )

        self.mode.grid(
            row=1,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM),
            sticky="ew",
        )

        url_label = ctk.CTkLabel(
            card,
            text="Oracle Fusion URL",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        url_label.grid(
            row=2,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_SMALL),
            sticky="w",
        )

        self.url_entry = ctk.CTkEntry(card, **entry_style())
        self.url_entry.grid(
            row=3,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM),
            sticky="ew",
        )

        username_label = ctk.CTkLabel(
            card,
            text="Username",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        username_label.grid(
            row=4,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_SMALL),
            sticky="w",
        )

        self.username_entry = ctk.CTkEntry(card, **entry_style())
        self.username_entry.grid(
            row=5,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM),
            sticky="ew",
        )

        password_label = ctk.CTkLabel(
            card,
            text="Password",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        password_label.grid(
            row=6,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_SMALL),
            sticky="w",
        )

        self.password_entry = ctk.CTkEntry(card, show="•", **entry_style())
        self.password_entry.grid(
            row=7,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM),
            sticky="ew",
        )

        folder_label = ctk.CTkLabel(
            card,
            text="Default Output Folder",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        folder_label.grid(
            row=8,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_SMALL),
            sticky="w",
        )

        folder_row = ctk.CTkFrame(card, fg_color="transparent")
        folder_row.grid(
            row=9,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM),
            sticky="ew",
        )
        folder_row.grid_columnconfigure(0, weight=1)

        self.folder_entry = ctk.CTkEntry(folder_row, **entry_style())
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, PADDING_SMALL))

        browse_button = ctk.CTkButton(
            folder_row,
            text="Browse",
            command=self.browse_folder,
            **secondary_button_style(),
        )
        browse_button.grid(row=0, column=1)

        self.status_label = ctk.CTkLabel(
            card,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        self.status_label.grid(
            row=10,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_SMALL),
            sticky="w",
        )

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(
            row=11,
            column=0,
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM),
            sticky="ew",
        )
        button_row.grid_columnconfigure((0, 1, 2), weight=1)

        self.test_connection_btn = ctk.CTkButton(
            button_row,
            text="Test Connection",
            command=self.handle_test_connection,
            **secondary_button_style(),
        )
        self.test_connection_btn.grid(row=0, column=0, sticky="ew", padx=(0, PADDING_SMALL))

        self.reset_btn = ctk.CTkButton(
            button_row,
            text="Reset",
            command=self.reset_settings,
            **secondary_button_style(),
        )
        self.reset_btn.grid(row=0, column=1, sticky="ew", padx=PADDING_SMALL)

        self.save_btn = ctk.CTkButton(
            button_row,
            text="Save Settings",
            command=self.save_settings,
            **primary_button_style(),
        )
        self.save_btn.grid(row=0, column=2, sticky="ew", padx=(PADDING_SMALL, 0))

        self.mode.configure(command=self.on_mode_change)
        self.on_mode_change(self.mode.get())

    def on_mode_change(self, value):
        state = "disabled" if value == "Mock" else "normal"
        self.url_entry.configure(state=state)
        self.username_entry.configure(state=state)
        self.password_entry.configure(state=state)
        self._notify_environment_change(pending_label=value)

    def _notify_environment_change(self, pending_label=None):
        label = pending_label if pending_label is not None else self.mode.get()
        if callable(self.on_environment_change):
            self.on_environment_change(label)

    def _notify_connection_status(self, status):
        if callable(self.on_status_change):
            self.on_status_change(status)

    def _set_busy(self, busy):
        self._is_busy = busy
        state = "disabled" if busy else "normal"
        self.test_connection_btn.configure(state=state)
        self.save_btn.configure(state=state)
        self.reset_btn.configure(state=state)

    def handle_test_connection(self):
        if self._is_busy:
            return

        mode = self.mode.get()

        # Mock Mode: return success immediately, no Oracle API calls.
        if mode == "Mock":
            self.status_label.configure(
                text="Mock mode active. No live Oracle connection required.",
                text_color=COLOR_SUCCESS,
            )
            LogBus.log("Settings: connection test succeeded (Mock Mode).", "success")
            self._notify_connection_status("connected")
            return

        url = self.url_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not self.validate(mode, url, username, password):
            return

        settings.apply_credentials(
            base_url=url,
            username=username,
            password=password,
            use_mock=False,
        )

        self.status_label.configure(text="Testing connection...", text_color=COLOR_WARNING)
        LogBus.log("Settings: testing Oracle Fusion connection...", "info")
        self._set_busy(True)

        thread = threading.Thread(target=self._run_test_connection_thread, daemon=True)
        thread.start()

    def _run_test_connection_thread(self):
        try:
            success, message = test_connection()
        except Exception as e:
            success, message = False, f"Unexpected error: {str(e)}"

        self.after(0, lambda: self._on_test_connection_complete(success, message))

    def _on_test_connection_complete(self, success, message):
        self._set_busy(False)

        if success:
            self.status_label.configure(text=message, text_color=COLOR_SUCCESS)
            LogBus.log(f"Settings: connection test succeeded: {message}", "success")
            self._notify_connection_status("connected")
        else:
            self.status_label.configure(text=message, text_color=COLOR_ERROR)
            LogBus.log(f"Settings: connection test failed: {message}", "error")
            self._notify_connection_status("disconnected")

    def browse_folder(self):
        folder = filedialog.askdirectory(
            initialdir=self.folder_entry.get().strip() or os.getcwd()
        )

        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def validate(self, mode, url, username, password):
        if mode == "Production":
            if not url:
                self.status_label.configure(
                    text="Oracle Fusion URL is required.", text_color=COLOR_ERROR
                )
                return False

            if not username:
                self.status_label.configure(
                    text="Username is required.", text_color=COLOR_ERROR
                )
                return False

            if not password:
                self.status_label.configure(
                    text="Password is required.", text_color=COLOR_ERROR
                )
                return False

        return True

    def save_settings(self):
        mode = self.mode.get()
        url = self.url_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        folder = self.folder_entry.get().strip() or self.default_output_folder

        if not self.validate(mode, url, username, password):
            return

        settings.apply_credentials(
            base_url=url if mode == "Production" else settings.ORACLE_BASE_URL,
            username=username if mode == "Production" else settings.USERNAME,
            password=password if mode == "Production" else settings.PASSWORD,
            use_mock=(mode == "Mock"),
        )

        settings.OUTPUT_FOLDER = folder
        self.default_output_folder = folder

        self.status_label.configure(
            text="Settings saved successfully.", text_color=COLOR_SUCCESS
        )

        LogBus.log(f"Settings saved (Mode: {mode}).", "success")
        self._notify_environment_change(pending_label=mode)

        messagebox.showinfo("Success", "Settings Saved Successfully.")

    def reset_settings(self):
        self.load_settings()
        self.status_label.configure(text="Settings reset.", text_color=COLOR_TEXT_SECONDARY)
        LogBus.log("Settings reset to last saved configuration.", "info")

    def load_settings(self):
        self.mode.set("Mock" if settings.USE_MOCK else "Production")

        self.url_entry.delete(0, "end")
        self.url_entry.insert(0, settings.ORACLE_BASE_URL)

        self.username_entry.delete(0, "end")
        self.username_entry.insert(0, settings.USERNAME)

        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, settings.PASSWORD)

        self.folder_entry.delete(0, "end")
        self.folder_entry.insert(0, self.default_output_folder)

        self.on_mode_change(self.mode.get())