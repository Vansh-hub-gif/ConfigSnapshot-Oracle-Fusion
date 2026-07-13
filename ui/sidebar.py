import customtkinter as ctk

from ui.theme import (
    COLOR_SIDEBAR_BG,
    COLOR_SIDEBAR_ITEM_HOVER,
    COLOR_SIDEBAR_ITEM_ACTIVE,
    COLOR_TEXT_ON_DARK,
    COLOR_TEXT_MUTED,
    COLOR_SUCCESS,
    COLOR_ERROR,
    COLOR_WARNING,
    COLOR_BORDER,
    FONT_FAMILY,
    FONT_SIZE_TITLE,
    FONT_SIZE_BODY,
    FONT_SIZE_SMALL,
    PADDING_MEDIUM,
    PADDING_SMALL,
    PADDING_LARGE,
    SIDEBAR_WIDTH,
    CORNER_RADIUS,
)


APP_VERSION = "1.0.0"

NAV_ITEMS = [
    ("dashboard", "Dashboard"),
    ("snapshot", "Configuration Snapshot"),
    ("logs", "Logs"),
    ("settings", "Settings"),
]


class Sidebar(ctk.CTkFrame):
    

    def __init__(self, master, on_navigate=None, active_page="dashboard", **kwargs):
        super().__init__(
            master,
            fg_color=COLOR_SIDEBAR_BG,
            corner_radius=0,
            width=SIDEBAR_WIDTH,
            **kwargs
        )

        self.on_navigate = on_navigate
        self.active_page = active_page

        self._nav_buttons = {}

        self.grid_propagate(False)


        self.grid_rowconfigure(0, weight=0)   
        self.grid_rowconfigure(1, weight=0)   
        self.grid_rowconfigure(2, weight=0)   
        self.grid_rowconfigure(3, weight=1)   
        self.grid_rowconfigure(4, weight=0)   

        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_navigation()
        self._build_spacer()
        self._build_status_section()

        self.set_active_page(self.active_page)

    
    def _build_header(self):

        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(PADDING_LARGE, PADDING_MEDIUM))
        header_frame.grid_columnconfigure(0, weight=1)

        logo_label = ctk.CTkLabel(
            header_frame,
            text="ConfigSnapshot",
            font=(FONT_FAMILY, FONT_SIZE_TITLE - 6, "bold"),
            text_color=COLOR_TEXT_ON_DARK,
            anchor="w",
        )
        logo_label.grid(row=0, column=0, sticky="w")

        tagline_label = ctk.CTkLabel(
            header_frame,
            text="Oracle Fusion Config Tool",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        tagline_label.grid(row=1, column=0, sticky="w", pady=(2, 0))

        divider = ctk.CTkFrame(self, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=1, column=0, sticky="ew", padx=PADDING_MEDIUM, pady=(0, PADDING_SMALL))



    def _build_navigation(self):

        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.grid(row=2,
                       column=0, 
                       sticky="new",
                       padx=PADDING_SMALL,
                       pady=(PADDING_SMALL,
                     0))
        nav_frame.grid_columnconfigure(0, weight=1)

        for index, (page_key, label) in enumerate(NAV_ITEMS):

            button = ctk.CTkButton(
                nav_frame,
                text=label,
                anchor="w",
                height=42,
                corner_radius=CORNER_RADIUS,
                fg_color="transparent",
                hover_color=COLOR_SIDEBAR_ITEM_HOVER,
                text_color=COLOR_TEXT_ON_DARK,
                font=(FONT_FAMILY, FONT_SIZE_BODY),
                command=lambda key=page_key: self._handle_nav_click(key),
            )
            button.grid(row=index, column=0, sticky="ew", pady=(0, 4), padx=PADDING_SMALL)

            self._nav_buttons[page_key] = button

    def _build_spacer(self):
        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.grid(row=3, column=0, sticky="nsew")



    def _build_status_section(self):

        status_frame = ctk.CTkFrame(self, fg_color="transparent")
        status_frame.grid(row=4, column=0, sticky="sew", padx=PADDING_MEDIUM, pady=(PADDING_SMALL, PADDING_LARGE))
        status_frame.grid_columnconfigure(0, weight=1)

        divider = ctk.CTkFrame(status_frame, height=1, fg_color=COLOR_BORDER)
        divider.grid(row=0, column=0, sticky="ew", pady=(0, PADDING_SMALL))

        env_row = ctk.CTkFrame(status_frame, fg_color="transparent")
        env_row.grid(row=1, column=0, sticky="ew", pady=(0, 4))
        env_row.grid_columnconfigure(1, weight=1)

        env_label_title = ctk.CTkLabel(
            env_row,
            text="Environment:",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        env_label_title.grid(row=0, column=0, sticky="w")

        self.environment_value_label = ctk.CTkLabel(
            env_row,
            text="Mock",
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=COLOR_TEXT_ON_DARK,
            anchor="e",
        )
        self.environment_value_label.grid(row=0, column=1, sticky="e")

        conn_row = ctk.CTkFrame(status_frame, fg_color="transparent")
        conn_row.grid(row=2, column=0, sticky="ew", pady=(0, 4))
        conn_row.grid_columnconfigure(1, weight=1)

        conn_label_title = ctk.CTkLabel(
            conn_row,
            text="Connection:",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        conn_label_title.grid(row=0, column=0, sticky="w")

        self.connection_indicator = ctk.CTkLabel(
            conn_row,
            text="● Unknown",
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=COLOR_WARNING,
            anchor="e",
        )
        self.connection_indicator.grid(row=0, column=1, sticky="e")

        version_label = ctk.CTkLabel(
            status_frame,
            text=f"Version {APP_VERSION}",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
        )
        version_label.grid(row=3, column=0, sticky="w", pady=(PADDING_SMALL, 0))



    def set_active_page(self, page_key):
       
        self.active_page = page_key

        for key, button in self._nav_buttons.items():
            if key == page_key:
                button.configure(
                    fg_color=COLOR_SIDEBAR_ITEM_ACTIVE,
                    text_color=COLOR_TEXT_ON_DARK,
                    font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
                )
            else:
                button.configure(
                    fg_color="transparent",
                    text_color=COLOR_TEXT_ON_DARK,
                    font=(FONT_FAMILY, FONT_SIZE_BODY, "normal"),
                )

    def set_environment(self, mode_label):
       
        self.environment_value_label.configure(text=mode_label)

    def set_connection_status(self, status):
      
        if status == "connected":
            self.connection_indicator.configure(text="● Connected", text_color=COLOR_SUCCESS)
        elif status == "disconnected":
            self.connection_indicator.configure(text="● Disconnected", text_color=COLOR_ERROR)
        else:
            self.connection_indicator.configure(text="● Unknown", text_color=COLOR_WARNING)


    def _handle_nav_click(self, page_key):
        self.set_active_page(page_key)

        if callable(self.on_navigate):
            self.on_navigate(page_key)