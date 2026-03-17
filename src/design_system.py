"""
Network Protocol Simulator - Design System
Author: Abdur Rehman
Date: February 2026

This module defines the design system including colors, typography,
and reusable UI component functions for consistent styling.
"""

import tkinter as tk
from tkinter import ttk

# ============================================================================
# COLOR PALETTE - Modern Design System
# ============================================================================

class Colors:
    """Modern color palette for the application."""

    # Primary Colors (Teal + Coral, professional and warm)
    PRIMARY = "#1F7A8C"          # Deep teal - main brand color
    PRIMARY_DARK = "#16606E"     # Darker teal for hover
    PRIMARY_LIGHT = "#3FA0B1"    # Lighter teal for accents

    # Secondary Colors
    SECONDARY = "#E07A5F"        # Coral
    SECONDARY_DARK = "#C86A52"
    SECONDARY_LIGHT = "#F0A48F"

    # Accent Colors
    ACCENT = "#2E5EAA"           # Calm blue
    ACCENT_DARK = "#254D8A"
    ACCENT_LIGHT = "#5C84C7"

    # Success, Warning, Error
    SUCCESS = "#2A9D8F"          # Teal-green
    SUCCESS_DARK = "#217C71"
    SUCCESS_LIGHT = "#51B5A9"

    WARNING = "#F2CC8F"          # Sand
    WARNING_DARK = "#D3B07B"
    WARNING_LIGHT = "#F6D9A9"

    ERROR = "#E76F51"            # Soft red
    ERROR_DARK = "#C75F45"
    ERROR_LIGHT = "#F19A84"

    # Neutral Colors (Light Theme)
    BG_LIGHT = "#F6F2EB"         # Warm ivory background
    BG_LIGHT_SECONDARY = "#FFFFFF"  # Card background
    BG_LIGHT_TERTIARY = "#EFE8DE"   # Subtle panel background

    TEXT_LIGHT = "#1B1F23"       # Dark text
    TEXT_LIGHT_SECONDARY = "#4A4F55"
    TEXT_LIGHT_TERTIARY = "#7A8086"

    BORDER_LIGHT = "#DED6CB"     # Warm border

    # Neutral Colors (Dark Theme)
    BG_DARK = "#11171A"
    BG_DARK_SECONDARY = "#1A2226"
    BG_DARK_TERTIARY = "#222C31"

    TEXT_DARK = "#F4F1EA"
    TEXT_DARK_SECONDARY = "#C9C4BB"
    TEXT_DARK_TERTIARY = "#9C978F"

    BORDER_DARK = "#2C363C"

    # Protocol-specific Colors
    PROTOCOL_SW = "#E76F51"      # Coral-red for Stop-and-Wait
    PROTOCOL_GBN = "#2E5EAA"     # Blue for Go-Back-N
    PROTOCOL_SR = "#2A9D8F"      # Green-teal for Selective Repeat

    # Network Element Colors
    PACKET_SENDING = "#2E5EAA"
    PACKET_ACK = "#2A9D8F"
    PACKET_LOST = "#E76F51"
    PACKET_TIMEOUT = "#F2CC8F"


class Theme:
    """Theme management for light/dark mode."""
    
    def __init__(self, mode="light"):
        """Initialize theme with specified mode."""
        self.mode = mode
        self.update_colors()
    
    def update_colors(self):
        """Update colors based on current theme mode."""
        if self.mode == "light":
            self.bg = Colors.BG_LIGHT
            self.bg_secondary = Colors.BG_LIGHT_SECONDARY
            self.bg_tertiary = Colors.BG_LIGHT_TERTIARY
            self.text = Colors.TEXT_LIGHT
            self.text_secondary = Colors.TEXT_LIGHT_SECONDARY
            self.text_tertiary = Colors.TEXT_LIGHT_TERTIARY
            self.border = Colors.BORDER_LIGHT
        else:  # dark mode
            self.bg = Colors.BG_DARK
            self.bg_secondary = Colors.BG_DARK_SECONDARY
            self.bg_tertiary = Colors.BG_DARK_TERTIARY
            self.text = Colors.TEXT_DARK
            self.text_secondary = Colors.TEXT_DARK_SECONDARY
            self.text_tertiary = Colors.TEXT_DARK_TERTIARY
            self.border = Colors.BORDER_DARK
    
    def toggle(self):
        """Toggle between light and dark mode."""
        self.mode = "dark" if self.mode == "light" else "light"
        self.update_colors()
        return self.mode


# ============================================================================
# TYPOGRAPHY SYSTEM
# ============================================================================

