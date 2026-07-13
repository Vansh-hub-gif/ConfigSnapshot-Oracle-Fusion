# ui/login_page.py
"""
Login Page for ConfigSnapshot Desktop Application.

Provides a professional Oracle Fusion style login screen where the user
enters their Oracle Fusion URL, Username, and Password. Credentials are
validated via a live connection test before the user is allowed to
proceed to the main application.
"""

import threading
import customtkinter as ctk

from config import settings
from config.settings import apply_credentials
from connectors.oracle_connector import test_connection
from ui.log_bus import LogBus
from ui.theme import (
    COLOR_BACKGROUND,
    COLOR_SURFACE,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_BORDER,
    COLOR_SUCCESS,
    COLOR_ERROR,
    COLOR_WARNING,
    FONT_FAMILY,
    FONT_SIZE_TITLE,
    FONT_SIZE_SUBTITLE,
    FONT_SIZE_LABEL,
    FONT_SIZE_BODY,
    PADDING_LARGE,
    PADDING_MEDIUM,
    PADDING_SMALL,
    CORNER_RADIUS,
)


class LoginPage(ctk.CTkFrame):
    """
    Login screen for entering and validating Oracle Fusion credentials.

    Args:
        master: Parent widget/container.
        on_login_success (callable): Callback invoked as
            on_login_success(base_url, username) once a connection
            has been successfully validated and the user clicks Login.
    """

    def __init__(self, master, on_login_success=None, **kwargs):
        super().__init__(master, fg_color=COLOR_BACKGROUND, **kwargs)

        self.on_login_success = on_login_success
        self._connection_verified = False
        self._is_busy = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

       
    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _build_ui(self):

        card = ctk.CTkFrame(
            self,
            fg_color=COLOR_SURFACE,
            corner_radius=CORNER_RADIUS,
            border_width=1,
            border_color=COLOR_BORDER,
            width=460,
            height=560
        )
        card.grid(row=0, column=0)
        card.grid_propagate(False)

        card.grid_columnconfigure(0, weight=1)

        # --- Header ---

        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.grid(
            row=0, column=0, sticky="ew",
            padx=PADDING_LARGE, pady=(PADDING_LARGE, PADDING_SMALL)
        )
        header_frame.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            header_frame,
            text="ConfigSnapshot",
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            text_color=COLOR_PRIMARY,
        )
        title_label.grid(row=0, column=0, sticky="w")

        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Oracle Fusion Cloud Configuration Extractor",
            font=(FONT_FAMILY, FONT_SIZE_SUBTITLE),
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle_label.grid(row=1, column=0, sticky="w", pady=(2, 0))

        divider = ctk.CTkFrame(card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, sticky="ew", padx=PADDING_LARGE, pady=(PADDING_SMALL, PADDING_MEDIUM))

        # --- Form ---

        form_frame = ctk.CTkFrame(card, fg_color="transparent")
        form_frame.grid(row=2, column=0, sticky="ew", padx=PADDING_LARGE)
        form_frame.grid_columnconfigure(0, weight=1)

        # Oracle URL
        url_label = ctk.CTkLabel(
            form_frame,
            text="Oracle Fusion URL",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        url_label.grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.url_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="https://your-instance.oraclecloud.com",
            height=40,
            corner_radius=CORNER_RADIUS,
            border_color=COLOR_BORDER,
        )
        self.url_entry.grid(row=1, column=0, sticky="ew", pady=(0, PADDING_MEDIUM))

        # Username
        username_label = ctk.CTkLabel(
            form_frame,
            text="Username",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        username_label.grid(row=2, column=0, sticky="w", pady=(0, 4))

        self.username_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter your username",
            height=40,
            corner_radius=CORNER_RADIUS,
            border_color=COLOR_BORDER,
        )
        self.username_entry.grid(row=3, column=0, sticky="ew", pady=(0, PADDING_MEDIUM))

        # Password
        password_label = ctk.CTkLabel(
            form_frame,
            text="Password",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        password_label.grid(row=4, column=0, sticky="w", pady=(0, 4))

        self.password_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter your password",
            show="•",
            height=40,
            corner_radius=CORNER_RADIUS,
            border_color=COLOR_BORDER,
        )
        self.password_entry.grid(row=5, column=0, sticky="ew", pady=(0, PADDING_SMALL))

        # Remember credentials checkbox
        self.remember_var = ctk.BooleanVar(value=False)

        self.remember_checkbox = ctk.CTkCheckBox(
            form_frame,
            text="Remember credentials for this session",
            variable=self.remember_var,
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_SECONDARY,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
        )
        self.remember_checkbox.grid(row=6, column=0, sticky="w", pady=(0, PADDING_MEDIUM))

        # --- Status label ---

        self.status_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
            wraplength=380,
            justify="left",
        )
        self.status_label.grid(row=7, column=0, sticky="ew", pady=(0, PADDING_SMALL))

        # --- Buttons ---

        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.grid(row=8, column=0, sticky="ew", pady=(0, PADDING_MEDIUM))
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        self.test_button = ctk.CTkButton(
            button_frame,
            text="Test Connection",
            height=42,
            corner_radius=CORNER_RADIUS,
            fg_color="transparent",
            border_width=1,
            border_color=COLOR_PRIMARY,
            text_color=COLOR_PRIMARY,
            hover_color=COLOR_BORDER,
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            command=self._handle_test_connection,
        )
        self.test_button.grid(row=0, column=0, sticky="ew", padx=(0, PADDING_SMALL))

        self.login_button = ctk.CTkButton(
            button_frame,
            text="Login",
            height=42,
            corner_radius=CORNER_RADIUS,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            command=self._handle_login,
            state="normal",
        )
        self.login_button.grid(row=0, column=1, sticky="ew", padx=(PADDING_SMALL, 0))

        # --- Progress bar (indeterminate, shown during background work) ---

        self.progress_bar = ctk.CTkProgressBar(
            form_frame,
            mode="indeterminate",
            corner_radius=CORNER_RADIUS,
            progress_color=COLOR_PRIMARY,
        )
        self.progress_bar.grid(row=9, column=0, sticky="ew", pady=(0, PADDING_LARGE))
        self.progress_bar.grid_remove()

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _get_field_values(self):
        return (
            self.url_entry.get().strip(),
            self.username_entry.get().strip(),
            self.password_entry.get(),
        )

    def _validate_fields(self):
        base_url, username, password = self._get_field_values()

        if settings.USE_MOCK:
            if not username:
                self._set_status("Username is required.", COLOR_ERROR)
                return False
            return True

        if not base_url:
            self._set_status("Oracle Fusion URL is required.", COLOR_ERROR)
            return False

        if not username:
            self._set_status("Username is required.", COLOR_ERROR)
            return False

        if not password:
            self._set_status("Password is required.", COLOR_ERROR)
            return False

        return True

    # ------------------------------------------------------------------
    # Status / UI State Helpers
    # ------------------------------------------------------------------

    def _set_status(self, message, color):
        self.status_label.configure(text=message, text_color=color)

    def _set_busy(self, busy):
        self._is_busy = busy

        state = "disabled" if busy else "normal"

        self.test_button.configure(state=state)
        self.url_entry.configure(state=state)
        self.username_entry.configure(state=state)
        self.password_entry.configure(state=state)

        if busy:
            self.progress_bar.grid()
            self.progress_bar.start()
        else:
            self.progress_bar.stop()
            self.progress_bar.grid_remove()

    # ------------------------------------------------------------------
    # Test Connection
    # ------------------------------------------------------------------

    def _handle_test_connection(self):

        if self._is_busy:
            return

        if not self._validate_fields():
            return

        base_url, username, password = self._get_field_values()

        if settings.USE_MOCK:
            apply_credentials(
                base_url=base_url or None,
                username=username,
                password=password or None,
                use_mock=True,
            )

            self._connection_verified = True
            self._set_status("Mock mode active. No live Oracle connection required.", COLOR_SUCCESS)
            self.login_button.configure(state="normal")
            LogBus.log("Login: connection test succeeded (Mock Mode).", "success")
            return

        apply_credentials(
            base_url=base_url,
            username=username,
            password=password,
            use_mock=False,
        )

        self._connection_verified = False
        self.login_button.configure(state="disabled")

        self._set_status("Testing connection...", COLOR_WARNING)
        self._set_busy(True)
        LogBus.log("Login: testing Oracle Fusion connection...", "info")

        thread = threading.Thread(
            target=self._run_test_connection_thread,
            daemon=True,
        )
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
            self._connection_verified = True
            self._set_status(message, COLOR_SUCCESS)
            self.login_button.configure(state="normal")
            LogBus.log(f"Login: connection test succeeded: {message}", "success")
        else:
            self._connection_verified = False
            self._set_status(message, COLOR_ERROR)
            self.login_button.configure(state="disabled")
            LogBus.log(f"Login: connection test failed: {message}", "error")

    # ------------------------------------------------------------------
    # Login
    # ------------------------------------------------------------------
        # ------------------------------------------------------------------
    # Login
    # ------------------------------------------------------------------

    def _handle_login(self):

        if self._is_busy:
            return

        if not self._validate_fields():
            return

        base_url, username, password = self._get_field_values()

        apply_credentials(
            base_url=base_url,
            username=username,
            password=password,
            use_mock=False,
        )

        self._set_status(
            "Connecting to Oracle Fusion...",
            COLOR_WARNING
        )

        self._set_busy(True)

        LogBus.log(
            "Login: authenticating with Oracle Fusion...",
            "info"
        )

        thread = threading.Thread(
            target=self._run_login_connection_thread,
            args=(base_url, username),
            daemon=True,
        )

        thread.start()

    def _run_login_connection_thread(self, base_url, username):

        try:
            success, message = test_connection()

        except Exception as e:
            success = False
            message = f"Unexpected error: {str(e)}"

        self.after(
            0,
            lambda: self._on_login_connection_complete(
                success,
                message,
                base_url,
                username
            )
        )

    def _on_login_connection_complete(
        self,
        success,
        message,
        base_url,
        username
    ):

        self._set_busy(False)

        if success:
            self._connection_verified = True

            self._set_status(
                "Oracle Fusion connected. Loading application...",
                COLOR_SUCCESS
            )

            LogBus.log(
                "Login: Oracle Fusion authentication successful.",
                "success"
            )

            if callable(self.on_login_success):
                self.on_login_success(base_url, username)

        else:
            self._connection_verified = False

            self._set_status(
                message,
                COLOR_ERROR
            )

            LogBus.log(
                f"Login failed: {message}",
                "error"
            )