import customtkinter as ctk



ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")



COLOR_PRIMARY = "#1F4E78"         
COLOR_PRIMARY_HOVER = "#163A5C"    
COLOR_PRIMARY_LIGHT = "#E8F0F7"    
COLOR_ACCENT = "#2E86C1"           


COLOR_BACKGROUND = "#F4F6F8"       
COLOR_SURFACE = "#FFFFFF"          
COLOR_SURFACE_ALT = "#F9FAFB"      
COLOR_SIDEBAR_BG = "#1B2B3A"       
COLOR_SIDEBAR_ITEM_HOVER = "#25405A"
COLOR_SIDEBAR_ITEM_ACTIVE = "#1F4E78"


COLOR_TEXT_PRIMARY = "#1A1A1A"
COLOR_TEXT_SECONDARY = "#5A6672"
COLOR_TEXT_MUTED = "#8A97A3"
COLOR_TEXT_ON_DARK = "#F4F6F8"
COLOR_TEXT_ON_PRIMARY = "#FFFFFF"


COLOR_BORDER = "#D8DEE4"
COLOR_BORDER_STRONG = "#B7C0C9"


COLOR_SUCCESS = "#1E7E34"
COLOR_SUCCESS_BG = "#C6EFCE"
COLOR_ERROR = "#B02A2A"
COLOR_ERROR_BG = "#FFC7CE"
COLOR_WARNING = "#B8860B"
COLOR_WARNING_BG = "#FFF3CD"
COLOR_INFO = "#2E86C1"
COLOR_INFO_BG = "#D6EAF8"


COLOR_LOG_BG = "#0F1B24"
COLOR_LOG_TEXT = "#D8E6F0"
COLOR_LOG_INFO = "#7FB3D5"
COLOR_LOG_SUCCESS = "#7DCE82"
COLOR_LOG_WARNING = "#E6C25C"
COLOR_LOG_ERROR = "#E67C7C"



FONT_FAMILY = "Segoe UI"
FONT_FAMILY_MONO = "Consolas"

FONT_SIZE_TITLE = 24
FONT_SIZE_SUBTITLE = 14
FONT_SIZE_SECTION_HEADER = 18
FONT_SIZE_LABEL = 13
FONT_SIZE_BODY = 13
FONT_SIZE_SMALL = 11
FONT_SIZE_LOG = 12


def font_title(weight="bold"):
    return (FONT_FAMILY, FONT_SIZE_TITLE, weight)


def font_subtitle(weight="normal"):
    return (FONT_FAMILY, FONT_SIZE_SUBTITLE, weight)


def font_section_header(weight="bold"):
    return (FONT_FAMILY, FONT_SIZE_SECTION_HEADER, weight)


def font_label(weight="bold"):
    return (FONT_FAMILY, FONT_SIZE_LABEL, weight)


def font_body(weight="normal"):
    return (FONT_FAMILY, FONT_SIZE_BODY, weight)


def font_small(weight="normal"):
    return (FONT_FAMILY, FONT_SIZE_SMALL, weight)


def font_log(weight="normal"):
    return (FONT_FAMILY_MONO, FONT_SIZE_LOG, weight)



PADDING_TINY = 4
PADDING_SMALL = 8
PADDING_MEDIUM = 16
PADDING_LARGE = 24
PADDING_XLARGE = 32

GAP_TINY = 4
GAP_SMALL = 8
GAP_MEDIUM = 12
GAP_LARGE = 20



CORNER_RADIUS = 8
CORNER_RADIUS_SMALL = 4
CORNER_RADIUS_LARGE = 12

BORDER_WIDTH = 1



INPUT_HEIGHT = 40
BUTTON_HEIGHT = 42
BUTTON_HEIGHT_SMALL = 32
SIDEBAR_WIDTH = 220
HEADER_HEIGHT = 56


def primary_button_style():
    return {
        "fg_color": COLOR_PRIMARY,
        "hover_color": COLOR_PRIMARY_HOVER,
        "text_color": COLOR_TEXT_ON_PRIMARY,
        "corner_radius": CORNER_RADIUS,
        "height": BUTTON_HEIGHT,
        "font": font_body("bold"),
    }


def secondary_button_style():
    return {
        "fg_color": "transparent",
        "hover_color": COLOR_BORDER,
        "text_color": COLOR_PRIMARY,
        "border_width": BORDER_WIDTH,
        "border_color": COLOR_PRIMARY,
        "corner_radius": CORNER_RADIUS,
        "height": BUTTON_HEIGHT,
        "font": font_body("bold"),
    }


def danger_button_style():
    return {
        "fg_color": COLOR_ERROR,
        "hover_color": "#8C2222",
        "text_color": COLOR_TEXT_ON_PRIMARY,
        "corner_radius": CORNER_RADIUS,
        "height": BUTTON_HEIGHT,
        "font": font_body("bold"),
    }


def entry_style():
    return {
        "height": INPUT_HEIGHT,
        "corner_radius": CORNER_RADIUS,
        "border_color": COLOR_BORDER,
        "fg_color": COLOR_SURFACE,
        "text_color": COLOR_TEXT_PRIMARY,
        "font": font_body(),
    }


def card_style():
    return {
        "fg_color": COLOR_SURFACE,
        "corner_radius": CORNER_RADIUS,
        "border_width": BORDER_WIDTH,
        "border_color": COLOR_BORDER,
    }


def status_color_for(kind):
   
    mapping = {
        "success": COLOR_SUCCESS,
        "error": COLOR_ERROR,
        "warning": COLOR_WARNING,
        "info": COLOR_INFO,
    }
    return mapping.get(kind, COLOR_TEXT_SECONDARY)


def status_bg_for(kind):
   
    
    mapping = {
        "success": COLOR_SUCCESS_BG,
        "error": COLOR_ERROR_BG,
        "warning": COLOR_WARNING_BG,
        "info": COLOR_INFO_BG,
    }
    return mapping.get(kind, COLOR_SURFACE_ALT)


def log_color_for(level):
  
    
    mapping = {
        "info": COLOR_LOG_INFO,
        "success": COLOR_LOG_SUCCESS,
        "warning": COLOR_LOG_WARNING,
        "error": COLOR_LOG_ERROR,
    }
    return mapping.get(level, COLOR_LOG_TEXT)