class Typography:
    """Typography system with consistent font definitions."""

    # Font Families (expressive, non-default)
    FONT_FAMILY_PRIMARY = "Bahnschrift"  # Geometric, modern
    FONT_FAMILY_SECONDARY = "Cambria"    # Serif for contrast
    FONT_FAMILY_MONO = "Consolas"        # Monospace for code/output
    
    # Font Sizes
    SIZE_HERO = 32          # Hero headings
    SIZE_H1 = 24            # Main headings
    SIZE_H2 = 20            # Sub headings
    SIZE_H3 = 16            # Section headings
    SIZE_BODY = 11          # Body text
    SIZE_SMALL = 9          # Small text
    SIZE_TINY = 8           # Tiny text
    
    # Font Weights
    WEIGHT_BOLD = "bold"
    WEIGHT_NORMAL = "normal"
    
    @staticmethod
    def get_font(size, weight="normal", family=None):
        """
        Get a font tuple for Tkinter.
        
        Args:
            size: Font size
            weight: Font weight (normal/bold)
            family: Font family (uses primary if None)
        
        Returns:
            Tuple: (family, size, weight)
        """
        if family is None:
            family = Typography.FONT_FAMILY_PRIMARY
        return (family, size, weight)
    
    @staticmethod
    def hero():
        """Hero font (32pt bold)."""
        return Typography.get_font(Typography.SIZE_HERO, Typography.WEIGHT_BOLD)
    
    @staticmethod
    def h1():
        """H1 font (24pt bold)."""
        return Typography.get_font(Typography.SIZE_H1, Typography.WEIGHT_BOLD)
    
    @staticmethod
    def h2():
        """H2 font (20pt bold)."""
        return Typography.get_font(Typography.SIZE_H2, Typography.WEIGHT_BOLD)
    
    @staticmethod
    def h3():
        """H3 font (16pt bold)."""
        return Typography.get_font(Typography.SIZE_H3, Typography.WEIGHT_BOLD)
    
    @staticmethod
    def body():
        """Body font (11pt normal)."""
        return Typography.get_font(Typography.SIZE_BODY)
    
    @staticmethod
    def body_bold():
        """Bold body font (11pt bold)."""
        return Typography.get_font(Typography.SIZE_BODY, Typography.WEIGHT_BOLD)
    
    @staticmethod
    def small():
        """Small font (9pt normal)."""
        return Typography.get_font(Typography.SIZE_SMALL)
    
    @staticmethod
    def mono():
        """Monospace font for code/output."""
        return (Typography.FONT_FAMILY_MONO, Typography.SIZE_BODY, Typography.WEIGHT_NORMAL)


# ============================================================================
# SPACING SYSTEM
# ============================================================================

class Spacing:
    """Consistent spacing system."""
    
    # Padding
    PADDING_NONE = 0
    PADDING_XS = 4
    PADDING_SM = 8
    PADDING_MD = 12
    PADDING_LG = 16
    PADDING_XL = 24
    PADDING_XXL = 32
    
    # Margins
    MARGIN_NONE = 0
    MARGIN_XS = 4
    MARGIN_SM = 8
    MARGIN_MD = 12
    MARGIN_LG = 16
    MARGIN_XL = 24
    MARGIN_XXL = 32
    
    # Border Radius
    RADIUS_NONE = 0
    RADIUS_SM = 4
    RADIUS_MD = 8
    RADIUS_LG = 12
    RADIUS_XL = 16
    RADIUS_FULL = 999  # Fully rounded


# ============================================================================
# REUSABLE UI COMPONENTS
# ============================================================================

