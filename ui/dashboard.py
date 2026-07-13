# ui/dashboard.py
"""
Dashboard Page for ConfigSnapshot Desktop Application.

Provides an at-a-glance enterprise dashboard with:
- Welcome section
- Oracle connection summary card
- Environment card
- Last snapshot summary card
- Quick Actions (Test Connection, Generate Snapshot, Generate Excel Workbook)
- Recent Activity panel

Reuses existing backend modules directly (connectors, processors, excel)
without modifying their logic. All long-running operations run on
background threads to keep the UI responsive.
"""

import threading
from datetime import datetime

import customtkinter as ctk

from config import settings
from connectors.connector import fetch_data
from connectors.oracle_connector import test_connection
from processors.mapper import map_subinventories, map_locators
from excel.workbook_generator import generate_workbook
from ui.log_bus import LogBus

from ui.theme import (
    COLOR_BACKGROUND,
    COLOR_SURFACE,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    COLOR_SUCCESS,
    COLOR_ERROR,
    COLOR_WARNING,
    COLOR_INFO,
    FONT_FAMILY,
    FONT_SIZE_TITLE,
    FONT_SIZE_SUBTITLE,
    FONT_SIZE_SECTION_HEADER,
    FONT_SIZE_LABEL,
    FONT_SIZE_BODY,
    FONT_SIZE_SMALL,
    PADDING_LARGE,
    PADDING_MEDIUM,
    PADDING_SMALL,
    CORNER_RADIUS,
    card_style,
    primary_button_style,
    secondary_button_style,
    status_color_for,
)


