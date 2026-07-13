import customtkinter as ctk

from ui.app import ConfigSnapshotApp


def main():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    app = ConfigSnapshotApp()
    app.mainloop()


if __name__ == "__main__":
    main()