"""
Ultra Professional Forex Trading GUI
Premium design with advanced graphics, gradients, and professional visual elements
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import logging
import sys
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle
import pandas as pd
import numpy as np
# from PIL import Image, ImageDraw, ImageFont  # Optional for future enhancements
# import io

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy
from strategies.moving_average_crossover import MovingAverageCrossover
from strategies.rsi_strategy import RSIStrategy
from strategies.professional_elite_strategy import ProfessionalEliteStrategy
from strategies.ict_advanced_strategy import ICTAdvancedStrategy
from risk_manager import RiskManager
from advanced_trading_engine import AdvancedTradingEngine
from monitoring.dashboard import TradingDashboard
from utils.performance_analytics import PerformanceAnalytics
from backtester import Backtester

class UltraProfessionalTradingGUI:
    """Ultra Professional Trading GUI with premium design"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Forex Trading System Pro v3.0")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#0a0e27')
        
        # Optimize for performance
        self.root.option_add('*tearOff', False)  # Disable tear-off menus for better performance
        
        # Configure update intervals for smooth performance
        self.ui_update_interval = 1000  # 1 second for UI updates
        self.chart_update_interval = 1000  # 1 second for charts
        
        # Premium color scheme
        self.colors = {
            'bg_primary': '#0a0e27',      # Deep navy blue
            'bg_secondary': '#141b2d',    # Dark blue-gray
            'bg_panel': '#1a2332',        # Panel background
            'bg_card': '#1f2937',         # Card background
            'accent_blue': '#3b82f6',     # Bright blue
            'accent_cyan': '#06b6d4',     # Cyan
            'accent_green': '#10b981',    # Success green
            'accent_red': '#ef4444',      # Danger red
            'accent_yellow': '#f59e0b',   # Warning yellow
            'accent_purple': '#8b5cf6',  # Purple
            'text_primary': '#f8fafc',    # White
            'text_secondary': '#cbd5e1',  # Light gray
            'text_muted': '#94a3b8',     # Muted gray
            'border': '#334155',          # Border color
            'gradient_start': '#1e3a8a',  # Gradient start
            'gradient_end': '#3b82f6',    # Gradient end
        }
        
        # Trading components
        self.broker = None
        self.engine = None
        self.dashboard = None
        self.is_running = False
        self.trading_thread = None
        
        # Data storage
        self.equity_history = []
        self.trade_history = []
        self.price_data = {}
        
        # Real-time chart data (optimized for performance)
        self.price_history = {}  # {symbol: [(timestamp, open, high, low, close), ...]}
        self.max_candles = 200  # Limit candles for performance
        self.chart_update_interval = 500  # Update every 500ms for real-time feel
        self.last_chart_update = {}
        
        # Chart update lock to prevent race conditions
        self.chart_lock = threading.Lock()
        
        # Available symbols/pairs
        self.available_symbols = []
        self.common_forex_pairs = [
            'EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'USDCHF', 'NZDUSD',
            'EURGBP', 'EURJPY', 'EURCHF', 'EURAUD', 'EURNZD', 'EURCAD',
            'GBPJPY', 'GBPCHF', 'GBPAUD', 'GBPNZD', 'GBPCAD',
            'AUDJPY', 'AUDNZD', 'AUDCAD', 'AUDCHF',
            'NZDJPY', 'NZDCAD', 'NZDCHF',
            'CADJPY', 'CADCHF',
            'CHFJPY',
            'XAUUSD', 'XAGUSD',  # Gold and Silver
            'XAUAUD', 'XAUEUR', 'XAUGBP',
            'BTCUSD', 'ETHUSD',  # Cryptos (if available)
        ]
        
        # Credentials file path
        self.credentials_file = os.path.join(os.path.dirname(__file__), 'saved_credentials.json')
        
        # Setup
        self.setup_logging()
        self.load_saved_credentials()
        self.create_widgets()
        self.update_display()
        
        # Auto-connect if credentials are saved
        if self.has_saved_credentials():
            self.root.after(500, self.auto_connect)
    
    def setup_logging(self):
        """Setup logging"""
        class GUILogHandler(logging.Handler):
            def __init__(self, text_widget):
                super().__init__()
                self.text_widget = text_widget
            
            def emit(self, record):
                try:
                    msg = self.format(record)
                    if self.text_widget:
                        self.text_widget.after(0, self._append_log, msg)
                except:
                    pass
            
            def _append_log(self, msg):
                try:
                    self.text_widget.config(state='normal')
                    self.text_widget.insert('end', msg + '\n')
                    self.text_widget.see('end')
                    lines = int(self.text_widget.index('end-1c').split('.')[0])
                    if lines > 300:
                        self.text_widget.delete('1.0', f'{lines-300}.0')
                    self.text_widget.config(state='disabled')
                except:
                    pass
        
        self.log_handler = GUILogHandler(None)
        self.log_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logging.getLogger().addHandler(self.log_handler)
        logging.getLogger().setLevel(logging.INFO)
    
    def create_gradient_button(self, parent, text, command, bg_color, fg_color='white', width=None, height=None, **kwargs):
        """Create a gradient-style button with professional sizing"""
        # Allow fg to be passed as fg or fg_color
        fg = kwargs.get('fg', fg_color)
        # Default smaller professional sizes
        default_width = width if width else 12
        default_height = height if height else 1
        font_size = kwargs.get('font_size', 9)
        
        btn = tk.Button(parent, text=text, command=command,
                       bg=bg_color, fg=fg, font=('Segoe UI', font_size, 'bold'),
                       relief='flat', borderwidth=0, cursor='hand2',
                       activebackground=bg_color, activeforeground=fg,
                       padx=12, pady=6, width=default_width, height=default_height)
        return btn
    
    def create_small_button(self, parent, text, command, bg_color, fg_color='white', **kwargs):
        """Create a small compact button"""
        fg = kwargs.get('fg', fg_color)
        btn = tk.Button(parent, text=text, command=command,
                       bg=bg_color, fg=fg, font=('Segoe UI', 8, 'bold'),
                       relief='flat', borderwidth=1, cursor='hand2',
                       activebackground=bg_color, activeforeground=fg,
                       padx=8, pady=3, highlightbackground=self.colors['border'],
                       highlightthickness=1, highlightcolor=bg_color)
        return btn
    
    def create_metric_card(self, parent, title, value, color, icon=''):
        """Create a professional metric card"""
        card = tk.Frame(parent, bg=self.colors['bg_card'], relief='flat', bd=0)
        card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        
        # Title
        title_label = tk.Label(card, text=title, bg=self.colors['bg_card'],
                              fg=self.colors['text_muted'], font=('Segoe UI', 9))
        title_label.pack(anchor='w', padx=15, pady=(15, 5))
        
        # Value with icon
        value_frame = tk.Frame(card, bg=self.colors['bg_card'])
        value_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        if icon:
            icon_label = tk.Label(value_frame, text=icon, bg=self.colors['bg_card'],
                                 fg=color, font=('Segoe UI', 16))
            icon_label.pack(side='left', padx=(0, 10))
        
        value_label = tk.Label(value_frame, text=value, bg=self.colors['bg_card'],
                              fg=color, font=('Segoe UI', 18, 'bold'))
        value_label.pack(side='left')
        
        return card, value_label
    
    def create_widgets(self):
        """Create all GUI widgets with ultra-professional design"""
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_container.pack(fill='both', expand=True)
        
        # Top header bar with gradient effect
        header = tk.Frame(main_container, bg=self.colors['bg_secondary'], height=80)
        header.pack(fill='x', side='top')
        header.pack_propagate(False)
        
        # Logo/Title section
        title_frame = tk.Frame(header, bg=self.colors['bg_secondary'])
        title_frame.pack(side='left', padx=30, pady=20)
        
        main_title = tk.Label(title_frame, text="FOREX TRADING SYSTEM", 
                             bg=self.colors['bg_secondary'], fg=self.colors['accent_cyan'],
                             font=('Segoe UI', 24, 'bold'))
        main_title.pack(anchor='w')
        
        subtitle = tk.Label(title_frame, text="Professional Algorithmic Trading Platform",
                           bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'],
                           font=('Segoe UI', 11))
        subtitle.pack(anchor='w')
        
        # Status indicator in header
        status_frame = tk.Frame(header, bg=self.colors['bg_secondary'])
        status_frame.pack(side='right', padx=30, pady=20)
        
        self.header_status = tk.Label(status_frame, text="● READY", 
                                      bg=self.colors['bg_secondary'], fg=self.colors['accent_green'],
                                      font=('Segoe UI', 12, 'bold'))
        self.header_status.pack()
        
        # Main content area with notebook
        content_frame = tk.Frame(main_container, bg=self.colors['bg_primary'])
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Configure notebook style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background=self.colors['bg_primary'], borderwidth=0)
        style.configure('TNotebook.Tab', background=self.colors['bg_panel'], 
                        foreground=self.colors['text_secondary'], padding=[20, 10],
                        font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab', background=[('selected', self.colors['bg_card'])],
                 foreground=[('selected', self.colors['accent_cyan'])])
        
        self.notebook = ttk.Notebook(content_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_trading_tab()
        self.create_strategy_tab()
        self.create_analytics_tab()
        self.create_backtest_tab()  # Add backtesting tab
        self.create_settings_tab()
        self.create_symbols_tab()  # Add symbols management tab
        
        # Status bar
        self.create_status_bar()
        
        # Menu
        self.create_menu()
    
    def create_dashboard_tab(self):
        """Create premium dashboard tab with scrollable content"""
        dashboard_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(dashboard_frame, text='📊 DASHBOARD')
        
        # Create scrollable container for the entire tab
        main_canvas = tk.Canvas(dashboard_frame, bg=self.colors['bg_primary'], highlightthickness=0)
        main_scrollbar = ttk.Scrollbar(dashboard_frame, orient="vertical", command=main_canvas.yview)
        scrollable_main = tk.Frame(main_canvas, bg=self.colors['bg_primary'])
        
        def configure_scroll_region(event=None):
            main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        
        scrollable_main.bind("<Configure>", configure_scroll_region)
        canvas_window = main_canvas.create_window((0, 0), window=scrollable_main, anchor="nw")
        
        def configure_canvas_width(event):
            canvas_width = event.width
            main_canvas.itemconfig(canvas_window, width=canvas_width)
        
        main_canvas.bind('<Configure>', configure_canvas_width)
        main_canvas.configure(yscrollcommand=main_scrollbar.set)
        
        # Pack canvas and scrollbar
        main_canvas.pack(side='left', fill='both', expand=True)
        main_scrollbar.pack(side='right', fill='y')
        
        # Mouse wheel support for main canvas
        def on_canvas_mousewheel(event):
            widget = event.widget
            # Don't scroll if over a widget that has its own scrolling (Text, Treeview, etc.)
            if not isinstance(widget, (tk.Text, ttk.Treeview, tk.Listbox)):
                main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        scrollable_main.bind("<MouseWheel>", on_canvas_mousewheel)
        
        # Top metrics row
        metrics_container = tk.Frame(scrollable_main, bg=self.colors['bg_primary'])
        metrics_container.pack(fill='x', padx=20, pady=20)
        
        metrics = [
            ('ACCOUNT BALANCE', '$0.00', self.colors['accent_cyan'], '💰'),
            ('EQUITY', '$0.00', self.colors['accent_green'], '📈'),
            ('PROFIT/LOSS', '$0.00', self.colors['accent_green'], '💵'),
            ('OPEN POSITIONS', '0', self.colors['accent_blue'], '📊'),
            ('WIN RATE', '0%', self.colors['accent_purple'], '🎯'),
            ('SHARPE RATIO', '0.00', self.colors['accent_yellow'], '⭐'),
        ]
        
        self.metric_labels = {}
        for i, (title, default, color, icon) in enumerate(metrics):
            card, label = self.create_metric_card(metrics_container, title, default, color, icon)
            card.grid(row=0, column=i, padx=10, pady=5, sticky='nsew')
            key = title.lower().replace(' ', '_').replace('/', '_')
            self.metric_labels[key] = label
        
        metrics_container.columnconfigure(tuple(range(len(metrics))), weight=1, uniform='metrics')
        
        # Bind mouse wheel to metrics container
        metrics_container.bind("<MouseWheel>", on_canvas_mousewheel)
        
        # Middle section - Charts and info
        middle_frame = tk.Frame(scrollable_main, bg=self.colors['bg_primary'])
        middle_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Bind mouse wheel to middle frame
        middle_frame.bind("<MouseWheel>", on_canvas_mousewheel)
        
        # Left - Equity chart with premium styling
        chart_container = tk.Frame(middle_frame, bg=self.colors['bg_card'], relief='flat')
        chart_container.config(highlightbackground=self.colors['border'], highlightthickness=1)
        chart_container.pack(side='left', fill='both', expand=True, padx=10)
        
        chart_header = tk.Frame(chart_container, bg=self.colors['bg_card'])
        chart_header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(chart_header, text="EQUITY CURVE", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 14, 'bold')).pack(side='left')
        
        tk.Label(chart_header, text="Real-time Performance", bg=self.colors['bg_card'],
                fg=self.colors['text_muted'], font=('Segoe UI', 9)).pack(side='right')
        
        # Premium chart
        self.equity_fig = Figure(figsize=(10, 5), facecolor=self.colors['bg_card'], dpi=100)
        self.equity_ax = self.equity_fig.add_subplot(111, facecolor='#0f172a')
        self.equity_ax.tick_params(colors=self.colors['text_secondary'], labelsize=9)
        self.equity_ax.set_xlabel('Time', color=self.colors['text_secondary'], fontsize=10)
        self.equity_ax.set_ylabel('Equity ($)', color=self.colors['text_secondary'], fontsize=10)
        self.equity_ax.grid(True, alpha=0.2, color=self.colors['border'])
        self.equity_ax.spines['bottom'].set_color(self.colors['border'])
        self.equity_ax.spines['top'].set_color(self.colors['border'])
        self.equity_ax.spines['right'].set_color(self.colors['border'])
        self.equity_ax.spines['left'].set_color(self.colors['border'])
        
        self.equity_canvas = FigureCanvasTkAgg(self.equity_fig, chart_container)
        self.equity_canvas.get_tk_widget().pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Right - Account and positions
        right_panel = tk.Frame(middle_frame, bg=self.colors['bg_primary'])
        right_panel.pack(side='right', fill='both', padx=10)
        
        # Account info card
        account_card = tk.Frame(right_panel, bg=self.colors['bg_card'], relief='flat')
        account_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        account_card.pack(fill='x', pady=(0, 10))
        
        account_header = tk.Frame(account_card, bg=self.colors['bg_card'])
        account_header.pack(fill='x', padx=15, pady=15)
        
        tk.Label(account_header, text="ACCOUNT INFORMATION", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        
        self.account_info_text = tk.Text(account_card, height=10, width=35, bg='#0f172a',
                                         fg=self.colors['accent_green'], font=('Consolas', 10),
                                         relief='flat', borderwidth=0, padx=15, pady=15)
        self.account_info_text.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        self.account_info_text.insert('1.0', 'Not connected')
        self.account_info_text.config(state='disabled')
        
        # Positions card
        positions_card = tk.Frame(right_panel, bg=self.colors['bg_card'], relief='flat')
        positions_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        positions_card.pack(fill='both', expand=True)
        
        positions_header = tk.Frame(positions_card, bg=self.colors['bg_card'])
        positions_header.pack(fill='x', padx=15, pady=15)
        
        tk.Label(positions_header, text="OPEN POSITIONS", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        
        # Premium treeview for positions
        tree_frame = tk.Frame(positions_card, bg=self.colors['bg_card'])
        tree_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Configure treeview style
        style = ttk.Style()
        style.configure("Custom.Treeview", background='#0f172a', foreground=self.colors['text_primary'],
                       fieldbackground='#0f172a', borderwidth=0)
        style.configure("Custom.Treeview.Heading", background=self.colors['bg_panel'],
                       foreground=self.colors['accent_cyan'], font=('Segoe UI', 9, 'bold'))
        
        pos_tree = ttk.Treeview(tree_frame, columns=('Symbol', 'Type', 'Volume', 'Profit'),
                               show='tree headings', height=8, style="Custom.Treeview")
        pos_tree.heading('#0', text='Ticket')
        pos_tree.heading('Symbol', text='Symbol')
        pos_tree.heading('Type', text='Type')
        pos_tree.heading('Volume', text='Volume')
        pos_tree.heading('Profit', text='P&L')
        pos_tree.column('#0', width=80, anchor='center')
        pos_tree.column('Symbol', width=100, anchor='center')
        pos_tree.column('Type', width=80, anchor='center')
        pos_tree.column('Volume', width=100, anchor='center')
        pos_tree.column('Profit', width=120, anchor='center')
        pos_tree.pack(fill='both', expand=True)
        self.positions_tree = pos_tree
        
        # Bottom - Logs
        logs_card = tk.Frame(scrollable_main, bg=self.colors['bg_card'], relief='flat')
        logs_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        logs_card.pack(fill='both', expand=True, padx=20, pady=10)
        
        logs_header = tk.Frame(logs_card, bg=self.colors['bg_card'])
        logs_header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(logs_header, text="TRADING LOGS", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 12, 'bold')).pack(side='left')
        
        self.log_text = scrolledtext.ScrolledText(logs_card, height=8, bg='#0f172a',
                                                  fg=self.colors['accent_green'], font=('Consolas', 9),
                                                  relief='flat', borderwidth=0)
        self.log_text.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        self.log_handler.text_widget = self.log_text
    
    def create_trading_tab(self):
        """Create premium trading tab with scrollable professional layout"""
        trading_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(trading_frame, text='🎯 TRADING')
        
        # Create scrollable container
        canvas = tk.Canvas(trading_frame, bg=self.colors['bg_primary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(trading_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_primary'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Main container with grid layout
        main_container = tk.Frame(scrollable_frame, bg=self.colors['bg_primary'])
        main_container.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Top row: Connection and Status
        top_row = tk.Frame(main_container, bg=self.colors['bg_primary'])
        top_row.pack(fill='x', pady=(0, 10))
        
        # Connection card (compact)
        conn_card = tk.Frame(top_row, bg=self.colors['bg_card'], relief='flat')
        conn_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        conn_card.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        conn_header = tk.Frame(conn_card, bg=self.colors['bg_card'])
        conn_header.pack(fill='x', padx=12, pady=8)
        
        tk.Label(conn_header, text="MT5 CONNECTION", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        
        conn_content = tk.Frame(conn_card, bg=self.colors['bg_card'])
        conn_content.pack(fill='x', padx=12, pady=8)
        
        fields = [
            ('Login:', 'login_var'),
            ('Password:', 'password_var'),
            ('Server:', 'server_var')
        ]
        
        self.connection_vars = {}
        for i, (label, var_name) in enumerate(fields):
            row_frame = tk.Frame(conn_content, bg=self.colors['bg_card'])
            row_frame.pack(fill='x', pady=4)
            
            tk.Label(row_frame, text=label, bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                    font=('Segoe UI', 8), width=8, anchor='w').pack(side='left', padx=(0, 8))
            
            var = tk.StringVar()
            if var_name == 'login_var':
                var.set(Config.MT5_LOGIN)
            elif var_name == 'password_var':
                var.set(Config.MT5_PASSWORD)
            else:
                var.set(Config.MT5_SERVER)
            
            entry = tk.Entry(row_frame, textvariable=var, font=('Segoe UI', 8),
                           bg='#0f172a', fg=self.colors['text_primary'], insertbackground=self.colors['accent_cyan'],
                           relief='flat', borderwidth=1, highlightthickness=1,
                           highlightbackground=self.colors['border'], highlightcolor=self.colors['accent_cyan'])
            if var_name == 'password_var':
                entry.config(show='*')
            entry.pack(side='left', fill='x', expand=True)
            self.connection_vars[var_name] = var
        
        btn_frame = tk.Frame(conn_content, bg=self.colors['bg_card'])
        btn_frame.pack(fill='x', pady=(8, 4))
        
        self.connect_btn = self.create_small_button(btn_frame, "Connect", 
                                                      self.connect_broker, self.colors['accent_blue'])
        self.connect_btn.pack(side='left', padx=(0, 5))
        
        # Initialize auto_connecting flag
        self._auto_connecting = False
        
        self.status_label = tk.Label(btn_frame, text="● Disconnected", bg=self.colors['bg_card'],
                                     fg=self.colors['accent_red'], font=('Segoe UI', 8, 'bold'))
        self.status_label.pack(side='left', padx=10)
        
        # Trading Control card (compact)
        control_card = tk.Frame(top_row, bg=self.colors['bg_card'], relief='flat')
        control_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        control_card.pack(side='left', fill='both', expand=True, padx=5)
        
        control_header = tk.Frame(control_card, bg=self.colors['bg_card'])
        control_header.pack(fill='x', padx=12, pady=8)
        
        tk.Label(control_header, text="AUTO TRADING", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        
        control_content = tk.Frame(control_card, bg=self.colors['bg_card'])
        control_content.pack(fill='x', padx=12, pady=8)
        
        self.strategy_var = tk.StringVar(value="ICT Advanced")
        strategies = ["ICT Advanced", "Professional Elite", "Advanced Multi-Timeframe", "Moving Average Crossover", "RSI Strategy"]
        
        style = ttk.Style()
        style.configure("Custom.TCombobox", fieldbackground='#0f172a', foreground=self.colors['text_primary'],
                       borderwidth=1, relief='flat', font=('Segoe UI', 8))
        
        strategy_combo = ttk.Combobox(control_content, textvariable=self.strategy_var,
                                     values=strategies, state='readonly', font=('Segoe UI', 8), style="Custom.TCombobox")
        strategy_combo.pack(fill='x', pady=4)
        strategy_combo.bind('<<ComboboxSelected>>', self.on_strategy_change)
        
        btn_row = tk.Frame(control_content, bg=self.colors['bg_card'])
        btn_row.pack(fill='x', pady=4)
        
        self.start_btn = self.create_small_button(btn_row, "▶ Start", self.start_trading, 
                                                   self.colors['accent_green'])
        self.start_btn.pack(side='left', padx=(0, 5))
        self.start_btn.config(state='disabled')
        
        self.stop_btn = self.create_small_button(btn_row, "⏹ Stop", self.stop_trading, 
                                                  self.colors['accent_red'])
        self.stop_btn.pack(side='left')
        self.stop_btn.config(state='disabled')
        
        # Manual Trading card
        manual_card = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        manual_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        manual_card.pack(fill='x', pady=(0, 10))
        
        manual_header = tk.Frame(manual_card, bg=self.colors['bg_card'])
        manual_header.pack(fill='x', padx=12, pady=8)
        
        tk.Label(manual_header, text="MANUAL TRADING", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        
        manual_content = tk.Frame(manual_card, bg=self.colors['bg_card'])
        manual_content.pack(fill='x', padx=12, pady=8)
        
        # Symbol selection
        symbol_row = tk.Frame(manual_content, bg=self.colors['bg_card'])
        symbol_row.pack(fill='x', pady=4)
        tk.Label(symbol_row, text="Symbol:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 8), width=10, anchor='w').pack(side='left', padx=(0, 8))
        
        self.manual_symbol_var = tk.StringVar(value="EURUSD")
        
        # Create combobox for symbol selection
        symbol_combo_frame = tk.Frame(symbol_row, bg=self.colors['bg_card'])
        symbol_combo_frame.pack(side='left', fill='x', expand=True, padx=(0, 8))
        
        style = ttk.Style()
        style.configure("Symbol.TCombobox", fieldbackground='#0f172a', foreground=self.colors['text_primary'],
                       borderwidth=1, relief='flat', font=('Segoe UI', 8))
        
        symbol_combo = ttk.Combobox(symbol_combo_frame, textvariable=self.manual_symbol_var,
                                   values=self.common_forex_pairs, state='readonly',
                                   font=('Segoe UI', 8), style="Symbol.TCombobox", width=15)
        symbol_combo.pack(side='left', fill='x', expand=True)
        symbol_combo.bind('<<ComboboxSelected>>', lambda e: self.on_symbol_selected('manual'))
        self.manual_symbol_combo = symbol_combo
        
        # Refresh symbols button
        refresh_symbols_btn = self.create_small_button(symbol_row, "🔄", self.load_available_symbols,
                                                      self.colors['bg_panel'], fg=self.colors['text_primary'])
        refresh_symbols_btn.pack(side='left', padx=(0, 5))
        
        # Volume
        volume_row = tk.Frame(manual_content, bg=self.colors['bg_card'])
        volume_row.pack(fill='x', pady=4)
        tk.Label(volume_row, text="Volume:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 8), width=10, anchor='w').pack(side='left', padx=(0, 8))
        
        self.manual_volume_var = tk.StringVar(value="0.01")
        volume_entry = tk.Entry(volume_row, textvariable=self.manual_volume_var, font=('Segoe UI', 8),
                               bg='#0f172a', fg=self.colors['text_primary'], insertbackground=self.colors['accent_cyan'],
                               relief='flat', borderwidth=1, highlightthickness=1,
                               highlightbackground=self.colors['border'], highlightcolor=self.colors['accent_cyan'])
        volume_entry.pack(side='left', fill='x', expand=True, padx=(0, 8))
        
        # SL/TP row
        sltp_row = tk.Frame(manual_content, bg=self.colors['bg_card'])
        sltp_row.pack(fill='x', pady=4)
        
        tk.Label(sltp_row, text="SL:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 8), width=5, anchor='w').pack(side='left', padx=(0, 4))
        self.manual_sl_var = tk.StringVar(value="")
        sl_entry = tk.Entry(sltp_row, textvariable=self.manual_sl_var, font=('Segoe UI', 8),
                           bg='#0f172a', fg=self.colors['text_primary'], insertbackground=self.colors['accent_cyan'],
                           relief='flat', borderwidth=1, highlightthickness=1, width=8,
                           highlightbackground=self.colors['border'], highlightcolor=self.colors['accent_cyan'])
        sl_entry.pack(side='left', padx=(0, 8))
        
        tk.Label(sltp_row, text="TP:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 8), width=5, anchor='w').pack(side='left', padx=(0, 4))
        self.manual_tp_var = tk.StringVar(value="")
        tp_entry = tk.Entry(sltp_row, textvariable=self.manual_tp_var, font=('Segoe UI', 8),
                           bg='#0f172a', fg=self.colors['text_primary'], insertbackground=self.colors['accent_cyan'],
                           relief='flat', borderwidth=1, highlightthickness=1, width=8,
                           highlightbackground=self.colors['border'], highlightcolor=self.colors['accent_cyan'])
        tp_entry.pack(side='left')
        
        # Buy/Sell buttons
        trade_btn_row = tk.Frame(manual_content, bg=self.colors['bg_card'])
        trade_btn_row.pack(fill='x', pady=(8, 4))
        
        self.manual_buy_btn = self.create_small_button(trade_btn_row, "BUY", self.manual_buy_order, 
                                                       self.colors['accent_green'], font_size=9)
        self.manual_buy_btn.pack(side='left', padx=(0, 5), fill='x', expand=True)
        self.manual_buy_btn.config(state='disabled')
        
        self.manual_sell_btn = self.create_small_button(trade_btn_row, "SELL", self.manual_sell_order, 
                                                        self.colors['accent_red'], font_size=9)
        self.manual_sell_btn.pack(side='left', fill='x', expand=True)
        self.manual_sell_btn.config(state='disabled')
        
        # Open Positions panel
        positions_card = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        positions_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        positions_card.pack(fill='both', expand=True, pady=(0, 10))
        
        pos_header = tk.Frame(positions_card, bg=self.colors['bg_card'])
        pos_header.pack(fill='x', padx=12, pady=8)
        
        tk.Label(pos_header, text="OPEN POSITIONS", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 10, 'bold')).pack(side='left')
        
        refresh_btn = self.create_small_button(pos_header, "Refresh", self.refresh_positions, 
                                               self.colors['bg_panel'], fg=self.colors['text_primary'])
        refresh_btn.pack(side='right')
        
        # Positions treeview with scrollbar
        pos_tree_frame = tk.Frame(positions_card, bg=self.colors['bg_card'])
        pos_tree_frame.pack(fill='both', expand=True, padx=12, pady=(0, 12))
        
        # Configure treeview style
        style.configure("Pos.Treeview", background='#0f172a', foreground=self.colors['text_primary'],
                       fieldbackground='#0f172a', borderwidth=0, font=('Segoe UI', 8))
        style.configure("Pos.Treeview.Heading", background=self.colors['bg_panel'],
                       foreground=self.colors['accent_cyan'], font=('Segoe UI', 8, 'bold'))
        style.configure("Pos.Treeview", rowheight=25)
        
        pos_tree = ttk.Treeview(pos_tree_frame, columns=('Symbol', 'Type', 'Volume', 'Open Price', 'Current', 'Profit', 'Action'),
                               show='tree headings', style="Pos.Treeview", height=12)
        pos_tree.heading('#0', text='Ticket')
        pos_tree.heading('Symbol', text='Symbol')
        pos_tree.heading('Type', text='Type')
        pos_tree.heading('Volume', text='Volume')
        pos_tree.heading('Open Price', text='Open Price')
        pos_tree.heading('Current', text='Current')
        pos_tree.heading('Profit', text='Profit')
        pos_tree.heading('Action', text='Action')
        
        pos_tree.column('#0', width=70, anchor='center')
        pos_tree.column('Symbol', width=80, anchor='center')
        pos_tree.column('Type', width=60, anchor='center')
        pos_tree.column('Volume', width=70, anchor='center')
        pos_tree.column('Open Price', width=90, anchor='center')
        pos_tree.column('Current', width=90, anchor='center')
        pos_tree.column('Profit', width=90, anchor='center')
        pos_tree.column('Action', width=80, anchor='center')
        
        pos_tree.pack(side='left', fill='both', expand=True)
        self.positions_tree = pos_tree
        
        pos_scrollbar = ttk.Scrollbar(pos_tree_frame, orient="vertical", command=pos_tree.yview)
        pos_tree.configure(yscrollcommand=pos_scrollbar.set)
        pos_scrollbar.pack(side='right', fill='y')
        
        # Real-time Price Chart section
        chart_card = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        chart_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        chart_card.pack(fill='both', expand=True, pady=(0, 10))
        
        chart_header = tk.Frame(chart_card, bg=self.colors['bg_card'])
        chart_header.pack(fill='x', padx=12, pady=8)
        
        tk.Label(chart_header, text="REAL-TIME PRICE CHART", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 10, 'bold')).pack(side='left')
        
        # Symbol selector with dropdown
        symbol_frame = tk.Frame(chart_header, bg=self.colors['bg_card'])
        symbol_frame.pack(side='right', padx=10)
        
        tk.Label(symbol_frame, text="Symbol:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 8)).pack(side='left', padx=(0, 5))
        
        self.chart_symbol_var = tk.StringVar(value="EURUSD")
        
        # Create combobox for chart symbol
        chart_symbol_combo = ttk.Combobox(symbol_frame, textvariable=self.chart_symbol_var,
                                         values=self.common_forex_pairs, state='readonly',
                                         font=('Segoe UI', 8), style="Symbol.TCombobox", width=12)
        chart_symbol_combo.pack(side='left', padx=(0, 5))
        chart_symbol_combo.bind('<<ComboboxSelected>>', lambda e: self.on_symbol_selected('chart'))
        self.chart_symbol_combo = chart_symbol_combo
        
        # Refresh symbols button
        refresh_chart_symbols_btn = self.create_small_button(symbol_frame, "🔄", self.load_available_symbols,
                                                            self.colors['bg_panel'], fg=self.colors['text_primary'])
        refresh_chart_symbols_btn.pack(side='left', padx=(0, 5))
        
        update_chart_btn = self.create_small_button(symbol_frame, "Update", self.update_price_chart,
                                                   self.colors['accent_blue'])
        update_chart_btn.pack(side='left')
        
        # Create real-time price chart with candlesticks
        self.price_fig = Figure(figsize=(14, 6), facecolor=self.colors['bg_card'], dpi=80)
        self.price_ax = self.price_fig.add_subplot(111, facecolor='#0f172a')
        self.price_ax.tick_params(colors=self.colors['text_secondary'], labelsize=8)
        self.price_ax.grid(True, alpha=0.15, color=self.colors['border'], linestyle='--')
        self.price_ax.spines['bottom'].set_color(self.colors['border'])
        self.price_ax.spines['top'].set_color(self.colors['border'])
        self.price_ax.spines['right'].set_color(self.colors['border'])
        self.price_ax.spines['left'].set_color(self.colors['border'])
        
        self.price_canvas = FigureCanvasTkAgg(self.price_fig, chart_card)
        self.price_canvas.get_tk_widget().pack(fill='both', expand=True, padx=12, pady=(0, 12))
        
        # Initialize chart with empty data
        self.price_ax.text(0.5, 0.5, 'Waiting for price data...', 
                          transform=self.price_ax.transAxes,
                          ha='center', va='center',
                          color=self.colors['text_muted'], fontsize=12)
        self.price_canvas.draw()
        
        # Pack canvas and scrollbar
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Update scroll region on mouse wheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def create_strategy_tab(self):
        """Create strategy configuration tab"""
        strategy_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(strategy_frame, text='⚙️ STRATEGY')
        
        self.strategy_params_frame = tk.Frame(strategy_frame, bg=self.colors['bg_primary'])
        self.strategy_params_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        self.create_strategy_params()
    
    def create_analytics_tab(self):
        """Create analytics tab"""
        analytics_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(analytics_frame, text='📈 ANALYTICS')
        
        perf_card = tk.Frame(analytics_frame, bg=self.colors['bg_card'], relief='flat')
        perf_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        perf_card.pack(fill='both', expand=True, padx=30, pady=30)
        
        perf_header = tk.Frame(perf_card, bg=self.colors['bg_card'])
        perf_header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(perf_header, text="PERFORMANCE METRICS", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 14, 'bold')).pack(anchor='w')
        
        self.perf_text = scrolledtext.ScrolledText(perf_card, height=20, bg='#0f172a',
                                                   fg=self.colors['accent_green'], font=('Consolas', 10),
                                                   relief='flat', borderwidth=0)
        self.perf_text.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        self.perf_text.insert('1.0', 'Start trading to see performance metrics...')
        self.perf_text.config(state='disabled')
    
    def create_backtest_tab(self):
        """Create professional backtesting tab with date range selection"""
        from datetime import datetime, timedelta
        
        backtest_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(backtest_frame, text='🔬 BACKTEST')
        
        # Create scrollable container
        main_canvas = tk.Canvas(backtest_frame, bg=self.colors['bg_primary'], highlightthickness=0)
        main_scrollbar = ttk.Scrollbar(backtest_frame, orient="vertical", command=main_canvas.yview)
        scrollable_main = tk.Frame(main_canvas, bg=self.colors['bg_primary'])
        
        def configure_scroll_region(event=None):
            main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        
        scrollable_main.bind("<Configure>", configure_scroll_region)
        canvas_window = main_canvas.create_window((0, 0), window=scrollable_main, anchor="nw")
        
        def configure_canvas_width(event):
            canvas_width = event.width
            main_canvas.itemconfig(canvas_window, width=canvas_width)
        
        main_canvas.bind('<Configure>', configure_canvas_width)
        main_canvas.configure(yscrollcommand=main_scrollbar.set)
        
        # Mouse wheel support
        def on_canvas_mousewheel(event):
            widget = event.widget
            if not isinstance(widget, (tk.Text, ttk.Treeview, tk.Listbox)):
                main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        scrollable_main.bind("<MouseWheel>", on_canvas_mousewheel)
        
        main_canvas.pack(side='left', fill='both', expand=True)
        main_scrollbar.pack(side='right', fill='y')
        
        # Main container
        main_container = tk.Frame(scrollable_main, bg=self.colors['bg_primary'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        header = tk.Frame(main_container, bg=self.colors['bg_primary'])
        header.pack(fill='x', pady=(0, 20))
        
        tk.Label(header, text="STRATEGY BACKTESTING", bg=self.colors['bg_primary'],
                fg=self.colors['text_primary'], font=('Segoe UI', 18, 'bold')).pack(side='left')
        
        # Configuration Card
        config_card = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        config_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        config_card.pack(fill='x', pady=(0, 15))
        
        config_header = tk.Frame(config_card, bg=self.colors['bg_card'])
        config_header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(config_header, text="BACKTEST CONFIGURATION", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        
        config_content = tk.Frame(config_card, bg=self.colors['bg_card'])
        config_content.pack(fill='x', padx=20, pady=(0, 20))
        
        # Row 1: Symbol and Strategy
        row1 = tk.Frame(config_content, bg=self.colors['bg_card'])
        row1.pack(fill='x', pady=10)
        
        tk.Label(row1, text="Symbol:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 9), width=12, anchor='w').pack(side='left', padx=(0, 10))
        
        self.backtest_symbol_var = tk.StringVar(value="EURUSD")
        self.backtest_symbol_combo = ttk.Combobox(row1, textvariable=self.backtest_symbol_var,
                                                  values=self.common_forex_pairs, state='readonly',
                                                  font=('Segoe UI', 9), width=15)
        self.backtest_symbol_combo.pack(side='left', padx=(0, 10))
        
        # Refresh button for symbols
        refresh_bt_symbols_btn = self.create_small_button(row1, "🔄", 
                                                          lambda: self.load_available_symbols(),
                                                          self.colors['bg_panel'], fg=self.colors['text_primary'])
        refresh_bt_symbols_btn.pack(side='left', padx=(0, 20))
        
        tk.Label(row1, text="Strategy:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 9), width=12, anchor='w').pack(side='left', padx=(0, 10))
        
        self.backtest_strategy_var = tk.StringVar(value="ICT Advanced")
        backtest_strategy_combo = ttk.Combobox(row1, textvariable=self.backtest_strategy_var,
                                              values=["ICT Advanced", "Professional Elite", "Advanced Multi-Timeframe",
                                                     "Moving Average Crossover", "RSI Strategy"],
                                              state='readonly', font=('Segoe UI', 9), width=20)
        backtest_strategy_combo.pack(side='left')
        
        # Row 2: Date Range Selection
        row2 = tk.Frame(config_content, bg=self.colors['bg_card'])
        row2.pack(fill='x', pady=10)
        
        tk.Label(row2, text="Date Range:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 9), width=12, anchor='w').pack(side='left', padx=(0, 10))
        
        # Preset buttons
        preset_frame = tk.Frame(row2, bg=self.colors['bg_card'])
        preset_frame.pack(side='left', padx=(0, 20))
        
        self.date_range_var = tk.StringVar(value="custom")
        
        presets = [
            ("1 Day", "1d"),
            ("1 Week", "1w"),
            ("1 Month", "1m"),
            ("1 Year", "1y"),
            ("Custom", "custom")
        ]
        
        for text, value in presets:
            btn = tk.Radiobutton(preset_frame, text=text, variable=self.date_range_var, value=value,
                                bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                                selectcolor=self.colors['accent_cyan'], font=('Segoe UI', 8),
                                activebackground=self.colors['bg_card'],
                                activeforeground=self.colors['text_primary'])
            btn.pack(side='left', padx=5)
        
        # Custom date inputs
        custom_date_frame = tk.Frame(row2, bg=self.colors['bg_card'])
        custom_date_frame.pack(side='left')
        
        tk.Label(custom_date_frame, text="From:", bg=self.colors['bg_card'],
                fg=self.colors['text_secondary'], font=('Segoe UI', 8)).pack(side='left', padx=(0, 5))
        
        self.backtest_date_from = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
        date_from_entry = tk.Entry(custom_date_frame, textvariable=self.backtest_date_from,
                                   font=('Segoe UI', 8), width=12,
                                   bg='#0f172a', fg=self.colors['text_primary'],
                                   insertbackground=self.colors['accent_cyan'],
                                   relief='flat', borderwidth=1, highlightthickness=1,
                                   highlightbackground=self.colors['border'],
                                   highlightcolor=self.colors['accent_cyan'])
        date_from_entry.pack(side='left', padx=(0, 10))
        
        tk.Label(custom_date_frame, text="To:", bg=self.colors['bg_card'],
                fg=self.colors['text_secondary'], font=('Segoe UI', 8)).pack(side='left', padx=(0, 5))
        
        self.backtest_date_to = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_to_entry = tk.Entry(custom_date_frame, textvariable=self.backtest_date_to,
                                 font=('Segoe UI', 8), width=12,
                                 bg='#0f172a', fg=self.colors['text_primary'],
                                 insertbackground=self.colors['accent_cyan'],
                                 relief='flat', borderwidth=1, highlightthickness=1,
                                 highlightbackground=self.colors['border'],
                                 highlightcolor=self.colors['accent_cyan'])
        date_to_entry.pack(side='left')
        
        # Row 3: Initial Balance and Timeframe
        row3 = tk.Frame(config_content, bg=self.colors['bg_card'])
        row3.pack(fill='x', pady=10)
        
        tk.Label(row3, text="Initial Balance:", bg=self.colors['bg_card'],
                fg=self.colors['text_secondary'], font=('Segoe UI', 9), width=12, anchor='w').pack(side='left', padx=(0, 10))
        
        self.backtest_balance_var = tk.StringVar(value="10000")
        balance_entry = tk.Entry(row3, textvariable=self.backtest_balance_var,
                                 font=('Segoe UI', 9), width=15,
                                 bg='#0f172a', fg=self.colors['text_primary'],
                                 insertbackground=self.colors['accent_cyan'],
                                 relief='flat', borderwidth=1, highlightthickness=1,
                                 highlightbackground=self.colors['border'],
                                 highlightcolor=self.colors['accent_cyan'])
        balance_entry.pack(side='left', padx=(0, 30))
        
        tk.Label(row3, text="Timeframe:", bg=self.colors['bg_card'],
                fg=self.colors['text_secondary'], font=('Segoe UI', 9), width=12, anchor='w').pack(side='left', padx=(0, 10))
        
        self.backtest_timeframe_var = tk.StringVar(value="H1")
        timeframe_combo = ttk.Combobox(row3, textvariable=self.backtest_timeframe_var,
                                       values=["M1", "M5", "M15", "M30", "H1", "H4", "D1"],
                                       state='readonly', font=('Segoe UI', 9), width=10)
        timeframe_combo.pack(side='left')
        
        # Run Backtest Button
        run_btn_frame = tk.Frame(config_content, bg=self.colors['bg_card'])
        run_btn_frame.pack(fill='x', pady=15)
        
        run_backtest_btn = self.create_gradient_button(run_btn_frame, "▶ RUN BACKTEST",
                                                       self.run_backtest,
                                                       self.colors['accent_green'],
                                                       width=20, height=2, font_size=11)
        run_backtest_btn.pack(pady=10)
        
        # Results Card
        results_card = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        results_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        results_card.pack(fill='both', expand=True, pady=(0, 15))
        
        results_header = tk.Frame(results_card, bg=self.colors['bg_card'])
        results_header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(results_header, text="BACKTEST RESULTS", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        
        # Results content (will be populated after backtest)
        self.backtest_results_frame = tk.Frame(results_card, bg=self.colors['bg_card'])
        self.backtest_results_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Initial message
        initial_msg = tk.Label(self.backtest_results_frame,
                              text="Configure settings above and click 'RUN BACKTEST' to start",
                              bg=self.colors['bg_card'], fg=self.colors['text_muted'],
                              font=('Segoe UI', 10))
        initial_msg.pack(pady=50)
        
        self.backtest_results_label = initial_msg
    
    def run_backtest(self):
        """Run backtest with selected parameters"""
        from datetime import datetime, timedelta
        from backtester import Backtester
        from config import Config
        
        try:
            # Check connection
            if not self.broker or not self.broker.connected:
                messagebox.showerror("Error", "Please connect to MT5 broker first")
                return
            
            # Get parameters
            symbol = self.backtest_symbol_var.get().strip().upper()
            strategy_name = self.backtest_strategy_var.get()
            initial_balance = float(self.backtest_balance_var.get())
            timeframe_str = self.backtest_timeframe_var.get()
            date_range = self.date_range_var.get()
            
            # Calculate date range
            if date_range == "custom":
                try:
                    date_from = datetime.strptime(self.backtest_date_from.get(), "%Y-%m-%d")
                    date_to = datetime.strptime(self.backtest_date_to.get(), "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
                    return
            else:
                date_to = datetime.now()
                if date_range == "1d":
                    date_from = date_to - timedelta(days=1)
                elif date_range == "1w":
                    date_from = date_to - timedelta(weeks=1)
                elif date_range == "1m":
                    date_from = date_to - timedelta(days=30)
                elif date_range == "1y":
                    date_from = date_to - timedelta(days=365)
                else:
                    date_from = date_to - timedelta(days=30)
            
            if date_from >= date_to:
                messagebox.showerror("Error", "Start date must be before end date")
                return
            
            # Get timeframe
            timeframe_map = {
                'M1': 1, 'M5': 5, 'M15': 15, 'M30': 30,
                'H1': 60, 'H4': 240, 'D1': 1440
            }
            timeframe = timeframe_map.get(timeframe_str, 60)
            
            # Show progress
            self.backtest_results_label.config(text="Fetching historical data...", fg=self.colors['accent_cyan'])
            self.root.update()
            
            # Get historical data
            import MetaTrader5 as mt5
            
            # Try to find the correct symbol name
            actual_symbol = symbol
            symbol_info = mt5.symbol_info(symbol)
            
            # If symbol not found, try alternatives
            if symbol_info is None:
                alternatives = [symbol + 'm', symbol + '.m', symbol + '.', symbol + 'M', symbol + 'c']
                for alt_symbol in alternatives:
                    alt_info = mt5.symbol_info(alt_symbol)
                    if alt_info:
                        actual_symbol = alt_symbol
                        symbol_info = alt_info
                        logging.info(f"Using alternative symbol: {alt_symbol} instead of {symbol}")
                        break
            
            if symbol_info is None:
                # Get all available symbols to suggest
                all_symbols = mt5.symbols_get()
                if all_symbols:
                    similar = [s.name for s in all_symbols if symbol.upper() in s.name.upper() or s.name.upper() in symbol.upper()]
                    similar = similar[:5]  # Top 5 matches
                    
                    if similar:
                        msg = (f"Symbol '{symbol}' not found.\n\n"
                              f"Did you mean one of these?\n" + "\n".join([f"  • {s}" for s in similar]) +
                              f"\n\nPlease select the correct symbol from the dropdown.")
                    else:
                        msg = (f"Symbol '{symbol}' not found.\n\n"
                              f"Please:\n"
                              f"1. Check symbol name (try {symbol}m, {symbol}.m, etc.)\n"
                              f"2. Enable symbol in MT5 Market Watch\n"
                              f"3. Check SYMBOLS tab for available symbols")
                else:
                    msg = f"Symbol '{symbol}' not found. Please check symbol name."
                
                messagebox.showerror("Symbol Not Found", msg)
                self.backtest_results_label.config(text="Symbol not found. Please check symbol name.", 
                                                  fg=self.colors['accent_red'])
                return
            
            # Enable symbol if not visible
            if not symbol_info.visible:
                if not mt5.symbol_select(actual_symbol, True):
                    messagebox.showwarning("Warning", 
                                         f"Symbol '{actual_symbol}' exists but couldn't be enabled.\n"
                                         f"Please enable it manually in MT5 Market Watch.")
            
            # Estimate count needed
            days_diff = (date_to - date_from).days
            if timeframe_str == 'M1':
                count = days_diff * 1440
            elif timeframe_str == 'M5':
                count = days_diff * 288
            elif timeframe_str == 'M15':
                count = days_diff * 96
            elif timeframe_str == 'M30':
                count = days_diff * 48
            elif timeframe_str == 'H1':
                count = days_diff * 24
            elif timeframe_str == 'H4':
                count = days_diff * 6
            else:  # D1
                count = days_diff
            
            count = min(count, 10000)  # Limit to 10000 candles
            
            self.backtest_results_label.config(text=f"Fetching {count} candles for {actual_symbol}...", 
                                              fg=self.colors['accent_cyan'])
            self.root.update()
            
            # Fetch data using copy_rates_range
            rates = mt5.copy_rates_range(actual_symbol, timeframe, date_from, date_to)
            
            if rates is None or len(rates) == 0:
                # Try alternative methods
                rates = None
                
                # Method 1: copy_rates_from
                try:
                    rates = mt5.copy_rates_from(actual_symbol, timeframe, date_from, count)
                except:
                    pass
                
                # Method 2: copy_rates_from_pos
                if rates is None or len(rates) == 0:
                    try:
                        rates = mt5.copy_rates_from_pos(actual_symbol, timeframe, 0, count)
                    except:
                        pass
                
                if rates is None or len(rates) == 0:
                    error = mt5.last_error()
                    msg = (f"Failed to fetch historical data for {actual_symbol}.\n\n"
                          f"Error: {error}\n\n"
                          f"Please ensure:\n"
                          f"1. Symbol '{actual_symbol}' is enabled in MT5 Market Watch\n"
                          f"2. Date range is valid ({date_from.strftime('%Y-%m-%d')} to {date_to.strftime('%Y-%m-%d')})\n"
                          f"3. MT5 terminal has historical data for this period\n"
                          f"4. Try a shorter date range or different timeframe")
                    
                    messagebox.showerror("Data Fetch Failed", msg)
                    self.backtest_results_label.config(text="Failed to fetch data. Check date range and symbol.", 
                                                      fg=self.colors['accent_red'])
                    return
            
            import pandas as pd
            data = pd.DataFrame(rates)
            data['time'] = pd.to_datetime(data['time'], unit='s')
            
            # Filter to date range (if data extends beyond)
            data = data[(data['time'] >= date_from) & (data['time'] <= date_to)]
            
            if len(data) == 0:
                messagebox.showerror("Error", 
                                    f"No data available for selected date range.\n\n"
                                    f"Requested: {date_from.strftime('%Y-%m-%d')} to {date_to.strftime('%Y-%m-%d')}\n"
                                    f"Available: Check MT5 terminal for data availability")
                return
            
            # Update symbol variable if we used an alternative
            if actual_symbol != symbol:
                self.backtest_symbol_var.set(actual_symbol)
                messagebox.showinfo("Symbol Updated", 
                                  f"Using symbol '{actual_symbol}' instead of '{symbol}'")
            
            self.backtest_results_label.config(text=f"Running backtest on {len(data)} candles ({actual_symbol})...", 
                                              fg=self.colors['accent_cyan'])
            self.root.update()
            
            # Get strategy
            strategy = self.get_strategy()
            
            # Run backtest
            backtester = Backtester(strategy, initial_balance=initial_balance,
                                  risk_per_trade=Config.RISK_PER_TRADE)
            
            results = backtester.run(data, actual_symbol)
            
            # Store backtester for equity curve access
            self.last_backtester = backtester
            
            # Display results
            self.display_backtest_results(results, data, symbol, backtester)
            
        except Exception as e:
            messagebox.showerror("Error", f"Backtest failed: {str(e)}")
            logging.error(f"Backtest error: {e}", exc_info=True)
            self.backtest_results_label.config(text="Backtest failed. Check logs for details.", 
                                              fg=self.colors['accent_red'])
    
    def display_backtest_results(self, results: dict, data: pd.DataFrame, symbol: str, backtester: Backtester):
        """Display backtest results professionally"""
        # Clear previous results
        for widget in self.backtest_results_frame.winfo_children():
            widget.destroy()
        
        # Metrics row
        metrics_frame = tk.Frame(self.backtest_results_frame, bg=self.colors['bg_card'])
        metrics_frame.pack(fill='x', pady=(0, 15))
        
        metrics = [
            ('Initial Balance', f"${results.get('initial_balance', 0):,.2f}", self.colors['accent_cyan']),
            ('Final Balance', f"${results.get('final_balance', 0):,.2f}", 
             self.colors['accent_green'] if results.get('final_balance', 0) >= results.get('initial_balance', 0) 
             else self.colors['accent_red']),
            ('Total Return', f"{results.get('total_return', 0):.2f}%",
             self.colors['accent_green'] if results.get('total_return', 0) >= 0 else self.colors['accent_red']),
            ('Total Trades', f"{results.get('total_trades', 0)}", self.colors['accent_blue']),
            ('Win Rate', f"{results.get('win_rate', 0):.2f}%", self.colors['accent_purple']),
            ('Profit Factor', f"{results.get('profit_factor', 0):.2f}", self.colors['accent_yellow']),
            ('Sharpe Ratio', f"{results.get('sharpe_ratio', 0):.2f}", self.colors['accent_cyan']),
            ('Max Drawdown', f"{results.get('max_drawdown', 0):.2f}%", self.colors['accent_red']),
        ]
        
        for i, (label, value, color) in enumerate(metrics):
            metric_card = tk.Frame(metrics_frame, bg=self.colors['bg_panel'], relief='flat')
            metric_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
            metric_card.grid(row=i//4, column=i%4, padx=5, pady=5, sticky='ew')
            
            tk.Label(metric_card, text=label, bg=self.colors['bg_panel'],
                    fg=self.colors['text_secondary'], font=('Segoe UI', 8)).pack(pady=(8, 2))
            tk.Label(metric_card, text=value, bg=self.colors['bg_panel'],
                    fg=color, font=('Segoe UI', 12, 'bold')).pack(pady=(0, 8))
        
        metrics_frame.columnconfigure(tuple(range(4)), weight=1)
        
        # Equity curve chart
        chart_frame = tk.Frame(self.backtest_results_frame, bg=self.colors['bg_card'])
        chart_frame.pack(fill='both', expand=True, pady=(0, 15))
        
        tk.Label(chart_frame, text="EQUITY CURVE", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 10))
        
        equity_fig = Figure(figsize=(12, 4), facecolor=self.colors['bg_card'], dpi=100)
        equity_ax = equity_fig.add_subplot(111, facecolor='#0f172a')
        
        # Plot equity curve if available
        if hasattr(backtester, 'equity_curve') and backtester.equity_curve:
            equity_times = [e['time'] for e in backtester.equity_curve]
            equity_values = [e['equity'] for e in backtester.equity_curve]
            equity_ax.plot(equity_times, equity_values, color=self.colors['accent_cyan'], linewidth=2)
            equity_ax.fill_between(equity_times, equity_values, alpha=0.3, color=self.colors['accent_cyan'])
        else:
            # Plot price data as placeholder
            equity_ax.plot(data['time'], data['close'], color=self.colors['accent_cyan'], linewidth=1.5, alpha=0.5)
            equity_ax.text(0.5, 0.5, 'Equity curve data not available',
                          transform=equity_ax.transAxes, ha='center', va='center',
                          color=self.colors['text_muted'], fontsize=10)
        
        equity_ax.set_facecolor('#0f172a')
        equity_ax.tick_params(colors=self.colors['text_secondary'], labelsize=8)
        equity_ax.set_xlabel('Time', color=self.colors['text_secondary'], fontsize=9)
        equity_ax.set_ylabel('Equity', color=self.colors['text_secondary'], fontsize=9)
        equity_ax.grid(True, alpha=0.2, color=self.colors['border'])
        
        equity_canvas = FigureCanvasTkAgg(equity_fig, chart_frame)
        equity_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Trades table
        if results.get('trades') and len(results['trades']) > 0:
            trades_frame = tk.Frame(self.backtest_results_frame, bg=self.colors['bg_card'])
            trades_frame.pack(fill='both', expand=True)
            
            tk.Label(trades_frame, text="TRADE HISTORY", bg=self.colors['bg_card'],
                    fg=self.colors['text_primary'], font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 10))
            
            # Create treeview for trades
            tree_frame = tk.Frame(trades_frame, bg=self.colors['bg_card'])
            tree_frame.pack(fill='both', expand=True)
            
            trades_tree = ttk.Treeview(tree_frame, columns=('Entry', 'Exit', 'Type', 'Entry Price', 
                                                           'Exit Price', 'P&L', 'Return %'),
                                     show='headings', height=10)
            
            trades_tree.heading('Entry', text='Entry Time')
            trades_tree.heading('Exit', text='Exit Time')
            trades_tree.heading('Type', text='Type')
            trades_tree.heading('Entry Price', text='Entry Price')
            trades_tree.heading('Exit Price', text='Exit Price')
            trades_tree.heading('P&L', text='P&L')
            trades_tree.heading('Return %', text='Return %')
            
            for col in trades_tree['columns']:
                trades_tree.column(col, width=100, anchor='center')
            
            # Add trades
            for trade in results['trades'][:100]:  # Limit to 100 trades
                pnl_color = self.colors['accent_green'] if trade.get('pnl', 0) >= 0 else self.colors['accent_red']
                trades_tree.insert('', 'end', values=(
                    trade.get('entry_time', ''),
                    trade.get('exit_time', ''),
                    trade.get('type', ''),
                    f"{trade.get('entry_price', 0):.5f}",
                    f"{trade.get('exit_price', 0):.5f}",
                    f"${trade.get('pnl', 0):.2f}",
                    f"{trade.get('return_pct', 0):.2f}%"
                ))
            
            scrollbar_trades = ttk.Scrollbar(tree_frame, orient="vertical", command=trades_tree.yview)
            trades_tree.configure(yscrollcommand=scrollbar_trades.set)
            
            trades_tree.pack(side='left', fill='both', expand=True)
            scrollbar_trades.pack(side='right', fill='y')
        
        self.backtest_results_label = None  # Clear reference
    
    def create_symbols_tab(self):
        """Create symbols/pairs management tab with scrollable content"""
        symbols_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(symbols_frame, text='💱 SYMBOLS')
        
        # Create scrollable container for the entire tab
        main_canvas = tk.Canvas(symbols_frame, bg=self.colors['bg_primary'], highlightthickness=0)
        main_scrollbar = ttk.Scrollbar(symbols_frame, orient="vertical", command=main_canvas.yview)
        scrollable_main = tk.Frame(main_canvas, bg=self.colors['bg_primary'])
        
        def configure_scroll_region(event=None):
            main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        
        scrollable_main.bind("<Configure>", configure_scroll_region)
        canvas_window = main_canvas.create_window((0, 0), window=scrollable_main, anchor="nw")
        
        def configure_canvas_width(event):
            canvas_width = event.width
            main_canvas.itemconfig(canvas_window, width=canvas_width)
        
        main_canvas.bind('<Configure>', configure_canvas_width)
        main_canvas.configure(yscrollcommand=main_scrollbar.set)
        
        # Main container inside scrollable frame
        main_container = tk.Frame(scrollable_main, bg=self.colors['bg_primary'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Pack canvas and scrollbar
        main_canvas.pack(side='left', fill='both', expand=True)
        main_scrollbar.pack(side='right', fill='y')
        
        # Mouse wheel support for main canvas (will be overridden by listbox)
        def on_canvas_mousewheel(event):
            # Only scroll if not over listbox
            widget = event.widget
            if not isinstance(widget, tk.Listbox):
                main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        # Bind to scrollable frame and container (after main_container is created)
        scrollable_main.bind("<MouseWheel>", on_canvas_mousewheel)
        main_container.bind("<MouseWheel>", on_canvas_mousewheel)
        
        # Header
        header = tk.Frame(main_container, bg=self.colors['bg_primary'])
        header.pack(fill='x', pady=(0, 15))
        
        tk.Label(header, text="AVAILABLE TRADING SYMBOLS", bg=self.colors['bg_primary'],
                fg=self.colors['text_primary'], font=('Segoe UI', 16, 'bold')).pack(side='left')
        
        refresh_all_btn = self.create_small_button(header, "🔄 Refresh All", self.load_available_symbols,
                                                   self.colors['accent_blue'])
        refresh_all_btn.pack(side='right', padx=10)
        
        # Symbols display card
        symbols_card = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        symbols_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        symbols_card.pack(fill='both', expand=True)
        
        symbols_header = tk.Frame(symbols_card, bg=self.colors['bg_card'])
        symbols_header.pack(fill='x', padx=15, pady=12)
        
        tk.Label(symbols_header, text="All Available Symbols", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 11, 'bold')).pack(side='left')
        
        # Search box
        search_frame = tk.Frame(symbols_header, bg=self.colors['bg_card'])
        search_frame.pack(side='right')
        
        tk.Label(search_frame, text="Search:", bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                font=('Segoe UI', 8)).pack(side='left', padx=(0, 5))
        
        self.symbol_search_var = tk.StringVar()
        self.symbol_search_var.trace('w', self.filter_symbols)
        search_entry = tk.Entry(search_frame, textvariable=self.symbol_search_var, font=('Segoe UI', 8),
                               bg='#0f172a', fg=self.colors['text_primary'], insertbackground=self.colors['accent_cyan'],
                               relief='flat', borderwidth=1, highlightthickness=1, width=20,
                               highlightbackground=self.colors['border'], highlightcolor=self.colors['accent_cyan'])
        search_entry.pack(side='left')
        
        # Symbols list with scrollbar
        list_frame = tk.Frame(symbols_card, bg=self.colors['bg_card'])
        list_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Create scrollable listbox with proper configuration
        listbox_container = tk.Frame(list_frame, bg=self.colors['bg_card'])
        listbox_container.pack(fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(listbox_container, orient="vertical")
        self.symbols_listbox = tk.Listbox(listbox_container, bg='#0f172a', fg=self.colors['accent_green'],
                                         font=('Consolas', 9), selectbackground=self.colors['accent_cyan'],
                                         selectforeground='#0f172a', borderwidth=1,
                                         highlightthickness=0,
                                         yscrollcommand=scrollbar.set, 
                                         activestyle='none',
                                         height=25)
        scrollbar.config(command=self.symbols_listbox.yview)
        
        # Pack with proper order
        self.symbols_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bind events for smooth interaction
        self.symbols_listbox.bind('<Double-1>', self.on_symbol_listbox_select)
        self.symbols_listbox.bind('<Button-1>', lambda e: self.symbols_listbox.focus())
        
        # Mouse wheel support for listbox (priority over canvas scrolling)
        def on_listbox_mousewheel(event):
            self.symbols_listbox.yview_scroll(int(-1*(event.delta/120)), "units")
            return "break"  # Stop event propagation
        self.symbols_listbox.bind('<MouseWheel>', on_listbox_mousewheel)
        
        # Info panel
        info_frame = tk.Frame(main_container, bg=self.colors['bg_card'], relief='flat')
        info_frame.config(highlightbackground=self.colors['border'], highlightthickness=1)
        info_frame.pack(fill='x', pady=(10, 0))
        
        info_content = tk.Frame(info_frame, bg=self.colors['bg_card'])
        info_content.pack(fill='x', padx=15, pady=12)
        
        # Info label and enable button
        info_header = tk.Frame(info_content, bg=self.colors['bg_card'])
        info_header.pack(fill='x', pady=(0, 8))
        
        self.symbol_info_label = tk.Label(info_header, text="Select a symbol to view details",
                                         bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                                         font=('Segoe UI', 9), anchor='w', justify='left')
        self.symbol_info_label.pack(side='left', fill='x', expand=True)
        
        self.enable_symbol_btn = self.create_small_button(info_header, "Enable in MT5", 
                                                          self.enable_selected_symbol,
                                                          self.colors['accent_green'])
        self.enable_symbol_btn.pack(side='right', padx=(10, 0))
        self.enable_symbol_btn.config(state='disabled')
        
        # Populate with common pairs initially
        self.update_symbols_listbox(self.common_forex_pairs)
    
    def create_settings_tab(self):
        """Create settings tab"""
        settings_frame = tk.Frame(self.notebook, bg=self.colors['bg_primary'])
        self.notebook.add(settings_frame, text='⚙️ SETTINGS')
        
        risk_card = tk.Frame(settings_frame, bg=self.colors['bg_card'], relief='flat')
        risk_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
        risk_card.pack(fill='x', padx=30, pady=30)
        
        risk_header = tk.Frame(risk_card, bg=self.colors['bg_card'])
        risk_header.pack(fill='x', padx=20, pady=15)
        
        tk.Label(risk_header, text="RISK MANAGEMENT", bg=self.colors['bg_card'],
                fg=self.colors['text_primary'], font=('Segoe UI', 14, 'bold')).pack(anchor='w')
        
        risk_content = tk.Frame(risk_card, bg=self.colors['bg_card'])
        risk_content.pack(fill='x', padx=20, pady=15)
        
        risk_settings = [
            ('Risk Per Trade (%):', 'risk_per_trade', 0.02),
            ('Max Positions:', 'max_positions', 3),
            ('Max Daily Loss (%):', 'max_daily_loss', 0.05),
            ('Max Drawdown (%):', 'max_drawdown', 0.15)
        ]
        
        self.risk_vars = {}
        for i, (label, key, default) in enumerate(risk_settings):
            row_frame = tk.Frame(risk_content, bg=self.colors['bg_card'])
            row_frame.pack(fill='x', pady=15)
            
            tk.Label(row_frame, text=label, bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                    font=('Segoe UI', 11), width=20, anchor='w').pack(side='left', padx=10)
            
            var = tk.DoubleVar(value=default)
            scale = tk.Scale(row_frame, from_=0, to=1 if 'max' in key else 0.1,
                           resolution=0.01, orient='horizontal', variable=var,
                           bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                           troughcolor='#0f172a', activebackground=self.colors['accent_cyan'],
                           highlightbackground=self.colors['border'], length=400,
                           font=('Segoe UI', 9))
            scale.pack(side='left', padx=10, fill='x', expand=True)
            self.risk_vars[key] = var
        
        save_btn = self.create_gradient_button(risk_content, "💾 SAVE SETTINGS",
                                               self.save_settings, self.colors['accent_blue'],
                                               width=300, height=45)
        save_btn.pack(pady=20)
    
    def create_status_bar(self):
        """Create premium status bar"""
        status_frame = tk.Frame(self.root, bg=self.colors['bg_secondary'], height=40)
        status_frame.pack(side='bottom', fill='x')
        status_frame.pack_propagate(False)
        
        self.status_text = tk.Label(status_frame, text="Ready", bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_secondary'], font=('Segoe UI', 9))
        self.status_text.pack(side='left', padx=20, pady=10)
        
        self.time_label = tk.Label(status_frame, text="", bg=self.colors['bg_secondary'],
                                  fg=self.colors['text_muted'], font=('Segoe UI', 9))
        self.time_label.pack(side='right', padx=20, pady=10)
        self.update_time()
    
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root, bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                         activebackground=self.colors['bg_card'], activeforeground=self.colors['accent_cyan'])
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                           activebackground=self.colors['bg_panel'], activeforeground=self.colors['accent_cyan'])
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Strategy", command=self.edit_strategy_file)
        file_menu.add_command(label="Open Config", command=self.edit_config_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        tools_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                            activebackground=self.colors['bg_panel'], activeforeground=self.colors['accent_cyan'])
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Performance Report", command=self.view_performance)
        tools_menu.add_command(label="Export Logs", command=self.export_logs)
    
    def create_strategy_params(self):
        """Create strategy parameter inputs with premium design"""
        for widget in self.strategy_params_frame.winfo_children():
            widget.destroy()
        
        strategy_name = self.strategy_var.get()
        
        if strategy_name == "ICT Advanced":
            params = {
                'Higher TF (min)': ('higher_tf', 240, 60, 1440),
                'Mid TF (min)': ('mid_tf', 60, 15, 240),
                'Lower TF (min)': ('lower_tf', 15, 5, 60),
                'FVG Min Size': ('fvg_min_size', 0.0001, 0.00005, 0.0005),
                'FVG Fill %': ('fvg_fill_threshold', 0.5, 0.3, 0.8),
                'Order Block Lookback': ('ob_lookback', 20, 10, 50),
                'Order Block Max Age': ('ob_max_age', 50, 20, 100),
                'Liquidity Sweep Threshold': ('liquidity_sweep_threshold', 0.0002, 0.0001, 0.001),
                'BOS Min Move': ('bos_min_move', 0.001, 0.0005, 0.002),
                'Premium Threshold': ('premium_threshold', 0.618, 0.5, 0.8),
                'Discount Threshold': ('discount_threshold', 0.382, 0.2, 0.5),
                'Stop Loss (ATR x)': ('stop_loss_atr_mult', 1.5, 1.0, 3.0),
                'Take Profit (ATR x)': ('take_profit_atr_mult', 2.5, 1.5, 4.0),
                'Min Confluence': ('min_confluence', 3, 2, 6),
                'Use Killzones': ('use_killzones', 1, 0, 1),
                'Require FVG': ('require_fvg', 1, 0, 1),
                'Require Order Block': ('require_order_block', 1, 0, 1),
                'Require Structure': ('require_structure', 1, 0, 1),
            }
        elif strategy_name == "Professional Elite":
            params = {
                'ADX Period': ('adx_period', 14, 10, 20),
                'ADX Threshold': ('adx_threshold', 25, 15, 40),
                'Stop Loss (ATR x)': ('stop_loss_atr_mult', 1.5, 1.0, 3.0),
                'Take Profit (ATR x)': ('take_profit_atr_mult', 2.5, 1.5, 4.0),
                'Min Confirmations': ('min_confirmation_count', 4, 2, 6),
                'Min Risk:Reward': ('min_risk_reward', 1.5, 1.0, 3.0),
            }
        elif strategy_name == "Advanced Multi-Timeframe":
            params = {
                'ADX Period': ('adx_period', 14, 5, 30),
                'ADX Threshold': ('adx_threshold', 25, 15, 40),
                'BB Period': ('bb_period', 20, 10, 30),
                'MACD Fast': ('macd_fast', 12, 8, 20),
                'MACD Slow': ('macd_slow', 26, 20, 35),
                'Stop Loss (ATR x)': ('stop_loss_atr_mult', 2.0, 1.0, 4.0),
                'Take Profit (ATR x)': ('take_profit_atr_mult', 3.0, 1.5, 5.0),
            }
        else:
            params = {}
        
        # Create scrollable container
        canvas = tk.Canvas(self.strategy_params_frame, bg=self.colors['bg_primary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.strategy_params_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_primary'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.param_vars = {}
        row = 0
        
        for label, (key, default, min_val, max_val) in params.items():
            param_card = tk.Frame(scrollable_frame, bg=self.colors['bg_card'], relief='flat')
            param_card.config(highlightbackground=self.colors['border'], highlightthickness=1)
            param_card.grid(row=row, column=0, sticky='ew', padx=10, pady=10)
            
            param_content = tk.Frame(param_card, bg=self.colors['bg_card'])
            param_content.pack(fill='x', padx=20, pady=15)
            
            tk.Label(param_content, text=label, bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                    font=('Segoe UI', 11)).pack(side='left', padx=10)
            
            # Handle boolean parameters differently
            if 'Use' in label or 'Require' in label:
                var = tk.IntVar(value=int(default))
                self.param_vars[key] = var
                
                checkbox = tk.Checkbutton(param_content, text="Enabled", variable=var,
                                         bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                                         selectcolor=self.colors['bg_panel'],
                                         activebackground=self.colors['bg_card'],
                                         activeforeground=self.colors['accent_cyan'],
                                         font=('Segoe UI', 9))
                checkbox.pack(side='left', padx=10)
            else:
                var = tk.DoubleVar(value=default)
                self.param_vars[key] = var
                
                # Determine resolution based on value range
                if max_val < 1:
                    resolution = 0.0001 if max_val < 0.001 else 0.001
                elif max_val < 10:
                    resolution = 0.1
                else:
                    resolution = 1
                
                scale = tk.Scale(param_content, from_=min_val, to=max_val,
                               resolution=resolution, orient='horizontal',
                               variable=var, bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                               troughcolor='#0f172a', activebackground=self.colors['accent_cyan'],
                               highlightbackground=self.colors['border'], length=400,
                               font=('Segoe UI', 9))
                scale.pack(side='left', padx=10, fill='x', expand=True)
                
                value_label = tk.Label(param_content, text=str(default), bg=self.colors['bg_card'],
                                      fg=self.colors['accent_cyan'], font=('Segoe UI', 12, 'bold'), width=10)
                value_label.pack(side='left', padx=10)
                
                def update_label(val, lbl=value_label):
                    if max_val < 1:
                        lbl.config(text=f"{float(val):.4f}")
                    elif max_val < 10:
                        lbl.config(text=f"{float(val):.2f}")
                    else:
                        lbl.config(text=f"{float(val):.0f}")
                scale.config(command=update_label)
            
            row += 1
        
        apply_btn = self.create_small_button(scrollable_frame, "✅ Apply Parameters",
                                                self.apply_parameters, self.colors['accent_green'],
                                                font_size=9)
        apply_btn.grid(row=row, column=0, pady=15)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        scrollable_frame.columnconfigure(0, weight=1)
    
    def on_strategy_change(self, event=None):
        """Handle strategy selection change"""
        self.create_strategy_params()
    
    def save_credentials(self, login, password, server):
        """Save credentials to file"""
        try:
            credentials = {
                'login': login,
                'password': password,
                'server': server,
                'saved_at': datetime.now().isoformat()
            }
            with open(self.credentials_file, 'w') as f:
                json.dump(credentials, f)
            logging.info("Credentials saved successfully")
        except Exception as e:
            logging.error(f"Error saving credentials: {e}")
    
    def load_saved_credentials(self):
        """Load saved credentials from file"""
        try:
            if os.path.exists(self.credentials_file):
                with open(self.credentials_file, 'r') as f:
                    credentials = json.load(f)
                    return credentials
        except Exception as e:
            logging.error(f"Error loading credentials: {e}")
        return None
    
    def has_saved_credentials(self):
        """Check if saved credentials exist"""
        return os.path.exists(self.credentials_file) and self.load_saved_credentials() is not None
    
    def clear_saved_credentials(self):
        """Clear saved credentials"""
        try:
            if os.path.exists(self.credentials_file):
                os.remove(self.credentials_file)
                logging.info("Saved credentials cleared")
        except Exception as e:
            logging.error(f"Error clearing credentials: {e}")
    
    def auto_connect(self):
        """Automatically connect using saved credentials"""
        credentials = self.load_saved_credentials()
        if not credentials:
            return
        
        # Set credentials in UI
        if hasattr(self, 'connection_vars'):
            self.connection_vars['login_var'].set(credentials.get('login', ''))
            self.connection_vars['password_var'].set(credentials.get('password', ''))
            self.connection_vars['server_var'].set(credentials.get('server', ''))
            
            # Mark as auto-connecting to suppress success message
            self._auto_connecting = True
            
            # Auto-connect
            self.connect_broker()
    
    def logout(self):
        """Logout and disconnect from broker"""
        if not messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            return
        
        try:
            # Stop trading if running
            if self.is_running:
                self.stop_trading()
            
            # Disconnect broker
            if self.broker:
                self.broker.disconnect()
            
            # Clear saved credentials
            self.clear_saved_credentials()
            
            # Reset UI
            self.broker = None
            self.status_label.config(text="● Disconnected", fg=self.colors['accent_red'])
            self.header_status.config(text="● DISCONNECTED", fg=self.colors['accent_red'])
            # Change logout button back to connect button
            self.connect_btn.config(state='normal', text="Connect", command=self.connect_broker,
                                   bg=self.colors['accent_blue'], activebackground=self.colors['accent_blue'])
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='disabled')
            self.manual_buy_btn.config(state='disabled')
            self.manual_sell_btn.config(state='disabled')
            
            # Clear credentials fields
            self.connection_vars['login_var'].set('')
            self.connection_vars['password_var'].set('')
            self.connection_vars['server_var'].set('')
            
            # Clear positions
            if hasattr(self, 'positions_tree'):
                for item in self.positions_tree.get_children():
                    self.positions_tree.delete(item)
            
            messagebox.showinfo("Success", "Logged out successfully")
            logging.info("User logged out")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error during logout: {str(e)}")
            logging.error(f"Logout error: {e}", exc_info=True)
    
    def connect_broker(self):
        """Connect to MT5 broker"""
        try:
            login = self.connection_vars['login_var'].get().strip()
            password = self.connection_vars['password_var'].get().strip()
            server = self.connection_vars['server_var'].get().strip()
            
            if not all([login, password, server]):
                messagebox.showerror("Error", "Please fill in all connection details")
                return
            
            # Disable connect button during connection attempt
            self.connect_btn.config(state='disabled', text="🔄 Connecting...")
            self.root.update()
            
            # Import MT5 to get detailed error messages
            import MetaTrader5 as mt5
            
            self.broker = MT5Broker(login, password, server)
            
            if self.broker.connect():
                # Save credentials for future use
                self.save_credentials(login, password, server)
                
                self.status_label.config(text="● Connected", fg=self.colors['accent_green'])
                self.header_status.config(text="● CONNECTED", fg=self.colors['accent_green'])
                # Change connect button to logout button
                self.connect_btn.config(state='normal', text="Logout", command=self.logout,
                                       bg=self.colors['accent_red'], activebackground=self.colors['accent_red'])
                self.start_btn.config(state='normal')
                self.manual_buy_btn.config(state='normal')
                self.manual_sell_btn.config(state='normal')
                
                # Enable common symbols in MT5 Market Watch
                self.enable_common_symbols()
                
                self.update_account_info()
                self.refresh_positions()
                # Load available symbols from MT5
                self.load_available_symbols()
                # Start real-time chart updates
                if hasattr(self, 'chart_symbol_var'):
                    self.update_price_chart()
                
                # Get account info for success message (only show if not auto-connected)
                if not hasattr(self, '_auto_connecting') or not self._auto_connecting:
                    account_info = self.broker.get_account_info()
                    if account_info:
                        messagebox.showinfo("Success", 
                            f"Connected to MT5 successfully!\n\n"
                            f"Credentials saved. You won't need to login again.\n\n"
                            f"Account: ${account_info.get('balance', 'N/A'):,.2f}\n"
                            f"Server: {server}")
                    else:
                        messagebox.showinfo("Success", 
                            "Connected to MT5 successfully!\n\n"
                            "Credentials saved. You won't need to login again.")
                
                self._auto_connecting = False
            else:
                self.status_label.config(text="● Connection Failed", fg=self.colors['accent_red'])
                self.header_status.config(text="● CONNECTION FAILED", fg=self.colors['accent_red'])
                self.connect_btn.config(state='normal', text="🔌 CONNECT TO MT5")
                
                # Get detailed error from MT5
                error_info = mt5.last_error()
                error_msg = str(error_info) if error_info else "Unknown error"
                
                detailed_msg = (
                    "Failed to connect to MT5.\n\n"
                    "Please check:\n"
                    "1. MetaTrader 5 terminal is installed\n"
                    "2. Login credentials are correct\n"
                    "3. Server name matches exactly (case-sensitive)\n"
                    "4. MT5 terminal is running on your computer\n"
                    "5. Account allows algorithmic trading\n\n"
                    f"Error details: {error_msg}"
                )
                
                messagebox.showerror("Connection Failed", detailed_msg)
                logging.error(f"MT5 connection failed: {error_msg}")
        except Exception as e:
            self.connect_btn.config(state='normal', text="🔌 CONNECT TO MT5")
            error_msg = f"Connection error: {str(e)}"
            messagebox.showerror("Error", error_msg)
            logging.error(f"Connection error: {e}", exc_info=True)
    
    def _validate_symbol(self, symbol: str) -> bool:
        """Validate symbol and try to enable it if needed"""
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Please connect to broker first")
            return False
        
        try:
            import MetaTrader5 as mt5
            
            # Check if symbol exists
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                # Try to find similar symbols
                similar = self.broker._find_similar_symbols(symbol) if hasattr(self.broker, '_find_similar_symbols') else []
                if similar:
                    msg = (f"Symbol '{symbol}' not found.\n\n"
                          f"Did you mean:\n" + "\n".join([f"  • {s}" for s in similar[:5]]) +
                          f"\n\nSelect from SYMBOLS tab or check symbol name.")
                else:
                    msg = (f"Symbol '{symbol}' not found.\n\n"
                          f"Please:\n"
                          f"1. Check symbol name (case-sensitive)\n"
                          f"2. Go to SYMBOLS tab to see available symbols\n"
                          f"3. Enable symbol in MT5 Market Watch if needed")
                messagebox.showerror("Symbol Not Found", msg)
                return False
            
            # Try to enable symbol if not visible
            if not symbol_info.visible:
                if mt5.symbol_select(symbol, True):
                    messagebox.showinfo("Symbol Enabled", f"Symbol '{symbol}' has been enabled in Market Watch.")
                else:
                    messagebox.showerror("Symbol Not Available", 
                                       f"Symbol '{symbol}' exists but cannot be enabled.\n\n"
                                       f"Please enable it manually in MT5 Market Watch:\n"
                                       f"1. Open MT5 terminal\n"
                                       f"2. Right-click in Market Watch\n"
                                       f"3. Select 'Show All Symbols'\n"
                                       f"4. Find '{symbol}' and enable it")
                    return False
            
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error validating symbol: {str(e)}")
            return False
    
    def manual_buy_order(self):
        """Place manual BUY order"""
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Please connect to broker first")
            return
        
        try:
            symbol = self.manual_symbol_var.get().strip().upper()
            volume = float(self.manual_volume_var.get())
            sl_str = self.manual_sl_var.get().strip()
            tp_str = self.manual_tp_var.get().strip()
            
            sl = float(sl_str) if sl_str else None
            tp = float(tp_str) if tp_str else None
            
            # Validate symbol first
            if not self._validate_symbol(symbol):
                return
            
            result, error = self.broker.place_order(symbol, 'BUY', volume, sl=sl, tp=tp, comment="Manual Buy")
            if result:
                messagebox.showinfo("Success", f"BUY order placed successfully!\nTicket: {result}")
                self.refresh_positions()
                logging.info(f"Manual BUY order: {symbol} {volume} lots")
            else:
                error_msg = error or "Failed to place BUY order. Please check your connection and try again."
                messagebox.showerror("Error", error_msg)
                # Check connection status (show dialog if connection lost)
                self.check_connection_status(show_dialog=True)
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Error placing order: {str(e)}")
            logging.error(f"Manual buy error: {e}", exc_info=True)
    
    def manual_sell_order(self):
        """Place manual SELL order"""
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Please connect to broker first")
            return
        
        try:
            symbol = self.manual_symbol_var.get().strip().upper()
            volume = float(self.manual_volume_var.get())
            sl_str = self.manual_sl_var.get().strip()
            tp_str = self.manual_tp_var.get().strip()
            
            sl = float(sl_str) if sl_str else None
            tp = float(tp_str) if tp_str else None
            
            # Validate symbol first
            if not self._validate_symbol(symbol):
                return
            
            result, error = self.broker.place_order(symbol, 'SELL', volume, sl=sl, tp=tp, comment="Manual Sell")
            if result:
                messagebox.showinfo("Success", f"SELL order placed successfully!\nTicket: {result}")
                self.refresh_positions()
                logging.info(f"Manual SELL order: {symbol} {volume} lots")
            else:
                error_msg = error or "Failed to place SELL order. Please check your connection and try again."
                messagebox.showerror("Error", error_msg)
                # Check connection status (show dialog if connection lost)
                self.check_connection_status(show_dialog=True)
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Error placing order: {str(e)}")
            logging.error(f"Manual sell error: {e}", exc_info=True)
    
    def refresh_positions(self):
        """Refresh and display open positions in trading tab"""
        if not self.broker or not self.broker.connected:
            return
        
        try:
            # Make sure positions tree exists
            if not hasattr(self, 'positions_tree') or not self.positions_tree:
                return
            
            # Clear existing items
            for item in self.positions_tree.get_children():
                self.positions_tree.delete(item)
            
            # Get positions from broker
            positions = self.broker.get_positions()
            
            if not positions:
                # Show empty message
                self.positions_tree.insert('', 'end', text='No positions', 
                                         values=('', '', '', '', '', '', ''))
                return
            
            # Display each position
            for pos in positions:
                ticket = pos['ticket']
                symbol = pos['symbol']
                pos_type = pos['type']
                volume = pos['volume']
                open_price = pos['price_open']
                current_price = pos['price_current']
                profit = pos['profit']
                
                profit_str = f"${profit:.2f}"
                profit_color = self.colors['accent_green'] if profit >= 0 else self.colors['accent_red']
                
                # Create close button frame
                item = self.positions_tree.insert('', 'end', text=str(ticket),
                                                 values=(symbol, pos_type, f"{volume:.2f}",
                                                        f"{open_price:.5f}", f"{current_price:.5f}",
                                                        profit_str, "Close"))
                
                # Configure row colors
                if profit >= 0:
                    self.positions_tree.set(item, 'Profit', profit_str)
                else:
                    self.positions_tree.set(item, 'Profit', profit_str)
            
            # Configure tags for profit colors
            self.positions_tree.tag_configure('profit_positive', foreground=self.colors['accent_green'])
            self.positions_tree.tag_configure('profit_negative', foreground=self.colors['accent_red'])
            
            # Bind double-click to close position
            self.positions_tree.bind('<Double-1>', self.on_position_double_click)
            
        except Exception as e:
            logging.error(f"Error refreshing positions: {e}", exc_info=True)
    
    def on_position_double_click(self, event):
        """Handle double-click on position to close it"""
        item = self.positions_tree.selection()[0] if self.positions_tree.selection() else None
        if not item:
            return
        
        ticket_str = self.positions_tree.item(item, 'text')
        if ticket_str and ticket_str.isdigit():
            ticket = int(ticket_str)
            self.close_position(ticket)
    
    def close_position(self, ticket: int):
        """Close a position by ticket"""
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Not connected to broker")
            return
        
        # Confirm before closing
        if not messagebox.askyesno("Confirm", f"Close position #{ticket}?"):
            return
        
        try:
            success, error = self.broker.close_position(ticket)
            if success:
                messagebox.showinfo("Success", f"Position #{ticket} closed successfully")
                self.refresh_positions()
                logging.info(f"Position {ticket} closed manually")
            else:
                error_msg = error or f"Failed to close position #{ticket}. Please try again."
                messagebox.showerror("Error", error_msg)
                # Check connection status (show dialog if connection lost)
                self.check_connection_status(show_dialog=True)
        except Exception as e:
            messagebox.showerror("Error", f"Error closing position: {str(e)}")
            logging.error(f"Close position error: {e}", exc_info=True)
    
    def check_connection_status(self, show_dialog=False):
        """Check if MT5 connection is still active and reconnect if needed"""
        if not self.broker:
            return False
        
        import MetaTrader5 as mt5
        
        # Check if MT5 terminal is still accessible
        terminal_info = mt5.terminal_info()
        if not terminal_info:
            # Connection lost - update UI
            if self.broker.connected:  # Only update if we thought we were connected
                self.broker.connected = False
                self.status_label.config(text="● Connection Lost", fg=self.colors['accent_red'])
                self.header_status.config(text="● CONNECTION LOST", fg=self.colors['accent_red'])
                self.manual_buy_btn.config(state='disabled')
                self.manual_sell_btn.config(state='disabled')
                if hasattr(self, 'start_btn'):
                    self.start_btn.config(state='disabled')
                
                # Only show dialog if explicitly requested (e.g., after order failure)
                if show_dialog and self.has_saved_credentials():
                    if messagebox.askyesno("Connection Lost", 
                        "MT5 terminal connection lost.\n\n"
                        "Please ensure MT5 terminal is running.\n\n"
                        "Would you like to reconnect automatically?"):
                        self.auto_connect()
                        return True
            
            return False
        
        # Check if we can get account info
        try:
            account_info = self.broker.get_account_info()
            if account_info:
                if not self.broker.connected:
                    # Reconnected!
                    self.broker.connected = True
                    self.status_label.config(text="● Connected", fg=self.colors['accent_green'])
                    self.header_status.config(text="● CONNECTED", fg=self.colors['accent_green'])
                    self.manual_buy_btn.config(state='normal')
                    self.manual_sell_btn.config(state='normal')
                    if hasattr(self, 'start_btn'):
                        self.start_btn.config(state='normal')
                return True
            else:
                if self.broker.connected:
                    self.broker.connected = False
                    self.status_label.config(text="● Connection Lost", fg=self.colors['accent_red'])
                return False
        except:
            if self.broker.connected:
                self.broker.connected = False
                self.status_label.config(text="● Connection Lost", fg=self.colors['accent_red'])
            return False
    
    def get_strategy(self):
        """Get strategy instance"""
        strategy_name = self.strategy_var.get()
        params = {key: var.get() for key, var in self.param_vars.items()}
        
        if strategy_name == "ICT Advanced":
            return ICTAdvancedStrategy(params)
        elif strategy_name == "Professional Elite":
            return ProfessionalEliteStrategy(params)
        elif strategy_name == "Advanced Multi-Timeframe":
            params.setdefault('higher_tf_period', 60)
            params.setdefault('lower_tf_period', 15)
            return AdvancedMultiTimeframeStrategy(params)
        elif strategy_name == "Moving Average Crossover":
            return MovingAverageCrossover(params)
        else:
            return RSIStrategy(params)
    
    def start_trading(self):
        """Start trading"""
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Please connect to broker first")
            return
        
        try:
            strategy = self.get_strategy()
            account_info = self.broker.get_account_info()
            initial_balance = account_info['balance'] if account_info else Config.ACCOUNT_BALANCE
            
            risk_manager = RiskManager(
                account_balance=initial_balance,
                risk_per_trade=self.risk_vars.get('risk_per_trade', tk.DoubleVar(value=0.02)).get(),
                max_positions=int(self.risk_vars.get('max_positions', tk.DoubleVar(value=3)).get()),
                max_daily_loss=self.risk_vars.get('max_daily_loss', tk.DoubleVar(value=0.05)).get(),
                max_drawdown=self.risk_vars.get('max_drawdown', tk.DoubleVar(value=0.15)).get(),
                use_kelly=True, kelly_fraction=0.25
            )
            
            self.engine = AdvancedTradingEngine(self.broker, strategy, risk_manager)
            
            if self.engine.start():
                self.is_running = True
                self.start_btn.config(state='disabled')
                self.stop_btn.config(state='normal')
                self.header_status.config(text="● TRADING", fg=self.colors['accent_green'])
                
                self.trading_thread = threading.Thread(target=self.trading_loop, daemon=True)
                self.trading_thread.start()
                
                messagebox.showinfo("Success", "Trading started!")
            else:
                messagebox.showerror("Error", "Failed to start trading engine")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")
            logging.error(f"Error starting trading: {e}", exc_info=True)
    
    def trading_loop(self):
        """Trading loop"""
        while self.is_running and self.engine:
            try:
                self.engine.run_cycle()
                import time
                time.sleep(1)
            except Exception as e:
                logging.error(f"Error in trading loop: {e}", exc_info=True)
                break
    
    def stop_trading(self):
        """Stop trading"""
        self.is_running = False
        if self.engine:
            self.engine.stop()
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.header_status.config(text="● READY", fg=self.colors['accent_cyan'])
        messagebox.showinfo("Info", "Trading stopped")
    
    def apply_parameters(self):
        """Apply strategy parameters"""
        if self.engine and self.is_running:
            strategy = self.get_strategy()
            self.engine.strategy = strategy
            messagebox.showinfo("Success", "Parameters applied!")
        else:
            messagebox.showinfo("Info", "Parameters saved. Will apply when trading starts.")
    
    def update_display(self):
        """Update display - optimized for real-time performance"""
        if self.broker:
            # Check connection status periodically (silent check)
            if self.check_connection_status(show_dialog=False):
                self.update_account_info()
                self.refresh_positions()
                self.update_metrics()
                self.update_charts()  # Charts update faster internally
            # If connection lost, UI is already updated by check_connection_status
        
        # Update more frequently for real-time feel
        self.root.after(1000, self.update_display)  # 1 second for UI updates
    
    def update_account_info(self):
        """Update account information"""
        if not self.broker or not self.broker.connected:
            return
        
        try:
            account_info = self.broker.get_account_info()
            if account_info:
                info_text = f"""Balance: ${account_info['balance']:,.2f}
Equity: ${account_info['equity']:,.2f}
Margin: ${account_info['margin']:,.2f}
Free Margin: ${account_info['free_margin']:,.2f}
Margin Level: {account_info['margin_level']:.2f}%
Profit: ${account_info['profit']:,.2f}"""
                
                self.account_info_text.config(state='normal')
                self.account_info_text.delete('1.0', 'end')
                self.account_info_text.insert('1.0', info_text)
                self.account_info_text.config(state='disabled')
        except Exception as e:
            logging.error(f"Error updating account info: {e}")
    
    def update_positions(self):
        """Update positions in dashboard (legacy method, now uses refresh_positions)"""
        # This method is kept for backward compatibility with dashboard
        # The trading tab uses refresh_positions which is more comprehensive
        if not self.broker or not self.broker.connected:
            return
        
        try:
            # Try to get positions from broker directly
            positions = self.broker.get_positions()
            
            # Update dashboard tree if it exists
            dashboard_tree = None
            try:
                # Try to find dashboard positions tree
                if hasattr(self, 'positions_tree') and self.positions_tree:
                    dashboard_tree = self.positions_tree
            except:
                pass
            
            if dashboard_tree:
                for item in dashboard_tree.get_children():
                    dashboard_tree.delete(item)
                
                for pos in positions:
                    ticket = pos['ticket']
                    profit = pos['profit']
                    profit_color = self.colors['accent_green'] if profit >= 0 else self.colors['accent_red']
                    dashboard_tree.insert('', 'end', text=str(ticket),
                                          values=(pos.get('symbol', ''),
                                                 pos.get('type', ''),
                                                 pos.get('volume', 0),
                                                 f"${profit:.2f}"),
                                          tags=('profit',))
                    dashboard_tree.tag_configure('profit', foreground=profit_color)
        except Exception as e:
            logging.error(f"Error updating positions: {e}")
    
    def update_metrics(self):
        """Update key metrics"""
        if not self.engine:
            return
        
        try:
            status = self.engine.get_status()
            account_info = self.broker.get_account_info() if self.broker else {}
            
            self.metric_labels['account_balance'].config(text=f"${account_info.get('balance', 0):,.2f}")
            self.metric_labels['equity'].config(text=f"${account_info.get('equity', 0):,.2f}")
            
            profit = account_info.get('profit', 0)
            profit_color = self.colors['accent_green'] if profit >= 0 else self.colors['accent_red']
            self.metric_labels['profit_loss'].config(text=f"${profit:,.2f}", fg=profit_color)
            
            self.metric_labels['open_positions'].config(text=str(status.get('positions_count', 0)))
            
            perf_metrics = status.get('performance_metrics', {})
            self.metric_labels['win_rate'].config(text=f"{perf_metrics.get('win_rate_pct', 0):.1f}%")
            self.metric_labels['sharpe_ratio'].config(text=f"{perf_metrics.get('sharpe_ratio', 0):.2f}")
        except Exception as e:
            logging.error(f"Error updating metrics: {e}")
    
    def update_charts(self):
        """Update charts with premium styling - optimized for real-time"""
        try:
            # Update equity chart
            if self.broker and self.broker.connected:
                account_info = self.broker.get_account_info()
                if account_info:
                    equity = account_info.get('equity', 0)
                    
                    if equity > 0:
                        self.equity_history.append((datetime.now(), equity))
                        if len(self.equity_history) > 200:
                            self.equity_history.pop(0)
                        
                        if self.equity_history:
                            times = [t[0] for t in self.equity_history]
                            equities = [t[1] for t in self.equity_history]
                            
                            self.equity_ax.clear()
                            self.equity_ax.plot(times, equities, color=self.colors['accent_cyan'],
                                              linewidth=2.5, alpha=0.9)
                            self.equity_ax.fill_between(times, equities, alpha=0.2, color=self.colors['accent_cyan'])
                            self.equity_ax.set_facecolor('#0f172a')
                            self.equity_ax.tick_params(colors=self.colors['text_secondary'], labelsize=9)
                            self.equity_ax.set_xlabel('Time', color=self.colors['text_secondary'], fontsize=10)
                            self.equity_ax.set_ylabel('Equity ($)', color=self.colors['text_secondary'], fontsize=10)
                            self.equity_ax.grid(True, alpha=0.2, color=self.colors['border'])
                            self.equity_ax.spines['bottom'].set_color(self.colors['border'])
                            self.equity_ax.spines['top'].set_color(self.colors['border'])
                            self.equity_ax.spines['right'].set_color(self.colors['border'])
                            self.equity_ax.spines['left'].set_color(self.colors['border'])
                            self.equity_canvas.draw_idle()  # Use draw_idle for better performance
            
            # Update price chart in background thread
            if self.broker and self.broker.connected:
                self.update_price_chart_async()
                
        except Exception as e:
            logging.error(f"Error updating charts: {e}")
    
    def update_price_chart_async(self):
        """Update price chart asynchronously to avoid blocking"""
        if not hasattr(self, 'chart_symbol_var'):
            return
        
        symbol = self.chart_symbol_var.get().strip().upper()
        if not symbol:
            return
        
        # Check if enough time has passed since last update
        current_time = datetime.now()
        if symbol in self.last_chart_update:
            time_diff = (current_time - self.last_chart_update[symbol]).total_seconds() * 1000
            if time_diff < self.chart_update_interval:
                return
        
        # Update in thread to avoid blocking UI
        threading.Thread(target=self._fetch_and_update_price_chart, args=(symbol,), daemon=True).start()
    
    def _fetch_and_update_price_chart(self, symbol: str):
        """Fetch price data and update chart (runs in background thread)"""
        try:
            if not self.broker or not self.broker.connected:
                return
            
            # Ensure symbol is selected in MT5 before getting rates
            try:
                import MetaTrader5 as mt5
                symbol_info = mt5.symbol_info(symbol)
                if symbol_info:
                    if not symbol_info.visible:
                        mt5.symbol_select(symbol, True)
                else:
                    # Symbol doesn't exist, try to find similar
                    logging.warning(f"Symbol {symbol} not found, skipping chart update")
                    return
            except Exception as e:
                logging.debug(f"Error selecting symbol {symbol}: {e}")
            
            # Get recent price data with error handling
            rates = self.broker.get_rates(symbol, 1, self.max_candles)  # M1 timeframe
            if rates is None or len(rates) == 0:
                # Try with smaller count if initial request fails
                rates = self.broker.get_rates(symbol, 1, min(100, self.max_candles))
                if rates is None or len(rates) == 0:
                    logging.debug(f"No rates data available for {symbol}")
                    return
            
            # Update chart data
            with self.chart_lock:
                self.price_data[symbol] = rates
                self.last_chart_update[symbol] = datetime.now()
            
            # Update chart on main thread
            self.root.after(0, self._draw_price_chart, symbol, rates)
            
        except Exception as e:
            logging.error(f"Error fetching price data for {symbol}: {e}")
    
    def _draw_price_chart(self, symbol: str, rates: pd.DataFrame):
        """Draw price chart on main thread"""
        try:
            if len(rates) == 0:
                return
            
            # Clear and prepare
            self.price_ax.clear()
            
            # Convert time to datetime if needed
            if 'time' in rates.columns:
                times = pd.to_datetime(rates['time'])
            else:
                times = rates.index
            
            # Get OHLC data
            opens = rates['open'].values
            highs = rates['high'].values
            lows = rates['low'].values
            closes = rates['close'].values
            
            # Draw candlesticks
            for i in range(len(rates)):
                color = self.colors['accent_green'] if closes[i] >= opens[i] else self.colors['accent_red']
                
                # Draw wick
                self.price_ax.plot([i, i], [lows[i], highs[i]], color=color, linewidth=0.8, alpha=0.8)
                
                # Draw body
                body_bottom = min(opens[i], closes[i])
                body_top = max(opens[i], closes[i])
                body_height = body_top - body_bottom
                
                if body_height > 0:
                    rect = Rectangle((i - 0.3, body_bottom), 0.6, body_height,
                                   facecolor=color, edgecolor=color, alpha=0.8)
                    self.price_ax.add_patch(rect)
                else:
                    # Doji
                    self.price_ax.plot([i - 0.3, i + 0.3], [opens[i], opens[i]], 
                                      color=color, linewidth=1.5)
            
            # Add current price line
            if len(closes) > 0:
                current_price = closes[-1]
                self.price_ax.axhline(y=current_price, color=self.colors['accent_cyan'], 
                                     linestyle='--', linewidth=1, alpha=0.5, label=f'Current: {current_price:.5f}')
            
            # If ICT strategy is active, add ICT patterns
            if hasattr(self, 'engine') and self.engine and hasattr(self.engine, 'strategy'):
                strategy = self.engine.strategy
                if hasattr(strategy, 'name') and 'ICT' in strategy.name:
                    self._draw_ict_patterns(rates)
            
            # Formatting
            self.price_ax.set_facecolor('#0f172a')
            self.price_ax.tick_params(colors=self.colors['text_secondary'], labelsize=8)
            self.price_ax.set_xlabel('Time', color=self.colors['text_secondary'], fontsize=9)
            self.price_ax.set_ylabel('Price', color=self.colors['text_secondary'], fontsize=9)
            self.price_ax.set_title(f'{symbol} - Real-Time Chart', 
                                   color=self.colors['text_primary'], fontsize=11, fontweight='bold')
            self.price_ax.grid(True, alpha=0.15, color=self.colors['border'], linestyle='--')
            
            # Format x-axis to show time
            if len(times) > 0:
                # Show only some labels to avoid crowding
                step = max(1, len(times) // 10)
                self.price_ax.set_xticks(range(0, len(times), step))
                if hasattr(times, 'iloc'):
                    self.price_ax.set_xticklabels([t.strftime('%H:%M') for t in times[::step]], 
                                                 rotation=45, ha='right', fontsize=7)
            
            self.price_ax.spines['bottom'].set_color(self.colors['border'])
            self.price_ax.spines['top'].set_color(self.colors['border'])
            self.price_ax.spines['right'].set_color(self.colors['border'])
            self.price_ax.spines['left'].set_color(self.colors['border'])
            
            # Use draw_idle for non-blocking updates
            self.price_canvas.draw_idle()
            
            # Limit redraws for smooth performance
            self.root.update_idletasks()
            
        except Exception as e:
            logging.error(f"Error drawing price chart: {e}", exc_info=True)
    
    def _draw_ict_patterns(self, rates: pd.DataFrame):
        """Draw ICT patterns on chart (FVG, Order Blocks, etc.)"""
        try:
            # This would require access to strategy's detected patterns
            # For now, we'll add basic support
            if len(rates) < 10:
                return
            
            # Draw premium/discount zones
            high = rates['high'].max()
            low = rates['low'].min()
            range_size = high - low
            
            premium_level = low + (range_size * 0.618)
            discount_level = low + (range_size * 0.382)
            
            # Premium zone
            self.price_ax.axhspan(premium_level, high, alpha=0.1, 
                                 color=self.colors['accent_red'], label='Premium')
            
            # Discount zone
            self.price_ax.axhspan(low, discount_level, alpha=0.1, 
                                color=self.colors['accent_green'], label='Discount')
            
            # Draw zones labels
            self.price_ax.text(len(rates) * 0.95, premium_level, 'Premium', 
                             color=self.colors['accent_red'], fontsize=7, alpha=0.7,
                             verticalalignment='center')
            self.price_ax.text(len(rates) * 0.95, discount_level, 'Discount', 
                             color=self.colors['accent_green'], fontsize=7, alpha=0.7,
                             verticalalignment='center')
            
        except Exception as e:
            logging.error(f"Error drawing ICT patterns: {e}")
    
    def enable_common_symbols(self):
        """Enable common trading symbols in MT5 Market Watch"""
        if not self.broker or not self.broker.connected:
            return
        
        try:
            import MetaTrader5 as mt5
            
            enabled_count = 0
            for symbol in self.common_forex_pairs[:10]:  # Enable top 10 common pairs
                try:
                    symbol_info = mt5.symbol_info(symbol)
                    if symbol_info:
                        if not symbol_info.visible:
                            if mt5.symbol_select(symbol, True):
                                enabled_count += 1
                                logging.debug(f"Enabled symbol: {symbol}")
                    else:
                        # Try alternative names
                        for alt in [symbol + '.m', symbol + '.', symbol + 'M']:
                            alt_info = mt5.symbol_info(alt)
                            if alt_info:
                                if not alt_info.visible:
                                    if mt5.symbol_select(alt, True):
                                        enabled_count += 1
                                        logging.debug(f"Enabled symbol: {alt}")
                                break
                except:
                    continue
            
            if enabled_count > 0:
                logging.info(f"Enabled {enabled_count} common symbols in MT5 Market Watch")
        except Exception as e:
            logging.debug(f"Error enabling common symbols: {e}")
    
    def load_available_symbols(self):
        """Load available symbols from MT5 broker"""
        try:
            if self.broker and self.broker.connected:
                # Get all symbols from MT5
                symbols = self.broker.get_forex_symbols()
                if symbols:
                    self.available_symbols = symbols
                    # Combine with common pairs and remove duplicates
                    all_symbols = sorted(list(set(self.common_forex_pairs + symbols)))
                    
                    # Update comboboxes
                    if hasattr(self, 'manual_symbol_combo'):
                        self.manual_symbol_combo['values'] = all_symbols
                    if hasattr(self, 'chart_symbol_combo'):
                        self.chart_symbol_combo['values'] = all_symbols
                    if hasattr(self, 'backtest_symbol_combo'):
                        self.backtest_symbol_combo['values'] = all_symbols
                    
                    # Update listbox
                    if hasattr(self, 'symbols_listbox'):
                        self.update_symbols_listbox(all_symbols)
                    
                    logging.info(f"Loaded {len(all_symbols)} symbols from MT5")
                else:
                    # Fallback to common pairs
                    if hasattr(self, 'manual_symbol_combo'):
                        self.manual_symbol_combo['values'] = self.common_forex_pairs
                    if hasattr(self, 'chart_symbol_combo'):
                        self.chart_symbol_combo['values'] = self.common_forex_pairs
                    if hasattr(self, 'backtest_symbol_combo'):
                        self.backtest_symbol_combo['values'] = self.common_forex_pairs
                    if hasattr(self, 'symbols_listbox'):
                        self.update_symbols_listbox(self.common_forex_pairs)
        except Exception as e:
            logging.error(f"Error loading symbols: {e}")
            # Fallback to common pairs
            if hasattr(self, 'manual_symbol_combo'):
                self.manual_symbol_combo['values'] = self.common_forex_pairs
            if hasattr(self, 'chart_symbol_combo'):
                self.chart_symbol_combo['values'] = self.common_forex_pairs
            if hasattr(self, 'backtest_symbol_combo'):
                self.backtest_symbol_combo['values'] = self.common_forex_pairs
    
    def on_symbol_selected(self, source: str):
        """Handle symbol selection"""
        if source == 'chart':
            # Update chart immediately when symbol changes
            self.update_price_chart()
        elif source == 'manual':
            # Symbol selected for manual trading
            pass
    
    def filter_symbols(self, *args):
        """Filter symbols based on search"""
        search_term = self.symbol_search_var.get().upper()
        if not search_term:
            symbols_to_show = self.available_symbols if self.available_symbols else self.common_forex_pairs
        else:
            all_symbols = self.available_symbols if self.available_symbols else self.common_forex_pairs
            symbols_to_show = [s for s in all_symbols if search_term in s.upper()]
        
        self.update_symbols_listbox(symbols_to_show)
    
    def update_symbols_listbox(self, symbols):
        """Update symbols listbox"""
        if hasattr(self, 'symbols_listbox'):
            self.symbols_listbox.delete(0, tk.END)
            for symbol in symbols:
                self.symbols_listbox.insert(tk.END, symbol)
    
    def on_symbol_listbox_select(self, event):
        """Handle symbol selection from listbox"""
        selection = self.symbols_listbox.curselection()
        if selection:
            symbol = self.symbols_listbox.get(selection[0])
            self.selected_symbol_for_info = symbol  # Store for enable button
            
            # Update manual trading symbol
            if hasattr(self, 'manual_symbol_var'):
                self.manual_symbol_var.set(symbol)
                # Update combobox if it exists
                if hasattr(self, 'manual_symbol_combo'):
                    self.manual_symbol_combo.set(symbol)
            # Update chart symbol
            if hasattr(self, 'chart_symbol_var'):
                self.chart_symbol_var.set(symbol)
                if hasattr(self, 'chart_symbol_combo'):
                    self.chart_symbol_combo.set(symbol)
                self.update_price_chart()
            
            # Show symbol info
            self.show_symbol_info(symbol)
            
            # Enable/disable the enable button
            if hasattr(self, 'enable_symbol_btn'):
                if self.broker and self.broker.connected:
                    try:
                        import MetaTrader5 as mt5
                        symbol_info = mt5.symbol_info(symbol)
                        if symbol_info:
                            if symbol_info.visible:
                                self.enable_symbol_btn.config(state='disabled', text="✓ Enabled")
                            else:
                                self.enable_symbol_btn.config(state='normal', text="Enable in MT5")
                        else:
                            self.enable_symbol_btn.config(state='disabled', text="Not Available")
                    except:
                        self.enable_symbol_btn.config(state='disabled')
                else:
                    self.enable_symbol_btn.config(state='disabled')
    
    def enable_selected_symbol(self):
        """Enable selected symbol in MT5 Market Watch"""
        if not hasattr(self, 'selected_symbol_for_info'):
            return
        
        symbol = self.selected_symbol_for_info
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Please connect to broker first")
            return
        
        try:
            import MetaTrader5 as mt5
            symbol_info = mt5.symbol_info(symbol)
            
            if symbol_info is None:
                messagebox.showerror("Error", f"Symbol '{symbol}' does not exist in MT5")
                return
            
            if symbol_info.visible:
                messagebox.showinfo("Info", f"Symbol '{symbol}' is already enabled in Market Watch")
                return
            
            # Try to enable
            if mt5.symbol_select(symbol, True):
                messagebox.showinfo("Success", f"Symbol '{symbol}' has been enabled in MT5 Market Watch!")
                # Refresh symbol info
                self.show_symbol_info(symbol)
                if hasattr(self, 'enable_symbol_btn'):
                    self.enable_symbol_btn.config(state='disabled', text="✓ Enabled")
            else:
                error = mt5.last_error()
                messagebox.showerror("Error", 
                    f"Failed to enable symbol '{symbol}'.\n\n"
                    f"Error: {error}\n\n"
                    f"Please enable it manually in MT5:\n"
                    f"1. Open MT5 terminal\n"
                    f"2. Right-click in Market Watch\n"
                    f"3. Select 'Show All Symbols'\n"
                    f"4. Find '{symbol}' and enable it")
        except Exception as e:
            messagebox.showerror("Error", f"Error enabling symbol: {str(e)}")
    
    def show_symbol_info(self, symbol: str):
        """Show detailed information about selected symbol"""
        try:
            if not self.broker or not self.broker.connected:
                if hasattr(self, 'symbol_info_label'):
                    self.symbol_info_label.config(text=f"Symbol: {symbol}\nConnect to broker to view details")
                return
            
            import MetaTrader5 as mt5
            symbol_info = mt5.symbol_info(symbol)
            
            if symbol_info and hasattr(self, 'symbol_info_label'):
                # Try to enable symbol if not visible
                if not symbol_info.visible:
                    mt5.symbol_select(symbol, True)
                    symbol_info = mt5.symbol_info(symbol)  # Refresh info
                
                price_info = self.broker.get_current_price(symbol)
                status = "✓ Available" if symbol_info.visible else "⚠ Not Enabled"
                
                info_text = f"""Symbol: {symbol} [{status}]
Description: {symbol_info.description}
Currency Base: {symbol_info.currency_base} | Currency Profit: {symbol_info.currency_profit}
Point: {symbol_info.point} | Digits: {symbol_info.digits}
Trade Mode: {symbol_info.trade_mode}
Volume Min: {symbol_info.volume_min} | Volume Max: {symbol_info.volume_max} | Volume Step: {symbol_info.volume_step}"""
                
                if price_info:
                    info_text += f"""
Current Bid: {price_info['bid']:.5f} | Ask: {price_info['ask']:.5f}
Spread: {price_info['spread']:.5f} ({price_info['spread']/symbol_info.point:.1f} points)"""
                else:
                    info_text += "\n⚠ Price data not available"
                
                self.symbol_info_label.config(text=info_text)
            elif hasattr(self, 'symbol_info_label'):
                # Try to find similar symbols
                similar = []
                if hasattr(self.broker, '_find_similar_symbols'):
                    similar = self.broker._find_similar_symbols(symbol)
                
                if similar:
                    info_text = f"Symbol '{symbol}' not found.\n\nSimilar symbols:\n" + "\n".join([f"  • {s}" for s in similar[:5]])
                else:
                    info_text = f"Symbol '{symbol}' not found.\n\nCheck SYMBOLS tab for available symbols."
                self.symbol_info_label.config(text=info_text)
        except Exception as e:
            if hasattr(self, 'symbol_info_label'):
                self.symbol_info_label.config(text=f"Error loading symbol info: {str(e)}")
    
    def update_price_chart(self):
        """Manually trigger price chart update"""
        if hasattr(self, 'chart_symbol_var'):
            symbol = self.chart_symbol_var.get().strip().upper()
            if symbol and self.broker and self.broker.connected:
                self._fetch_and_update_price_chart(symbol)
    
    def update_time(self):
        """Update time"""
        self.time_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.root.after(1000, self.update_time)
    
    def edit_strategy_file(self):
        """Open strategy file"""
        strategy_name = self.strategy_var.get()
        file_map = {
            "ICT Advanced": "strategies/ict_advanced_strategy.py",
            "Professional Elite": "strategies/professional_elite_strategy.py",
            "Advanced Multi-Timeframe": "strategies/advanced_multi_timeframe.py",
            "Moving Average Crossover": "strategies/moving_average_crossover.py",
            "RSI Strategy": "strategies/rsi_strategy.py"
        }
        
        file_path = file_map.get(strategy_name, "strategies/")
        if os.path.exists(file_path):
            os.startfile(file_path)
        else:
            messagebox.showerror("Error", f"File not found: {file_path}")
    
    def edit_config_file(self):
        """Open config file"""
        if os.path.exists("config.py"):
            os.startfile("config.py")
    
    def view_performance(self):
        """View performance report"""
        if not self.engine:
            messagebox.showinfo("Info", "Start trading first")
            return
        
        try:
            report = self.engine.get_performance_report()
            self.perf_text.config(state='normal')
            self.perf_text.delete('1.0', 'end')
            self.perf_text.insert('1.0', report)
            self.perf_text.config(state='disabled')
            self.notebook.select(2)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")
    
    def export_logs(self):
        """Export logs"""
        filename = filedialog.asksaveasfilename(defaultextension=".txt",
                                               filetypes=[("Text files", "*.txt")])
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(self.log_text.get('1.0', 'end'))
                messagebox.showinfo("Success", f"Logs exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error: {str(e)}")
    
    def save_settings(self):
        """Save settings"""
        messagebox.showinfo("Success", "Settings saved!")
    
    def on_closing(self):
        """Handle window closing"""
        if self.is_running:
            if messagebox.askokcancel("Quit", "Trading is running. Stop and quit?"):
                self.stop_trading()
                self.root.destroy()
        else:
            self.root.destroy()

def main():
    """Main entry point"""
    root = tk.Tk()
    app = UltraProfessionalTradingGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()