class DashboardPage(ctk.CTkFrame):
    """
    Main dashboard/overview page.

    Args:
        master: Parent widget/container.
        username (str): Currently logged-in username, used for the welcome message.
        on_status_change (callable | None): Optional callback invoked as
            on_status_change(connection_status) where connection_status is
            "connected", "disconnected", or "unknown". Used to sync the
            sidebar's connection indicator.
    """

    def __init__(self, master, username="", on_status_change=None, **kwargs):
        super().__init__(master, fg_color=COLOR_BACKGROUND, **kwargs)

        self.username = username or "User"
        self.on_status_change = on_status_change

        self._is_busy = False
        self._last_data = None  # holds mapped {subinventories, locators}
        self._last_snapshot_time = None

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_body()

        self._refresh_environment_card()
        self._refresh_connection_card()

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------

    def _build_header(self):

        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=PADDING_LARGE, pady=(PADDING_LARGE, PADDING_MEDIUM))
        header_frame.grid_columnconfigure(0, weight=1)

        welcome_label = ctk.CTkLabel(
            header_frame,
            text=f"Welcome back, {self.username}",
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        welcome_label.grid(row=0, column=0, sticky="w")

        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Here's an overview of your Oracle Fusion configuration snapshot tool.",
            font=(FONT_FAMILY, FONT_SIZE_SUBTITLE),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        subtitle_label.grid(row=1, column=0, sticky="w", pady=(2, 0))

    # ------------------------------------------------------------------
    # Body Layout
    # ------------------------------------------------------------------

    def _build_body(self):

        body_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body_scroll.grid(row=1, column=0, sticky="nsew", padx=PADDING_LARGE, pady=(0, PADDING_LARGE))
        body_scroll.grid_columnconfigure(0, weight=1)
        body_scroll.grid_columnconfigure(1, weight=1)
        body_scroll.grid_columnconfigure(2, weight=1)

        self._build_summary_cards(body_scroll)
        self._build_quick_actions(body_scroll)
        self._build_recent_activity(body_scroll)

    # ------------------------------------------------------------------
    # Summary Cards
    # ------------------------------------------------------------------

    def _build_summary_cards(self, parent):

        # Connection summary card
        self.connection_card = ctk.CTkFrame(parent, **card_style())
        self.connection_card.grid(row=0, column=0, sticky="nsew", padx=(0, PADDING_SMALL), pady=(0, PADDING_MEDIUM))
        self.connection_card.grid_columnconfigure(0, weight=1)

        self._build_card_content(
            self.connection_card,
            title="Oracle Connection",
            icon="🔗",
        )

        self.connection_status_label = ctk.CTkLabel(
            self.connection_card,
            text="Unknown",
            font=(FONT_FAMILY, FONT_SIZE_SECTION_HEADER, "bold"),
            text_color=COLOR_WARNING,
            anchor="w",
        )
        self.connection_status_label.grid(row=2, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, 4))

        self.connection_detail_label = ctk.CTkLabel(
            self.connection_card,
            text="Connection has not been tested yet.",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
            wraplength=220,
            justify="left",
        )
        self.connection_detail_label.grid(row=3, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        # Environment card
        self.environment_card = ctk.CTkFrame(parent, **card_style())
        self.environment_card.grid(row=0, column=1, sticky="nsew", padx=PADDING_SMALL, pady=(0, PADDING_MEDIUM))
        self.environment_card.grid_columnconfigure(0, weight=1)

        self._build_card_content(
            self.environment_card,
            title="Environment",
            icon="⚙",
        )

        self.environment_value_label = ctk.CTkLabel(
            self.environment_card,
            text="Mock",
            font=(FONT_FAMILY, FONT_SIZE_SECTION_HEADER, "bold"),
            text_color=COLOR_INFO,
            anchor="w",
        )
        self.environment_value_label.grid(row=2, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, 4))

        self.environment_detail_label = ctk.CTkLabel(
            self.environment_card,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
            wraplength=220,
            justify="left",
        )
        self.environment_detail_label.grid(row=3, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        # Last snapshot card
        self.snapshot_card = ctk.CTkFrame(parent, **card_style())
        self.snapshot_card.grid(row=0, column=2, sticky="nsew", padx=(PADDING_SMALL, 0), pady=(0, PADDING_MEDIUM))
        self.snapshot_card.grid_columnconfigure(0, weight=1)

        self._build_card_content(
            self.snapshot_card,
            title="Last Snapshot",
            icon="📊",
        )

        self.snapshot_value_label = ctk.CTkLabel(
            self.snapshot_card,
            text="No snapshot yet",
            font=(FONT_FAMILY, FONT_SIZE_SECTION_HEADER, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        self.snapshot_value_label.grid(row=2, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, 4))

        self.snapshot_detail_label = ctk.CTkLabel(
            self.snapshot_card,
            text="Generate a snapshot to see results here.",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
            wraplength=220,
            justify="left",
        )
        self.snapshot_detail_label.grid(row=3, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

    def _build_card_content(self, card, title, icon):

        title_frame = ctk.CTkFrame(card, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(PADDING_MEDIUM, PADDING_SMALL))
        title_frame.grid_columnconfigure(1, weight=1)

        icon_label = ctk.CTkLabel(
            title_frame,
            text=icon,
            font=(FONT_FAMILY, FONT_SIZE_SECTION_HEADER),
        )
        icon_label.grid(row=0, column=0, sticky="w", padx=(0, 8))

        title_label = ctk.CTkLabel(
            title_frame,
            text=title,
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        title_label.grid(row=0, column=1, sticky="w")

        divider = ctk.CTkFrame(card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))

    # ------------------------------------------------------------------
    # Quick Actions
    # ------------------------------------------------------------------

    def _build_quick_actions(self, parent):

        actions_card = ctk.CTkFrame(parent, **card_style())
        actions_card.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, PADDING_MEDIUM))
        actions_card.grid_columnconfigure((0, 1, 2), weight=1)

        header_label = ctk.CTkLabel(
            actions_card,
            text="Quick Actions",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        header_label.grid(row=0, column=0, columnspan=3, sticky="w", padx=PADDING_MEDIUM, pady=(PADDING_MEDIUM, PADDING_SMALL))

        divider = ctk.CTkFrame(actions_card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, columnspan=3, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        self.test_connection_button = ctk.CTkButton(
            actions_card,
            text="Test Connection",
            command=self._handle_test_connection,
            **secondary_button_style(),
        )
        self.test_connection_button.grid(row=2, column=0, sticky="ew", padx=(PADDING_MEDIUM, PADDING_SMALL), pady=(0, PADDING_MEDIUM))

        self.generate_snapshot_button = ctk.CTkButton(
            actions_card,
            text="Generate Configuration Snapshot",
            command=self._handle_generate_snapshot,
            **primary_button_style(),
        )
        self.generate_snapshot_button.grid(row=2, column=1, sticky="ew", padx=PADDING_SMALL, pady=(0, PADDING_MEDIUM))

        self.generate_excel_button = ctk.CTkButton(
            actions_card,
            text="Generate Excel Workbook",
            command=self._handle_generate_excel,
            **primary_button_style(),
        )
        self.generate_excel_button.grid(row=2, column=2, sticky="ew", padx=(PADDING_SMALL, PADDING_MEDIUM), pady=(0, PADDING_MEDIUM))

        self.action_progress_bar = ctk.CTkProgressBar(
            actions_card,
            mode="indeterminate",
            corner_radius=CORNER_RADIUS,
            progress_color=COLOR_PRIMARY,
        )
        self.action_progress_bar.grid(row=3, column=0, columnspan=3, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))
        self.action_progress_bar.grid_remove()

        self.action_status_label = ctk.CTkLabel(
            actions_card,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        self.action_status_label.grid(row=4, column=0, columnspan=3, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

    # ------------------------------------------------------------------
    # Recent Activity
    # ------------------------------------------------------------------

    def _build_recent_activity(self, parent):

        activity_card = ctk.CTkFrame(parent, **card_style())
        activity_card.grid(row=2, column=0, columnspan=3, sticky="ew")
        activity_card.grid_columnconfigure(0, weight=1)

        header_label = ctk.CTkLabel(
            activity_card,
            text="Recent Activity",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        header_label.grid(row=0, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(PADDING_MEDIUM, PADDING_SMALL))

        divider = ctk.CTkFrame(activity_card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))

        self.activity_list_frame = ctk.CTkFrame(activity_card, fg_color="transparent")
        self.activity_list_frame.grid(row=2, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))
        self.activity_list_frame.grid_columnconfigure(0, weight=1)

        self._activity_rows = []

        self._add_activity_entry("Application started.", "info")

    def _add_activity_entry(self, message, kind="info"):

        LogBus.log(message, kind)

        timestamp = datetime.now().strftime("%H:%M:%S")
        color = status_color_for(kind)

        row_frame = ctk.CTkFrame(self.activity_list_frame, fg_color="transparent")
        row_frame.grid(row=len(self._activity_rows), column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure(1, weight=1)

        time_label = ctk.CTkLabel(
            row_frame,
            text=timestamp,
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            width=70,
            anchor="w",
        )
        time_label.grid(row=0, column=0, sticky="w")

        message_label = ctk.CTkLabel(
            row_frame,
            text=message,
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=color,
            anchor="w",
            wraplength=600,
            justify="left",
        )
        message_label.grid(row=0, column=1, sticky="w", padx=(PADDING_SMALL, 0))

        self._activity_rows.append(row_frame)

    # ------------------------------------------------------------------
    # UI State Helpers
    # ------------------------------------------------------------------

    def _set_busy(self, busy, status_text=""):
        self._is_busy = busy

        state = "disabled" if busy else "normal"
        self.test_connection_button.configure(state=state)
        self.generate_snapshot_button.configure(state=state)
        self.generate_excel_button.configure(state=state)

        if busy:
            self.action_progress_bar.grid()
            self.action_progress_bar.start()
        else:
            self.action_progress_bar.stop()
            self.action_progress_bar.grid_remove()

        self.action_status_label.configure(text=status_text, text_color=COLOR_TEXT_MUTED)

    def _refresh_environment_card(self):

        if settings.USE_MOCK:
            self.environment_value_label.configure(text="Mock", text_color=COLOR_INFO)
            self.environment_detail_label.configure(text="Using local sample data. No live Oracle calls are made.")
        else:
            self.environment_value_label.configure(text="Production", text_color=COLOR_PRIMARY)
            url_display = settings.ORACLE_BASE_URL or "(no URL configured)"
            self.environment_detail_label.configure(text=f"Connected to: {url_display}")

    def _refresh_connection_card(self):

        if settings.USE_MOCK:
            self.connection_status_label.configure(text="Connected (Mock)", text_color=COLOR_SUCCESS)
            self.connection_detail_label.configure(
                text="Running in Mock Mode. No live Oracle connection required."
            )
            self._notify_connection_status("connected")
        else:
            self.connection_status_label.configure(text="Unknown", text_color=COLOR_WARNING)
            self.connection_detail_label.configure(text="Connection has not been tested yet.")
            self._notify_connection_status("unknown")

    def _notify_connection_status(self, status):
        if callable(self.on_status_change):
            self.on_status_change(status)

    # ------------------------------------------------------------------
    # Test Connection
    # ------------------------------------------------------------------

    def _handle_test_connection(self):

        if self._is_busy:
            return

        if settings.USE_MOCK:
            self._add_activity_entry("Testing Oracle Fusion connection (Mock Mode)...", "info")
            self._on_test_connection_complete(True, "Mock mode active. No live Oracle connection required.")
            return

        self._set_busy(True, "Testing Oracle Fusion connection...")
        self._add_activity_entry("Testing Oracle Fusion connection...", "info")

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
        self._refresh_environment_card()

        if success:
            label = "Connected (Mock)" if settings.USE_MOCK else "Connected"
            self.connection_status_label.configure(text=label, text_color=COLOR_SUCCESS)
            self.connection_detail_label.configure(text=message)
            self._add_activity_entry(f"Connection test succeeded: {message}", "success")
            self._notify_connection_status("connected")
        else:
            self.connection_status_label.configure(text="Disconnected", text_color=COLOR_ERROR)
            self.connection_detail_label.configure(text=message)
            self._add_activity_entry(f"Connection test failed: {message}", "error")
            self._notify_connection_status("disconnected")

    # ------------------------------------------------------------------
    # Generate Snapshot (fetch + map, kept in memory)
    # ------------------------------------------------------------------

    def _handle_generate_snapshot(self):

        if self._is_busy:
            return

        self._set_busy(True, "Fetching configuration data...")
        self._add_activity_entry("Generating configuration snapshot...", "info")

        thread = threading.Thread(target=self._run_generate_snapshot_thread, daemon=True)
        thread.start()

    def _run_generate_snapshot_thread(self):
        try:
            raw_data = fetch_data()

            mapped_data = {
                "subinventories": map_subinventories(raw_data.get("subinventories", [])),
                "locators": map_locators(raw_data.get("locators", [])),
            }

            self.after(0, lambda: self._on_generate_snapshot_complete(True, mapped_data, None))

        except Exception as e:
            self.after(0, lambda: self._on_generate_snapshot_complete(False, None, str(e)))

    def _on_generate_snapshot_complete(self, success, mapped_data, error_message):
        self._set_busy(False)

        if success:
            self._last_data = mapped_data
            self._last_snapshot_time = datetime.now()

            sub_count = len(mapped_data["subinventories"])
            loc_count = len(mapped_data["locators"])

            self.snapshot_value_label.configure(
                text=self._last_snapshot_time.strftime("%d-%m-%Y %I:%M %p")
            )
            self.snapshot_detail_label.configure(
                text=f"{sub_count} Subinventories, {loc_count} Locators retrieved."
            )

            self._add_activity_entry(
                f"Snapshot generated successfully ({sub_count} subinventories, {loc_count} locators).",
                "success",
            )
        else:
            self.snapshot_detail_label.configure(text=f"Snapshot failed: {error_message}")
            self._add_activity_entry(f"Snapshot generation failed: {error_message}", "error")

    # ------------------------------------------------------------------
    # Generate Excel Workbook
    # ------------------------------------------------------------------

    def _handle_generate_excel(self):

        if self._is_busy:
            return

        self._set_busy(True, "Generating Excel workbook...")
        self._add_activity_entry("Generating Excel workbook...", "info")

        thread = threading.Thread(target=self._run_generate_excel_thread, daemon=True)
        thread.start()

    def _run_generate_excel_thread(self):
        try:
            data = self._last_data

            if data is None:
                raw_data = fetch_data()
                data = {
                    "subinventories": map_subinventories(raw_data.get("subinventories", [])),
                    "locators": map_locators(raw_data.get("locators", [])),
                }
                self._last_data = data
                self._last_snapshot_time = datetime.now()

            saved_path = generate_workbook(data)

            self.after(0, lambda: self._on_generate_excel_complete(True, saved_path, None))

        except Exception as e:
            self.after(0, lambda: self._on_generate_excel_complete(False, None, str(e)))

    def _on_generate_excel_complete(self, success, saved_path, error_message):
        self._set_busy(False)

        if success:
            self._add_activity_entry(f"Excel workbook generated: {saved_path}", "success")

            if self._last_snapshot_time:
                self.snapshot_value_label.configure(
                    text=self._last_snapshot_time.strftime("%d-%m-%Y %I:%M %p")
                )
        else:
            self._add_activity_entry(f"Excel workbook generation failed: {error_message}", "error")