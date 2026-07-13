import os
import datetime
import customtkinter as ctk
from tkinter import filedialog, messagebox

from ui.log_bus import LogBus
from ui.theme import (
    COLOR_BACKGROUND,
    COLOR_SURFACE,
    COLOR_BORDER,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    COLOR_WARNING,
    COLOR_ERROR,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_LOG_INFO,
    FONT_FAMILY,
    FONT_SIZE_TITLE,
    FONT_SIZE_SECTION_HEADER,
    FONT_SIZE_BODY,
    PADDING_LARGE,
    PADDING_MEDIUM,
    CORNER_RADIUS,
    card_style,
    primary_button_style,
    secondary_button_style,
    log_color_for,
)


class LogsPage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color=COLOR_BACKGROUND
        )

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.build_header()
        self.build_logs()

        # Load full history so far, then subscribe for live updates.
        for timestamp, kind, message in LogBus.history():
            self._render_entry(timestamp, kind, message)

        LogBus.subscribe(self._on_log_entry)

    # --------------------------------------------------------

    def destroy(self):
        LogBus.unsubscribe(self._on_log_entry)
        super().destroy()

    # --------------------------------------------------------

    def build_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=PADDING_LARGE,
            pady=PADDING_LARGE
        )

        title = ctk.CTkLabel(
            header,
            text="Application Logs",
            font=(FONT_FAMILY, FONT_SIZE_TITLE, "bold"),
            text_color=COLOR_TEXT_PRIMARY
        )

        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="View application activities and export logs",
            font=(FONT_FAMILY, FONT_SIZE_BODY),
            text_color=COLOR_TEXT_SECONDARY
        )

        subtitle.pack(anchor="w")

    # --------------------------------------------------------

    def build_logs(self):

        card = ctk.CTkFrame(
            self,
            **card_style()
        )

        card.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=PADDING_LARGE,
            pady=(0, PADDING_LARGE)
        )

        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)

        self.log_box = ctk.CTkTextbox(
            card,
            border_width=1,
            border_color=COLOR_BORDER,
            corner_radius=CORNER_RADIUS
        )

        self.log_box.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=PADDING_MEDIUM,
            pady=PADDING_MEDIUM
        )

        # Color tags for each log level.
        self.log_box.tag_config("info", foreground=COLOR_LOG_INFO)
        self.log_box.tag_config("success", foreground=COLOR_SUCCESS)
        self.log_box.tag_config("warning", foreground=COLOR_WARNING)
        self.log_box.tag_config("error", foreground=COLOR_ERROR)
        self.log_box.tag_config("muted", foreground=COLOR_TEXT_SECONDARY)

        bottom = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        bottom.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=PADDING_MEDIUM,
            pady=(0, PADDING_MEDIUM)
        )

        bottom.grid_columnconfigure((0, 1, 2), weight=1)

        clear_btn = ctk.CTkButton(
            bottom,
            text="Clear Logs",
            command=self.clear_logs,
            **secondary_button_style()
        )

        clear_btn.grid(
            row=0,
            column=0,
            padx=5,
            sticky="ew"
        )

        save_btn = ctk.CTkButton(
            bottom,
            text="Export Logs",
            command=self.export_logs,
            **primary_button_style()
        )

        save_btn.grid(
            row=0,
            column=1,
            padx=5,
            sticky="ew"
        )

        open_btn = ctk.CTkButton(
            bottom,
            text="Open Log Folder",
            command=self.open_log_folder,
            **primary_button_style()
        )

        open_btn.grid(
            row=0,
            column=2,
            padx=5,
            sticky="ew"
        )

    # --------------------------------------------------------
    # LogBus integration
    # --------------------------------------------------------

    def _on_log_entry(self, entry):
        timestamp, kind, message = entry
        # LogBus may call this from a background thread; marshal to UI thread.
        try:
            self.after(0, lambda: self._render_entry(timestamp, kind, message))
        except Exception:
            pass

    def _render_entry(self, timestamp, kind, message):
        self.log_box.insert("end", f"[{timestamp}] ", ("muted",))
        self.log_box.insert("end", f"{message}\n", (kind,))
        self.log_box.see("end")

    # --------------------------------------------------------

    def write_log(self, text, kind="info"):
        LogBus.log(text, kind)

    # --------------------------------------------------------

    def clear_logs(self):

        self.log_box.delete(
            "1.0",
            "end"
        )

        LogBus.clear_history()
        self.write_log("Logs cleared.")

    # --------------------------------------------------------

    def export_logs(self):

        filename = filedialog.asksaveasfilename(

            defaultextension=".txt",

            filetypes=[
                ("Text File", "*.txt")
            ]
        )

        if not filename:
            return

        try:

            with open(
                filename,
                "w",
                encoding="utf-8"
            ) as f:

                f.write(
                    self.log_box.get(
                        "1.0",
                        "end"
                    )
                )

            messagebox.showinfo(
                "Success",
                "Logs exported successfully."
            )

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # --------------------------------------------------------

    def open_log_folder(self):

        folder = os.path.join(
            os.getcwd(),
            "logs"
        )

        os.makedirs(
            folder,
            exist_ok=True
        )

        try:

            if hasattr(os, "startfile"):
                os.startfile(folder)
            else:
                import subprocess
                import sys

                if sys.platform == "darwin":
                    subprocess.Popen(["open", folder])
                else:
                    subprocess.Popen(["xdg-open", folder])

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # --------------------------------------------------------

    def set_logs(self, text):

        self.log_box.delete(
            "1.0",
            "end"
        )

        self.log_box.insert(
            "end",
            text
        )

    def get_logs(self):

        return self.log_box.get(
            "1.0",
            "end"
        )
