"""
Network Protocol Simulator - Main GUI Application (Enterprise Edition)
Author: Abdur Rehman
Date: February 2026

Enhanced GUI with modern design system, dark/light theme, and advanced features.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import queue
from collections import deque
import sys
import io
from contextlib import redirect_stdout
import time

from network_channel import NetworkChannel
from stop_and_wait import StopAndWaitSender
from go_back_n import GoBackNSender
from selective_repeat import SelectiveRepeatSender
from design_system import (
    Colors, Typography, Theme, Spacing,
    UIComponents, current_theme, get_protocol_color
)


class PacketVisualizer:
    """Canvas-based visualization for packet flow."""

    def __init__(self, parent, theme: Theme):
        self.parent = parent
        self.theme = theme
        self.frame = tk.Frame(parent, bg=theme.bg_secondary, highlightbackground=theme.border, highlightthickness=1)
        self.frame.pack(fill='x', pady=(0, Spacing.PADDING_SM))

        title = tk.Label(
            self.frame,
            text="Live Packet Flow",
            font=Typography.h2(),
            bg=theme.bg_secondary,
            fg=theme.text
        )
        title.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(Spacing.PADDING_MD, Spacing.PADDING_SM))
        self.subtitle = tk.Label(
            self.frame,
            text="Mode: Stop-and-Wait",
            font=Typography.small(),
            bg=theme.bg_secondary,
            fg=theme.text_secondary
        )
        self.subtitle.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_SM))

        self.canvas = tk.Canvas(
            self.frame,
            height=200,
            bg=theme.bg_secondary,
            highlightthickness=0
        )
        self.canvas.pack(fill='x', padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_MD))
        self.canvas.bind("<Configure>", lambda _e: self.draw_static())

        self.sender_box = None
        self.receiver_box = None
        self.in_flight = {}
        self.lane_index = 0
        self.paused = False
        self.pending_steps = []
        self.max_in_flight = 1
        self.data_in_flight = 0
        self.event_backlog = deque()
        self.base_steps = 40
        self.base_delay_ms = 80
        self.speed_multiplier = 1.0
        self.draw_static()

    def apply_theme(self, theme: Theme):
        self.theme = theme
        self.frame.configure(bg=theme.bg_secondary, highlightbackground=theme.border)
        self.canvas.configure(bg=theme.bg_secondary)
        self.subtitle.configure(bg=theme.bg_secondary, fg=theme.text_secondary)
        self.draw_static()

    def draw_static(self):
        self.canvas.delete("static")
        width = max(self.canvas.winfo_width(), 600)
        height = 200
        self.canvas.config(scrollregion=(0, 0, width, height))

        sender_x = 80
        receiver_x = width - 80
        y = height // 2

        # Link line
        self.canvas.create_line(sender_x + 60, y, receiver_x - 60, y, fill=self.theme.border, width=3, tags="static")

        # Sender box
        self.sender_box = self.canvas.create_rectangle(
            sender_x - 50, y - 35, sender_x + 50, y + 35,
            fill=self.theme.bg, outline=self.theme.border, width=2, tags="static"
        )
        self.canvas.create_text(sender_x, y, text="Sender", fill=self.theme.text, font=Typography.body_bold(), tags="static")

        # Receiver box
        self.receiver_box = self.canvas.create_rectangle(
            receiver_x - 50, y - 35, receiver_x + 50, y + 35,
            fill=self.theme.bg, outline=self.theme.border, width=2, tags="static"
        )
        self.canvas.create_text(receiver_x, y, text="Receiver", fill=self.theme.text, font=Typography.body_bold(), tags="static")

        # Direction labels
        self.canvas.create_text(width // 2, y - 35, text="DATA", fill=self.theme.text_secondary, font=Typography.small(), tags="static")
        self.canvas.create_text(width // 2, y + 35, text="ACK", fill=self.theme.text_secondary, font=Typography.small(), tags="static")

    def set_context(self, protocol, window_size=None):
        if protocol == "Go-Back-N":
            context = f"Mode: Go-Back-N | Window Size: {window_size}"
            self.max_in_flight = max(1, int(window_size))
        elif protocol == "Selective Repeat":
            context = f"Mode: Selective Repeat | Window Size: {window_size}"
            self.max_in_flight = max(1, int(window_size))
        elif protocol == "Compare All":
            context = "Mode: Compare All"
            self.max_in_flight = 3
        else:
            context = "Mode: Stop-and-Wait"
            self.max_in_flight = 1
        self.subtitle.config(text=context)
        self.data_in_flight = 0
        self.event_backlog.clear()

    def set_speed(self, speed_multiplier: float):
        try:
            self.speed_multiplier = max(0.3, min(2.0, float(speed_multiplier)))
        except (TypeError, ValueError):
            self.speed_multiplier = 1.0

    def event_key(self, packet):
        if packet.is_ack:
            return f"ACK-{packet.ack_num}-{packet.timestamp}"
        return f"PKT-{packet.seq_num}-{packet.timestamp}"

    def handle_event(self, event):
        packet = event.get("packet")
        event_type = event.get("type")
        key = self.event_key(packet)

        if event_type == "send":
            if not packet.is_ack and self.data_in_flight >= self.max_in_flight:
                self.event_backlog.append(event)
                return
            if not packet.is_ack:
                self.data_in_flight += 1
            self.spawn_packet(key, packet)
            return

        if event_type == "deliver":
            self.animate_to_target(key, packet, success=True)
            return

        if event_type == "loss":
            self.animate_to_target(key, packet, success=False)

    def spawn_packet(self, key, packet):
        width = max(self.canvas.winfo_width(), 600)
        y_data = 90
        y_ack = 130
        start_x = 140 if not packet.is_ack else width - 140
        y = y_ack if packet.is_ack else y_data

        color = Colors.ACCENT if not packet.is_ack else Colors.SUCCESS
        dot = self.canvas.create_oval(start_x - 6, y - 6, start_x + 6, y + 6, fill=color, outline="")
        label_text = str(packet)
        if len(label_text) > 12:
            label_text = label_text[:12] + "..."
        label = self.canvas.create_text(start_x, y - 14, text=label_text, fill=self.theme.text_secondary, font=Typography.small())
        self.in_flight[key] = (dot, label)

    def animate_to_target(self, key, packet, success=True):
        width = max(self.canvas.winfo_width(), 600)
        y_data = 90
        y_ack = 130
        start_x = 140 if not packet.is_ack else width - 140
        end_x = width - 140 if not packet.is_ack else 140
        y = y_ack if packet.is_ack else y_data

        if key not in self.in_flight:
            self.spawn_packet(key, packet)

        dot, label = self.in_flight.get(key)
        target_x = end_x if success else width // 2
        steps = max(10, int(self.base_steps / self.speed_multiplier))
        dx = (target_x - start_x) / steps
        delay_ms = max(20, int(self.base_delay_ms / self.speed_multiplier))

        def step(i=0):
            if self.paused:
                self.pending_steps.append(lambda: step(i))
                return
            if i >= steps:
                if not success:
                    self.canvas.itemconfig(dot, fill=Colors.ERROR)
                self.canvas.delete(dot)
                self.canvas.delete(label)
                self.in_flight.pop(key, None)
                if not packet.is_ack:
                    self.data_in_flight = max(0, self.data_in_flight - 1)
                    if self.event_backlog:
                        self.handle_event(self.event_backlog.popleft())
                return
            self.canvas.move(dot, dx, 0)
            self.canvas.move(label, dx, 0)
            self.canvas.after(delay_ms, lambda: step(i + 1))

        step()

    def toggle_pause(self):
        self.paused = not self.paused
        if not self.paused:
            pending = self.pending_steps[:]
            self.pending_steps.clear()
            for fn in pending:
                fn()


class NetworkProtocolSimulatorGUI:
    """Enhanced GUI application with modern design system."""

    def __init__(self, root):
        """Initialize the enhanced GUI application."""
        self.root = root
        self.root.title("Network Protocol Simulator - Enterprise Edition")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Initialize theme
        self.theme = Theme(mode="light")
        self.root.configure(bg=self.theme.bg)
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        
        # Protocol results storage
        self.protocol_results = {}
        self.is_running = False
        
        # Tutorial mode
        self.tutorial_mode = False
        self.tutorial_step = 0

        # UI references for theme updates
        self.entry_widgets = []
        self.label_widgets = []
        self.secondary_labels = []
        self.card_frames = []
        self.section_titles = []
        self.event_queue = queue.SimpleQueue()
        self.anim_speed_var = tk.DoubleVar(value=0.7)
        
        # Create UI
        self.setup_backdrop()
        self.create_modern_header()
        self.create_main_area()
        self.create_control_panel()
        self.create_visualization_panel()
        self.create_output_panel()
        self.create_output_window()
        self.create_metrics_dashboard()
        self.create_comparison_panel()
        self.create_status_bar()
        
        # Apply initial theme
        self.apply_theme()
        self.staggered_reveal()
        self.process_event_queue()

    def setup_backdrop(self):
        """Create canvas backdrop with subtle gradient and shapes."""
        self.backdrop = tk.Canvas(self.root, highlightthickness=0, bd=0)
        self.backdrop.pack(fill='both', expand=True)

        self.app_frame = tk.Frame(self.backdrop, bg=self.theme.bg)
        self.backdrop_window = self.backdrop.create_window((0, 0), window=self.app_frame, anchor="nw")

        self.root.bind("<Configure>", self.on_resize)

    def on_resize(self, event):
        """Handle window resize to redraw the backdrop."""
        if event.widget is not self.root:
            return
        self.backdrop.config(width=event.width, height=event.height)
        self.backdrop.itemconfigure(self.backdrop_window, width=event.width, height=event.height)
        self.draw_backdrop(event.width, event.height)

    def draw_backdrop(self, width, height):
        """Draw a soft gradient and accent shapes on the canvas."""
        self.backdrop.delete("bg")
        if width <= 1 or height <= 1:
            return

        start = self.theme.bg
        end = self.theme.bg_tertiary
        steps = 36
        for i in range(steps):
            ratio = i / max(steps - 1, 1)
            color = self.interpolate_color(start, end, ratio)
            y0 = int(height * (i / steps))
            y1 = int(height * ((i + 1) / steps))
            self.backdrop.create_rectangle(0, y0, width, y1, fill=color, outline="", tags="bg")

        # Accent shapes
        accent = self.theme.bg_secondary
        self.backdrop.create_oval(
            int(width * 0.75), int(height * -0.1),
            int(width * 1.15), int(height * 0.45),
            fill=accent, outline="", stipple="gray25", tags="bg"
        )
        self.backdrop.create_oval(
            int(width * -0.2), int(height * 0.55),
            int(width * 0.35), int(height * 1.1),
            fill=accent, outline="", stipple="gray25", tags="bg"
        )

    def interpolate_color(self, color1, color2, ratio):
        """Interpolate between two hex colors."""
        color1 = color1.lstrip("#")
        color2 = color2.lstrip("#")
        c1 = tuple(int(color1[i:i + 2], 16) for i in (0, 2, 4))
        c2 = tuple(int(color2[i:i + 2], 16) for i in (0, 2, 4))
        blended = tuple(int(c1[i] + (c2[i] - c1[i]) * ratio) for i in range(3))
        return "#{:02x}{:02x}{:02x}".format(*blended)

    def create_modern_header(self):
        """Create modern header with clear hierarchy."""
        self.header_frame = tk.Frame(self.app_frame, bg=self.theme.bg)
        self.header_frame.pack(fill='x', padx=Spacing.PADDING_LG, pady=(Spacing.PADDING_LG, Spacing.PADDING_SM))

        self.header_card = tk.Frame(
            self.header_frame,
            bg=self.theme.bg_secondary,
            highlightbackground=self.theme.border,
            highlightthickness=1
        )
        self.header_card.pack(fill='x')
        self.card_frames.append(self.header_card)

        header_inner = tk.Frame(self.header_card, bg=self.theme.bg_secondary)
        header_inner.pack(fill='x', padx=Spacing.PADDING_LG, pady=Spacing.PADDING_LG)

        title_row = tk.Frame(header_inner, bg=self.theme.bg_secondary)
        title_row.pack(fill='x')

        self.header_title = tk.Label(
            title_row,
            text="Network Protocol Simulator",
            font=Typography.hero(),
            fg=self.theme.text,
            bg=self.theme.bg_secondary
        )
        self.header_title.pack(side='left')
        self.section_titles.append(self.header_title)

        self.header_subtitle = tk.Label(
            header_inner,
            text="Enterprise Edition  |  Stop-and-Wait  |  Go-Back-N  |  Selective Repeat",
            font=Typography.body(),
            fg=self.theme.text_secondary,
            bg=self.theme.bg_secondary
        )
        self.header_subtitle.pack(anchor='w', pady=(Spacing.PADDING_SM, 0))
        self.secondary_labels.append(self.header_subtitle)

    def create_main_area(self):
        """Create main two-column layout container."""
        self.main_area = tk.Frame(self.app_frame, bg=self.theme.bg)
        self.main_area.pack(fill='both', expand=True, padx=Spacing.PADDING_LG, pady=Spacing.PADDING_SM)

        self.main_area.grid_columnconfigure(0, weight=0)
        self.main_area.grid_columnconfigure(1, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)

        self.right_panel = tk.Frame(self.main_area, bg=self.theme.bg)
        self.right_panel.grid(row=0, column=1, sticky="nsew")

    def create_control_panel(self):
        """Create enhanced control panel."""
        self.control_panel = tk.Frame(
            self.main_area,
            bg=self.theme.bg_secondary,
            highlightbackground=self.theme.border,
            highlightthickness=1
        )
        self.control_panel.grid(row=0, column=0, sticky="n", padx=(0, Spacing.PADDING_LG))
        self.card_frames.append(self.control_panel)

        self.control_title = tk.Label(
            self.control_panel,
            text="Simulation Parameters",
            font=Typography.h2(),
            bg=self.theme.bg_secondary,
            fg=self.theme.text
        )
        self.control_title.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(Spacing.PADDING_MD, Spacing.PADDING_SM))
        self.section_titles.append(self.control_title)

        form = tk.Frame(self.control_panel, bg=self.theme.bg_secondary)
        form.pack(fill='x', padx=Spacing.PADDING_MD, pady=Spacing.PADDING_SM)
        form.grid_columnconfigure(1, weight=1)

        def add_row(row, label_text, widget):
            label = tk.Label(
                form,
                text=label_text,
                bg=self.theme.bg_secondary,
                fg=self.theme.text,
                font=Typography.body()
            )
            label.grid(row=row, column=0, sticky='w', pady=Spacing.PADDING_XS, padx=(0, Spacing.PADDING_SM))
            self.label_widgets.append(label)
            widget.grid(row=row, column=1, sticky='ew', pady=Spacing.PADDING_XS)

        self.protocol_var = tk.StringVar(value="Stop-and-Wait")
        self.protocol_combo = ttk.Combobox(
            form,
            textvariable=self.protocol_var,
            values=["Stop-and-Wait", "Go-Back-N", "Selective Repeat", "Compare All"],
            state='readonly',
            width=22,
            font=Typography.body(),
            style="Custom.TCombobox"
        )
        add_row(0, "Protocol", self.protocol_combo)

        self.num_packets_var = tk.StringVar(value="10")
        packets_entry = tk.Entry(
            form,
            textvariable=self.num_packets_var,
            font=Typography.body(),
            relief=tk.FLAT,
            highlightthickness=1
        )
        self.entry_widgets.append(packets_entry)
        add_row(1, "Packets", packets_entry)

        self.loss_prob_var = tk.StringVar(value="0.20")
        loss_entry = tk.Entry(
            form,
            textvariable=self.loss_prob_var,
            font=Typography.body(),
            relief=tk.FLAT,
            highlightthickness=1
        )
        self.entry_widgets.append(loss_entry)
        add_row(2, "Loss Probability", loss_entry)

        self.window_size_var = tk.StringVar(value="4")
        window_entry = tk.Entry(
            form,
            textvariable=self.window_size_var,
            font=Typography.body(),
            relief=tk.FLAT,
            highlightthickness=1
        )
        self.entry_widgets.append(window_entry)
        add_row(3, "Window Size", window_entry)

        self.timeout_var = tk.StringVar(value="1.0")
        timeout_entry = tk.Entry(
            form,
            textvariable=self.timeout_var,
            font=Typography.body(),
            relief=tk.FLAT,
            highlightthickness=1
        )
        self.entry_widgets.append(timeout_entry)
        add_row(4, "Timeout (s)", timeout_entry)

        speed_label = tk.Label(
            form,
            text="Animation Speed",
            bg=self.theme.bg_secondary,
            fg=self.theme.text,
            font=Typography.body()
        )
        speed_label.grid(row=5, column=0, sticky='w', pady=Spacing.PADDING_XS, padx=(0, Spacing.PADDING_SM))
        self.label_widgets.append(speed_label)

        speed_scale = tk.Scale(
            form,
            from_=0.3,
            to=1.5,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.anim_speed_var,
            command=lambda _v: self.update_anim_speed(),
            bg=self.theme.bg_secondary,
            fg=self.theme.text,
            highlightthickness=0,
            relief=tk.FLAT
        )
        speed_scale.grid(row=5, column=1, sticky='ew', pady=Spacing.PADDING_XS)


        hint = tk.Label(
            self.control_panel,
            text="Tip: Choose Compare All for side-by-side metrics.",
            font=Typography.small(),
            bg=self.theme.bg_secondary,
            fg=self.theme.text_secondary
        )
        hint.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_SM))
        self.secondary_labels.append(hint)

        button_frame = tk.Frame(self.control_panel, bg=self.theme.bg_secondary)
        button_frame.pack(fill='x', padx=Spacing.PADDING_MD, pady=Spacing.PADDING_MD)

        self.run_button = UIComponents.create_button(
            button_frame,
            text="Run Simulation",
            command=self.run_simulation,
            style="success",
            theme=self.theme
        )
        self.run_button.pack(fill='x', pady=(0, Spacing.PADDING_SM))

        clear_btn = UIComponents.create_button(
            button_frame,
            text="Clear Output",
            command=self.clear_output,
            style="secondary",
            theme=self.theme
        )
        clear_btn.pack(fill='x', pady=(0, Spacing.PADDING_SM))

        export_btn = UIComponents.create_button(
            button_frame,
            text="Export Results",
            command=self.export_results,
            style="primary",
            theme=self.theme
        )
        export_btn.pack(fill='x', pady=(0, Spacing.PADDING_SM))

        presets_btn = UIComponents.create_button(
            button_frame,
            text="Load Preset",
            command=self.show_presets,
            style="warning",
            theme=self.theme
        )
        presets_btn.pack(fill='x')

        output_btn = UIComponents.create_button(
            button_frame,
            text="Open Output Window",
            command=self.show_output_window,
            style="primary",
            theme=self.theme
        )
        output_btn.pack(fill='x', pady=(Spacing.PADDING_SM, 0))

        pause_btn = UIComponents.create_button(
            button_frame,
            text="Pause / Resume Animation",
            command=self.toggle_animation_pause,
            style="secondary",
            theme=self.theme
        )
        pause_btn.pack(fill='x', pady=(Spacing.PADDING_SM, 0))

    def create_output_panel(self):
        """Create enhanced output panel."""
        self.output_frame = tk.Frame(
            self.right_panel,
            bg=self.theme.bg_secondary,
            highlightbackground=self.theme.border,
            highlightthickness=1
        )
        self.output_frame.pack(fill='both', expand=True)
        self.card_frames.append(self.output_frame)

        self.output_title = tk.Label(
            self.output_frame,
            text="Simulation Output",
            font=Typography.h2(),
            bg=self.theme.bg_secondary,
            fg=self.theme.text
        )
        self.output_title.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(Spacing.PADDING_MD, Spacing.PADDING_SM))
        self.section_titles.append(self.output_title)

        self.output_text = scrolledtext.ScrolledText(
            self.output_frame,
            wrap=tk.WORD,
            font=Typography.mono(),
            bg="#11171A",
            fg="#F4F1EA",
            insertbackground="#F4F1EA",
            relief=tk.FLAT,
            padx=Spacing.PADDING_MD,
            pady=Spacing.PADDING_MD
        )
        self.output_text.pack(fill='both', expand=True, padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_MD))

    def create_visualization_panel(self):
        """Create packet flow visualization panel."""
        self.visualizer = PacketVisualizer(self.right_panel, self.theme)
        self.visualizer.set_speed(self.anim_speed_var.get())

    def create_output_window(self):
        """Create a separate large output window."""
        self.output_window = tk.Toplevel(self.root)
        self.output_window.title("Simulation Output - Large View")
        self.output_window.configure(bg=self.theme.bg)
        try:
            self.output_window.state("normal")
        except tk.TclError:
            pass
        self.output_window.geometry("1000x700+60+60")
        self.output_window.withdraw()

        header = tk.Frame(self.output_window, bg=self.theme.bg_secondary, highlightbackground=self.theme.border, highlightthickness=1)
        header.pack(fill='x', padx=Spacing.PADDING_LG, pady=Spacing.PADDING_LG)

        title = tk.Label(
            header,
            text="Simulation Output",
            font=Typography.h1(),
            bg=self.theme.bg_secondary,
            fg=self.theme.text
        )
        title.pack(anchor='w', padx=Spacing.PADDING_MD, pady=Spacing.PADDING_SM)

        self.output_window_text = scrolledtext.ScrolledText(
            self.output_window,
            wrap=tk.WORD,
            font=Typography.get_font(Typography.SIZE_BODY + 2),
            bg="#11171A",
            fg="#F4F1EA",
            insertbackground="#F4F1EA",
            relief=tk.FLAT,
            padx=Spacing.PADDING_MD,
            pady=Spacing.PADDING_MD
        )
        self.output_window_text.pack(fill='both', expand=True, padx=Spacing.PADDING_LG, pady=(0, Spacing.PADDING_LG))

        def on_close():
            self.output_window.withdraw()

        self.output_window.protocol("WM_DELETE_WINDOW", on_close)

    def create_metrics_dashboard(self):
        """Create real-time metrics dashboard."""
        self.metrics_frame = tk.Frame(self.right_panel, bg=self.theme.bg)
        self.metrics_frame.pack(fill='x', pady=Spacing.PADDING_SM)
        self.metrics_frame.pack_forget()

        self.metrics_title = tk.Label(
            self.metrics_frame,
            text="Live Metrics",
            font=Typography.h2(),
            bg=self.theme.bg,
            fg=self.theme.text
        )
        self.metrics_title.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(Spacing.PADDING_MD, Spacing.PADDING_SM))
        self.section_titles.append(self.metrics_title)

        self.metrics_container = tk.Frame(self.metrics_frame, bg=self.theme.bg)
        self.metrics_container.pack(fill='x', padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_MD))

    def create_comparison_panel(self):
        """Create comparison panel for graphs."""
        self.comparison_frame = tk.Frame(
            self.right_panel,
            bg=self.theme.bg_secondary,
            highlightbackground=self.theme.border,
            highlightthickness=1
        )
        self.comparison_frame.pack(fill='both', expand=True, pady=Spacing.PADDING_SM)
        self.comparison_frame.pack_forget()

    def create_status_bar(self):
        """Create status bar at bottom."""
        self.status_frame = tk.Frame(self.app_frame, bg=Colors.PRIMARY, height=32)
        self.status_frame.pack(side='bottom', fill='x')
        self.status_frame.pack_propagate(False)

        self.status_label = tk.Label(
            self.status_frame,
            text="Ready",
            font=Typography.small(),
            bg=Colors.PRIMARY,
            fg='white',
            anchor='w'
        )
        self.status_label.pack(side='left', padx=Spacing.PADDING_MD)

    def apply_theme(self):
        """Apply current theme to all widgets."""
        self.root.configure(bg=self.theme.bg)
        self.app_frame.configure(bg=self.theme.bg)
        self.main_area.configure(bg=self.theme.bg)
        self.right_panel.configure(bg=self.theme.bg)

        self.header_frame.configure(bg=self.theme.bg)
        self.header_card.configure(bg=self.theme.bg_secondary, highlightbackground=self.theme.border)
        self.header_title.configure(bg=self.theme.bg_secondary, fg=self.theme.text)
        self.header_subtitle.configure(bg=self.theme.bg_secondary, fg=self.theme.text_secondary)

        self.control_panel.configure(bg=self.theme.bg_secondary, highlightbackground=self.theme.border)
        self.control_title.configure(bg=self.theme.bg_secondary, fg=self.theme.text)
        self.output_frame.configure(bg=self.theme.bg_secondary, highlightbackground=self.theme.border)
        self.output_title.configure(bg=self.theme.bg_secondary, fg=self.theme.text)
        if hasattr(self, "visualizer"):
            self.visualizer.apply_theme(self.theme)
        if hasattr(self, "output_window"):
            self.output_window.configure(bg=self.theme.bg)
            if hasattr(self, "output_window_text"):
                self.output_window_text.configure(
                    bg="#11171A",
                    fg="#F4F1EA",
                    insertbackground="#F4F1EA"
                )

        self.metrics_frame.configure(bg=self.theme.bg)
        self.metrics_title.configure(bg=self.theme.bg, fg=self.theme.text)
        self.metrics_container.configure(bg=self.theme.bg)

        self.comparison_frame.configure(bg=self.theme.bg_secondary, highlightbackground=self.theme.border)

        for label in self.label_widgets:
            label.configure(bg=self.theme.bg_secondary, fg=self.theme.text)

        for label in self.secondary_labels:
            label.configure(bg=self.theme.bg_secondary, fg=self.theme.text_secondary)

        for entry in self.entry_widgets:
            entry.configure(
                bg=self.theme.bg_secondary,
                fg=self.theme.text,
                insertbackground=self.theme.text,
                highlightbackground=self.theme.border,
                highlightcolor=self.theme.border
            )

        console_bg = "#11171A" if self.theme.mode == "light" else "#0E1316"
        console_fg = "#F4F1EA"
        self.output_text.configure(bg=console_bg, fg=console_fg, insertbackground=console_fg)

        self.style.configure(
            "Custom.TCombobox",
            fieldbackground=self.theme.bg_secondary,
            background=self.theme.bg_secondary,
            foreground=self.theme.text,
            selectbackground=self.theme.bg_tertiary,
            selectforeground=self.theme.text,
            arrowcolor=self.theme.text
        )

        self.status_label.config(text=f"Theme: {self.theme.mode.title()} Mode")
        self.draw_backdrop(self.root.winfo_width(), self.root.winfo_height())

    def staggered_reveal(self):
        """Staggered reveal of core panels on first load."""
        try:
            self.control_panel.grid_remove()
            self.output_pack_info = self.output_frame.pack_info()
            self.output_frame.pack_forget()

            self.root.after(80, lambda: self.control_panel.grid())
            self.root.after(160, lambda: self.output_frame.pack(**self.output_pack_info))
        except Exception:
            pass

    def update_metrics(self, stats):
        """Update metrics dashboard with live data."""
        for widget in self.metrics_container.winfo_children():
            widget.destroy()

        metrics = [
            ("Packets Sent", stats.get('packets_sent', 0)),
            ("Retransmissions", stats.get('retransmissions', 0)),
            ("ACKs Received", stats.get('acks_received', 0)),
            ("Timeouts", stats.get('timeouts', 0))
        ]

        for title, value in metrics:
            card = UIComponents.create_metric_card(
                self.metrics_container,
                title,
                value,
                self.theme
            )
            card.pack(side='left', padx=Spacing.PADDING_SM, pady=Spacing.PADDING_SM)

        if not self.metrics_frame.winfo_ismapped():
            self.metrics_frame.pack(fill='x', pady=Spacing.PADDING_SM)

    def clear_output(self):
        """Clear the output text area."""
        self.output_text.delete(1.0, tk.END)
        self.status_label.config(text="Output cleared")

    def log(self, message):
        """Add a message to the output log."""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        if hasattr(self, "output_window_text"):
            self.output_window_text.insert(tk.END, message + "\n")
            self.output_window_text.see(tk.END)
        self.root.update_idletasks()

    def show_output_window(self):
        """Show the large output window."""
        if hasattr(self, "output_window"):
            self.output_window.deiconify()
            self.output_window.attributes("-topmost", False)
            self.root.lift()
            self.root.focus_force()

    def toggle_animation_pause(self):
        """Pause/resume packet animation."""
        if hasattr(self, "visualizer"):
            self.visualizer.toggle_pause()

    def update_anim_speed(self):
        """Update animation speed from UI slider."""
        if hasattr(self, "visualizer"):
            self.visualizer.set_speed(self.anim_speed_var.get())

    def enqueue_event(self, event):
        """Enqueue visualization event from simulation thread."""
        self.event_queue.put(event)

    def process_event_queue(self):
        """Process visualization events on the UI thread."""
        try:
            while True:
                event = self.event_queue.get_nowait()
                if hasattr(self, "visualizer"):
                    self.visualizer.handle_event(event)
        except queue.Empty:
            pass
        self.root.after(50, self.process_event_queue)

    def format_output(self, protocol, num_packets, loss_prob, window_size, timeout, raw_output):
        """Format simulation output into a structured, readable report."""
        from datetime import datetime

        lines = []
        header = f"\U0001F4C8 RUN SUMMARY | {protocol}"
        lines.append("=" * 72)
        lines.append(header)
        lines.append("=" * 72)
        lines.append(f"\U0001F550 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(
            f"\U0001F4E6 Packets: {num_packets} | \U0001F4A2 Loss Prob: {loss_prob:.2f} | "
            f"\U0001F5A7 Window Size: {window_size} | \u23F1 Timeout: {timeout:.2f}s"
        )
        lines.append("-" * 72)
        lines.append("\U0001F4DD EVENT LOG")
        lines.append("-" * 72)

        raw_lines = [line.rstrip() for line in raw_output.splitlines() if line.strip()]
        if raw_lines:
            lines.extend([f"  {line}" for line in raw_lines])
        else:
            lines.append("  (No event output generated.)")

        lines.append("-" * 72)
        lines.append("\U0001F4CA RESULTS")
        lines.append("-" * 72)

        if protocol == "Compare All":
            order = ["Stop-and-Wait", "Go-Back-N", "Selective Repeat"]
            for name in order:
                if name not in self.protocol_results:
                    continue
                lines.append(f"\U0001F9EA {name}:")
                lines.extend(self.format_stats_block(self.protocol_results[name], indent="  "))
                lines.append("")
        else:
            stats = self.protocol_results.get(protocol, {})
            lines.extend(self.format_stats_block(stats))

        lines.append("=" * 72)
        return "\n".join(lines)

    def format_stats_block(self, stats, indent=""):
        """Return a list of formatted stat lines."""
        lines = []
        pairs = [
            ("Packets Sent", stats.get("packets_sent", 0)),
            ("Retransmissions", stats.get("retransmissions", 0)),
            ("ACKs Received", stats.get("acks_received", 0)),
            ("Timeouts", stats.get("timeouts", 0)),
            ("Window Moves", stats.get("window_moves", None)),
            ("Selective Retrans", stats.get("selective_retransmissions", None)),
        ]

        for label, value in pairs:
            if value is None:
                continue
            lines.append(f"{indent}{label:<20}: {value}")

        packets_sent = stats.get("packets_sent", 0)
        acks_received = stats.get("acks_received", 0)
        if packets_sent > 0:
            efficiency = (acks_received / packets_sent) * 100
            lines.append(f"{indent}{'Efficiency (%)':<20}: {efficiency:.2f}")
        else:
            lines.append(f"{indent}{'Efficiency (%)':<20}: 0.00")

        return lines

    def run_simulation(self):
        """Run the selected simulation."""
        if self.is_running:
            messagebox.showwarning("Simulation Running", "A simulation is already in progress!")
            return

        if hasattr(self, "visualizer"):
            self.visualizer.in_flight.clear()
            self.visualizer.draw_static()
            self.visualizer.set_context(self.protocol_var.get(), self.window_size_var.get())
            self.visualizer.set_speed(self.anim_speed_var.get())

        self.run_button.config(state='disabled')
        self.is_running = True
        self.status_label.config(text="Simulation running...")

        thread = threading.Thread(target=self._run_simulation_thread)
        thread.daemon = True
        thread.start()

    def _run_simulation_thread(self):
        """Thread function for running simulation."""
        try:
            protocol = self.protocol_var.get()
            num_packets = int(self.num_packets_var.get())
            loss_prob = float(self.loss_prob_var.get())
            window_size = int(self.window_size_var.get())
            timeout = float(self.timeout_var.get())

            if num_packets < 1 or num_packets > 100:
                raise ValueError("Packets must be between 1 and 100")
            if loss_prob < 0 or loss_prob > 1:
                raise ValueError("Loss probability must be between 0 and 1")
            if window_size < 1 or window_size > 20:
                raise ValueError("Window size must be between 1 and 20")

            data_list = [f"DATA_PACKET_{i:03d}" for i in range(num_packets)]

            if protocol == "Compare All":
                self.protocol_results = {}

            channel = NetworkChannel(loss_probability=loss_prob, min_delay=0.08, max_delay=0.22)
            channel.set_event_hook(self.enqueue_event)

            output_buffer = io.StringIO()

            with redirect_stdout(output_buffer):
                if protocol == "Stop-and-Wait":
                    sender = StopAndWaitSender(channel, timeout=timeout)
                    sender.send_data(data_list)
                    self.protocol_results[protocol] = sender.stats

                elif protocol == "Go-Back-N":
                    sender = GoBackNSender(channel, window_size=window_size, timeout=timeout)
                    sender.send_data(data_list)
                    self.protocol_results[protocol] = sender.stats

                elif protocol == "Selective Repeat":
                    sender = SelectiveRepeatSender(channel, window_size=window_size, timeout=timeout)
                    sender.send_data(data_list)
                    self.protocol_results[protocol] = sender.stats

                elif protocol == "Compare All":
                    self._run_all_protocols(data_list, loss_prob, window_size, timeout)

            raw_output = output_buffer.getvalue()
            self.log(self.format_output(
                protocol,
                num_packets,
                loss_prob,
                window_size,
                timeout,
                raw_output
            ))

            if protocol != "Compare All":
                self.root.after(0, lambda: self.update_metrics(self.protocol_results[protocol]))

            if protocol == "Compare All" and len(self.protocol_results) == 3:
                self.root.after(0, self.show_comparison)

            self.root.after(0, lambda: self.status_label.config(text="Simulation complete"))

        except Exception as e:
            self.log(f"Error: {str(e)}")
            messagebox.showerror("Simulation Error", str(e))
            self.root.after(0, lambda: self.status_label.config(text="Simulation failed"))

        finally:
            self.is_running = False
            self.root.after(0, lambda: self.run_button.config(state='normal'))

    def _run_all_protocols(self, data_list, loss_prob, window_size, timeout):
        """Run all three protocols for comparison."""
        protocols = [
            ("Stop-and-Wait", StopAndWaitSender, {}),
            ("Go-Back-N", GoBackNSender, {"window_size": window_size}),
            ("Selective Repeat", SelectiveRepeatSender, {"window_size": window_size})
        ]

        for protocol_name, protocol_class, extra_params in protocols:
            print("" + "=" * 70)
            print(f"Running {protocol_name}...")
            print("=" * 70)

            channel = NetworkChannel(loss_probability=loss_prob, min_delay=0.08, max_delay=0.22)
            channel.set_event_hook(self.enqueue_event)
            sender = protocol_class(channel, timeout=timeout, **extra_params)
            sender.send_data(data_list)

            self.protocol_results[protocol_name] = sender.stats

    def show_comparison(self):
        """Display comparison graphs."""
        self.comparison_frame.pack(fill='both', expand=True, pady=Spacing.PADDING_SM)

        for widget in self.comparison_frame.winfo_children():
            widget.destroy()

        title = tk.Label(
            self.comparison_frame,
            text="Protocol Comparison",
            font=Typography.h2(),
            bg=self.theme.bg_secondary,
            fg=self.theme.text
        )
        title.pack(anchor='w', padx=Spacing.PADDING_MD, pady=Spacing.PADDING_SM)

        fig, axes = plt.subplots(2, 2, figsize=(12, 6))
        fig.patch.set_facecolor(self.theme.bg_secondary)
        fig.suptitle('Protocol Performance Comparison', fontsize=14, fontweight='bold')

        protocols = list(self.protocol_results.keys())
        colors = [get_protocol_color(p) for p in protocols]

        packets_sent = [self.protocol_results[p]['packets_sent'] for p in protocols]
        axes[0, 0].bar(protocols, packets_sent, color=colors)
        axes[0, 0].set_title('Total Packets Sent')
        axes[0, 0].set_ylabel('Count')
        axes[0, 0].grid(axis='y', alpha=0.3)

        retrans = [self.protocol_results[p]['retransmissions'] for p in protocols]
        axes[0, 1].bar(protocols, retrans, color=colors)
        axes[0, 1].set_title('Retransmissions')
        axes[0, 1].set_ylabel('Count')
        axes[0, 1].grid(axis='y', alpha=0.3)

        acks = [self.protocol_results[p].get('acks_received', 0) for p in protocols]
        axes[1, 0].bar(protocols, acks, color=colors)
        axes[1, 0].set_title('ACKs Received')
        axes[1, 0].set_ylabel('Count')
        axes[1, 0].grid(axis='y', alpha=0.3)

        efficiency = []
        for p in protocols:
            stats = self.protocol_results[p]
            if stats['packets_sent'] > 0:
                eff = (1 - stats['retransmissions'] / stats['packets_sent']) * 100
                efficiency.append(eff)
            else:
                efficiency.append(0)

        axes[1, 1].bar(protocols, efficiency, color=colors)
        axes[1, 1].set_title('Efficiency (%)')
        axes[1, 1].set_ylabel('Percentage')
        axes[1, 1].set_ylim([0, 100])
        axes[1, 1].grid(axis='y', alpha=0.3)

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.comparison_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, padx=Spacing.PADDING_MD, pady=Spacing.PADDING_MD)

    def export_results(self):
        """Export simulation results to CSV."""
        if not self.protocol_results:
            messagebox.showwarning("No Results", "No simulation results to export!")
            return

        try:
            import csv
            from datetime import datetime
            from pathlib import Path

            filename = f"simulation_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            base_dir = Path(__file__).resolve().parent.parent
            export_dir = base_dir / "exports"
            export_dir.mkdir(parents=True, exist_ok=True)
            filepath = export_dir / filename

            with filepath.open('w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Protocol', 'Packets Sent', 'Retransmissions', 'ACKs Received', 'Efficiency (%)'])

                for protocol, stats in self.protocol_results.items():
                    eff = (1 - stats['retransmissions'] / stats['packets_sent']) * 100 if stats['packets_sent'] > 0 else 0
                    writer.writerow([
                        protocol,
                        stats['packets_sent'],
                        stats['retransmissions'],
                        stats.get('acks_received', 0),
                        f"{eff:.2f}"
                    ])

            messagebox.showinfo("Success", f"Results exported to:\n{filepath}")
            self.status_label.config(text=f"Exported to {filename}")

        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")

    def show_presets(self):
        """Show preset scenarios dialog."""
        presets_window = tk.Toplevel(self.root)
        presets_window.title("Load Preset Scenario")
        presets_window.geometry("560x520")
        presets_window.configure(bg=self.theme.bg)

        title = tk.Label(
            presets_window,
            text="Preset Scenarios",
            font=Typography.h2(),
            bg=self.theme.bg,
            fg=self.theme.text
        )
        title.pack(pady=(Spacing.PADDING_MD, 0))

        usage = (
            "Usage: One click applies a realistic network profile to all parameters.\n"
            "Benefit: Lets you demonstrate how protocol behavior changes under real conditions "
            "(WiFi, 4G, Satellite, Ethernet) without manually tuning each field."
        )
        usage_label = tk.Label(
            presets_window,
            text=usage,
            font=Typography.small(),
            bg=self.theme.bg,
            fg=self.theme.text_secondary,
            justify="left",
            wraplength=440
        )
        usage_label.pack(padx=Spacing.PADDING_MD, pady=Spacing.PADDING_SM, anchor='w')

        list_frame = tk.Frame(presets_window, bg=self.theme.bg)
        list_frame.pack(fill='both', expand=True, padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_MD))

        canvas = tk.Canvas(list_frame, bg=self.theme.bg, highlightthickness=0)
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=self.theme.bg)

        scrollable.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        presets = {
            "WiFi Network (Good)": {"packets": 20, "loss": 0.05, "window": 8, "timeout": 0.5},
            "WiFi Network (Poor)": {"packets": 20, "loss": 0.3, "window": 4, "timeout": 1.0},
            "Satellite Link": {"packets": 15, "loss": 0.15, "window": 6, "timeout": 2.0},
            "Mobile 4G": {"packets": 25, "loss": 0.1, "window": 10, "timeout": 0.8},
            "Ethernet LAN": {"packets": 30, "loss": 0.01, "window": 12, "timeout": 0.3},
        }

        for name, params in presets.items():
            frame = tk.Frame(scrollable, bg=self.theme.bg_secondary, relief=tk.RAISED, borderwidth=1)
            frame.pack(fill='x', pady=Spacing.PADDING_SM)

            label = tk.Label(
                frame,
                text=name,
                font=Typography.body_bold(),
                bg=self.theme.bg_secondary,
                fg=self.theme.text
            )
            label.pack(anchor='w', padx=Spacing.PADDING_MD, pady=Spacing.PADDING_SM)

            details = tk.Label(
                frame,
                text=(
                    f"Packets: {params['packets']}, Loss: {params['loss']}, "
                    f"Window: {params['window']}, Timeout: {params['timeout']}s"
                ),
                font=Typography.small(),
                bg=self.theme.bg_secondary,
                fg=self.theme.text_secondary
            )
            details.pack(anchor='w', padx=Spacing.PADDING_MD, pady=(0, Spacing.PADDING_SM))

            btn = tk.Button(
                frame,
                text="Load",
                command=lambda p=params: self.load_preset(p, presets_window),
                bg=Colors.PRIMARY,
                fg='white',
                font=Typography.body(),
                cursor="hand2",
                relief=tk.FLAT
            )
            btn.pack(anchor='e', padx=Spacing.PADDING_MD, pady=Spacing.PADDING_SM)

    def load_preset(self, params, window):
        """Load a preset configuration."""
        self.num_packets_var.set(str(params['packets']))
        self.loss_prob_var.set(str(params['loss']))
        self.window_size_var.set(str(params['window']))
        self.timeout_var.set(str(params['timeout']))
        window.destroy()
        self.status_label.config(text="Preset loaded")
        messagebox.showinfo("Preset Loaded", "Preset configuration has been loaded!")

def main():
    """Main entry point for the enhanced application."""
    root = tk.Tk()
    app = NetworkProtocolSimulatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
