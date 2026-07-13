import os
import threading
from datetime import datetime
from tkinter import filedialog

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
    entry_style,
    primary_button_style,
    secondary_button_style,
    status_color_for,
)


class SnapshotPage(ctk.CTkFrame):

    def __init__(self, master, on_status_change=None, **kwargs):
        super().__init__(master, fg_color=COLOR_BACKGROUND, **kwargs)

        self.on_status_change = on_status_change

        self.output_folder = os.path.abspath("output")
        self.include_subinventories = ctk.BooleanVar(value=True)
        self.include_locators = ctk.BooleanVar(value=True)

        self._is_busy = False
        self._last_data = None
        self._last_snapshot_time = None

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_body()

    def _build_header(self):

        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=PADDING_LARGE, pady=(PADDING_LARGE, PADDING_MEDIUM))
        header_frame.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            header_frame,
            text="Configuration Snapshot",
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        title_label.grid(row=0, column=0, sticky="w")

        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Fetch, map, and export Oracle Fusion configuration data.",
            font=(FONT_FAMILY, FONT_SIZE_SUBTITLE),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        subtitle_label.grid(row=1, column=0, sticky="w", pady=(2, 0))

    def _build_body(self):

        body_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body_scroll.grid(row=1, column=0, sticky="nsew", padx=PADDING_LARGE, pady=(0, PADDING_LARGE))
        body_scroll.grid_columnconfigure(0, weight=1)

        self._build_configuration_card(body_scroll)
        self._build_progress_card(body_scroll)
        self._build_activity_card(body_scroll)

    def _build_configuration_card(self, parent):

        card = ctk.CTkFrame(parent, **card_style())
        card.grid(row=0, column=0, sticky="ew", pady=(0, PADDING_MEDIUM))
        card.grid_columnconfigure(1, weight=1)

        header_label = ctk.CTkLabel(
            card,
            text="Snapshot Configuration",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        header_label.grid(row=0, column=0, columnspan=3, sticky="w", padx=PADDING_MEDIUM, pady=(PADDING_MEDIUM, PADDING_SMALL))

        divider = ctk.CTkFrame(card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, columnspan=3, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        folder_label = ctk.CTkLabel(
            card,
            text="Output Folder",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        folder_label.grid(row=2, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))

        self.folder_entry = ctk.CTkEntry(card, **entry_style())
        self.folder_entry.insert(0, self.output_folder)
        self.folder_entry.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(PADDING_MEDIUM, PADDING_SMALL), pady=(0, PADDING_MEDIUM))

        browse_button = ctk.CTkButton(
            card,
            text="Browse",
            command=self._handle_browse_folder,
            **secondary_button_style(),
        )
        browse_button.grid(row=3, column=2, sticky="ew", padx=(0, PADDING_MEDIUM), pady=(0, PADDING_MEDIUM))

        options_label = ctk.CTkLabel(
            card,
            text="Data to Include",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
        )
        options_label.grid(row=4, column=0, columnspan=3, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))

        subinventory_checkbox = ctk.CTkCheckBox(
            card,
            text="Include Subinventories",
            variable=self.include_subinventories,
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_PRIMARY,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY,
        )
        subinventory_checkbox.grid(row=5, column=0, columnspan=3, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))

        locator_checkbox = ctk.CTkCheckBox(
            card,
            text="Include Locators",
            variable=self.include_locators,
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_PRIMARY,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY,
        )
        locator_checkbox.grid(row=6, column=0, columnspan=3, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=7, column=0, columnspan=3, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))
        button_row.grid_columnconfigure((0, 1, 2), weight=1)

        self.test_connection_button = ctk.CTkButton(
            button_row,
            text="Test Connection",
            command=self._handle_test_connection,
            **secondary_button_style(),
        )
        self.test_connection_button.grid(row=0, column=0, sticky="ew", padx=(0, PADDING_SMALL))

        self.generate_snapshot_button = ctk.CTkButton(
            button_row,
            text="Generate Snapshot",
            command=self._handle_generate_snapshot,
            **primary_button_style(),
        )
        self.generate_snapshot_button.grid(row=0, column=1, sticky="ew", padx=PADDING_SMALL)

        self.generate_excel_button = ctk.CTkButton(
            button_row,
            text="Generate Excel",
            command=self._handle_generate_excel,
            **primary_button_style(),
        )
        self.generate_excel_button.grid(row=0, column=2, sticky="ew", padx=(PADDING_SMALL, 0))

    def _build_progress_card(self, parent):

        card = ctk.CTkFrame(parent, **card_style())
        card.grid(row=1, column=0, sticky="ew", pady=(0, PADDING_MEDIUM))
        card.grid_columnconfigure(0, weight=1)

        header_label = ctk.CTkLabel(
            card,
            text="Status",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        header_label.grid(row=0, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(PADDING_MEDIUM, PADDING_SMALL))

        divider = ctk.CTkFrame(card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        self.progress_bar = ctk.CTkProgressBar(
            card,
            mode="indeterminate",
            corner_radius=CORNER_RADIUS,
            progress_color=COLOR_PRIMARY,
        )
        self.progress_bar.grid(row=2, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))
        self.progress_bar.grid_remove()

        self.status_label = ctk.CTkLabel(
            card,
            text="Ready.",
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        self.status_label.grid(row=3, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))

        summary_row = ctk.CTkFrame(card, fg_color="transparent")
        summary_row.grid(row=4, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))
        summary_row.grid_columnconfigure((0, 1, 2), weight=1)

        self.subinventory_count_label = ctk.CTkLabel(
            summary_row,
            text="Subinventories: 0",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        self.subinventory_count_label.grid(row=0, column=0, sticky="w")

        self.locator_count_label = ctk.CTkLabel(
            summary_row,
            text="Locators: 0",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        self.locator_count_label.grid(row=0, column=1, sticky="w")

        self.last_run_label = ctk.CTkLabel(
            summary_row,
            text="Last Run: Never",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="e",
        )
        self.last_run_label.grid(row=0, column=2, sticky="e")

    def _build_activity_card(self, parent):

        card = ctk.CTkFrame(parent, **card_style())
        card.grid(row=2, column=0, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        header_label = ctk.CTkLabel(
            card,
            text="Activity Log",
            font=(FONT_FAMILY, FONT_SIZE_LABEL, "bold"),
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        header_label.grid(row=0, column=0, sticky="w", padx=PADDING_MEDIUM, pady=(PADDING_MEDIUM, PADDING_SMALL))

        divider = ctk.CTkFrame(card, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))

        self.activity_list_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.activity_list_frame.grid(row=2, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_MEDIUM))
        self.activity_list_frame.grid_columnconfigure(0, weight=1)

        self._activity_rows = []

        self._add_activity_entry("Snapshot page ready.", "info")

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
            wraplength=700,
            justify="left",
        )
        message_label.grid(row=0, column=1, sticky="w", padx=(PADDING_SMALL, 0))

        self._activity_rows.append(row_frame)

    def _set_busy(self, busy, status_text=""):

        self._is_busy = busy

        state = "disabled" if busy else "normal"
        self.test_connection_button.configure(state=state)
        self.generate_snapshot_button.configure(state=state)
        self.generate_excel_button.configure(state=state)

        if busy:
            self.progress_bar.grid()
            self.progress_bar.start()
        else:
            self.progress_bar.stop()
            self.progress_bar.grid_remove()

        self.status_label.configure(text=status_text or "Ready.", text_color=COLOR_TEXT_MUTED)

    def _notify_connection_status(self, status):
        if callable(self.on_status_change):
            self.on_status_change(status)

    def _handle_browse_folder(self):

        folder = filedialog.askdirectory(initialdir=self.output_folder or os.getcwd())

        if folder:
            self.output_folder = folder
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)
            self._add_activity_entry(f"Output folder set to {folder}", "info")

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

        if success:
            self.status_label.configure(text=message, text_color=COLOR_SUCCESS)
            self._add_activity_entry(f"Connection test succeeded: {message}", "success")
            self._notify_connection_status("connected")
        else:
            self.status_label.configure(text=message, text_color=COLOR_ERROR)
            self._add_activity_entry(f"Connection test failed: {message}", "error")
            self._notify_connection_status("disconnected")

    def _handle_generate_snapshot(self):

        if self._is_busy:
            return

        self._set_busy(True, "Fetching Oracle Fusion configuration data...")
        self._add_activity_entry("Generating configuration snapshot...", "info")

        thread = threading.Thread(target=self._run_generate_snapshot_thread, daemon=True)
        thread.start()

    def _run_generate_snapshot_thread(self):

        try:
            raw_data = fetch_data()

            subinventories = (
                map_subinventories(raw_data.get("subinventories", []))
                if self.include_subinventories.get()
                else []
            )

            locators = (
                map_locators(raw_data.get("locators", []))
                if self.include_locators.get()
                else []
            )

            mapped_data = {
                "subinventories": subinventories,
                "locators": locators,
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

            self.subinventory_count_label.configure(text=f"Subinventories: {sub_count}")
            self.locator_count_label.configure(text=f"Locators: {loc_count}")
            self.last_run_label.configure(text=f"Last Run: {self._last_snapshot_time.strftime('%d-%m-%Y %I:%M %p')}")

            self.status_label.configure(
                text="Snapshot generated successfully.",
                text_color=COLOR_SUCCESS,
            )

            self._add_activity_entry(
                f"Snapshot generated successfully ({sub_count} subinventories, {loc_count} locators).",
                "success",
            )
        else:
            self.status_label.configure(text=f"Snapshot failed: {error_message}", text_color=COLOR_ERROR)
            self._add_activity_entry(f"Snapshot generation failed: {error_message}", "error")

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

            output_folder = self.folder_entry.get().strip() or self.output_folder

            saved_path = generate_workbook(data, output_folder)

            self.after(0, lambda: self._on_generate_excel_complete(True, saved_path, None))

        except Exception as e:
            self.after(0, lambda: self._on_generate_excel_complete(False, None, str(e)))

    def _on_generate_excel_complete(self, success, saved_path, error_message):

        self._set_busy(False)

        if success:
            if self._last_snapshot_time:
                self.last_run_label.configure(text=f"Last Run: {self._last_snapshot_time.strftime('%d-%m-%Y %I:%M %p')}")

            self.status_label.configure(text=f"Workbook saved to {saved_path}", text_color=COLOR_SUCCESS)
            self._add_activity_entry(f"Excel workbook generated: {saved_path}", "success")
        else:
            self.status_label.configure(text=f"Workbook generation failed: {error_message}", text_color=COLOR_ERROR)
            self._add_activity_entry(f"Excel workbook generation failed: {error_message}", "error")

    def get_snapshot_data(self):
        return self._last_data