class UIComponents:
    """Reusable UI component creation functions."""
    
    @staticmethod
    def create_button(parent, text, command=None, style="primary", theme=None):
        """
        Create a styled button.
        
        Args:
            parent: Parent widget
            text: Button text
            command: Command to execute on click
            style: Button style (primary/secondary/success/warning/error)
            theme: Theme object
        
        Returns:
            tk.Button: Configured button
        """
        if theme is None:
            theme = Theme()
        
        # Determine colors based on style
        color_map = {
            "primary": (Colors.PRIMARY, Colors.PRIMARY_DARK),
            "secondary": (Colors.SECONDARY, Colors.SECONDARY_DARK),
            "success": (Colors.SUCCESS, Colors.SUCCESS_DARK),
            "warning": (Colors.WARNING, Colors.WARNING_DARK),
            "error": (Colors.ERROR, Colors.ERROR_DARK),
        }
        
        bg_color, hover_color = color_map.get(style, color_map["primary"])
        
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg="white",
            font=Typography.body_bold(),
            padx=Spacing.PADDING_LG,
            pady=Spacing.PADDING_SM,
            relief=tk.FLAT,
            cursor="hand2",
            borderwidth=0
        )
        
        # Add hover effects
        def on_enter(e):
            button.config(bg=hover_color)
        
        def on_leave(e):
            button.config(bg=bg_color)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
        
        return button
    
    @staticmethod
    def create_label_frame(parent, text, theme=None):
        """
        Create a styled label frame.
        
        Args:
            parent: Parent widget
            text: Frame title
            theme: Theme object
        
        Returns:
            tk.LabelFrame: Configured frame
        """
        if theme is None:
            theme = Theme()
        
        frame = tk.LabelFrame(
            parent,
            text=text,
            font=Typography.h3(),
            bg=theme.bg_secondary,
            fg=theme.text,
            padx=Spacing.PADDING_LG,
            pady=Spacing.PADDING_LG,
            relief=tk.FLAT,
            borderwidth=2,
            highlightthickness=0
        )
        
        return frame
    
    @staticmethod
    def create_card(parent, theme=None):
        """
        Create a card-style frame.
        
        Args:
            parent: Parent widget
            theme: Theme object
        
        Returns:
            tk.Frame: Card frame
        """
        if theme is None:
            theme = Theme()
        
        card = tk.Frame(
            parent,
            bg=theme.bg_secondary,
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=theme.border,
            highlightthickness=1
        )
        
        return card
    
    @staticmethod
    def create_metric_card(parent, title, value, theme=None):
        """
        Create a metric display card.
        
        Args:
            parent: Parent widget
            title: Metric title
            value: Metric value
            theme: Theme object
        
        Returns:
            tk.Frame: Metric card
        """
        if theme is None:
            theme = Theme()
        
        card = UIComponents.create_card(parent, theme)
        card.config(padx=Spacing.PADDING_LG, pady=Spacing.PADDING_MD)
        
        # Title
        title_label = tk.Label(
            card,
            text=title,
            font=Typography.small(),
            bg=theme.bg_secondary,
            fg=theme.text_secondary
        )
        title_label.pack()
        
        # Value
        value_label = tk.Label(
            card,
            text=str(value),
            font=Typography.h2(),
            bg=theme.bg_secondary,
            fg=theme.text
        )
        value_label.pack()
        
        return card


# ============================================================================
# GRADIENT UTILITIES
# ============================================================================

class GradientUtils:
    """Utilities for creating gradient effects (simulated for Tkinter)."""
    
    @staticmethod
    def create_gradient_frame(parent, color1, color2, height=100):
        """
        Create a frame with gradient effect (simulated with multiple frames).
        
        Args:
            parent: Parent widget
            color1: Start color
            color2: End color
            height: Frame height
        
        Returns:
            tk.Frame: Container frame with gradient
        """
        container = tk.Frame(parent, height=height)
        container.pack_propagate(False)
        
        # For simplicity, use solid color (true gradients require Canvas)
        # In Phase 1C we'll enhance this with actual gradients
        container.config(bg=color1)
        
        return container


# ============================================================================
# ANIMATION HELPERS
# ============================================================================

class AnimationHelper:
    """Helper functions for smooth animations."""
    
    @staticmethod
    def fade_in(widget, duration=300, steps=10):
        """
        Fade in a widget (placeholder for Phase 1C).
        
        Args:
            widget: Widget to animate
            duration: Animation duration in ms
            steps: Number of animation steps
        """
        # Placeholder - will be implemented in Phase 1C
        widget.update_idletasks()
    
    @staticmethod
    def slide_in(widget, direction="left", duration=300):
        """
        Slide in a widget (placeholder for Phase 1C).
        
        Args:
            widget: Widget to animate
            direction: Slide direction (left/right/up/down)
            duration: Animation duration in ms
        """
        # Placeholder - will be implemented in Phase 1C
        widget.update_idletasks()


# ============================================================================
# GLOBAL THEME INSTANCE
# ============================================================================

# Create a global theme instance that can be imported
current_theme = Theme(mode="light")


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def apply_theme_to_window(window, theme=None):
    """
    Apply theme colors to a window.
    
    Args:
        window: Tkinter window
        theme: Theme object (uses global if None)
    """
    if theme is None:
        theme = current_theme
    
    window.config(bg=theme.bg)


def get_protocol_color(protocol_name):
    """
    Get the color associated with a protocol.
    
    Args:
        protocol_name: Name of the protocol
    
    Returns:
        str: Hex color code
    """
    protocol_colors = {
        "Stop-and-Wait": Colors.PROTOCOL_SW,
        "Go-Back-N": Colors.PROTOCOL_GBN,
        "Selective Repeat": Colors.PROTOCOL_SR,
    }
    return protocol_colors.get(protocol_name, Colors.PRIMARY)
