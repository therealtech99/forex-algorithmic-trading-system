"""
Professional Forex Trading GUI Application
Advanced desktop interface with modern design, real-time charts, and comprehensive features
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import logging
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy
from strategies.moving_average_crossover import MovingAverageCrossover
from strategies.rsi_strategy import RSIStrategy
from strategies.professional_elite_strategy import ProfessionalEliteStrategy
from risk_manager import RiskManager
from advanced_trading_engine import AdvancedTradingEngine
from monitoring.dashboard import TradingDashboard
from utils.performance_analytics import PerformanceAnalytics

class ProfessionalTradingGUI:
    """Professional Trading GUI with advanced features"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Forex Trading System v3.0")
        self.root.geometry("1400x900")
        self.root.configure(bg='#1a1a1a')
        
        # Trading components
        self.broker = None
        self.engine = None
        self.dashboard = None
        self.is_running = False
        self.trading_thread = None
        self.update_thread = None
        
        # Data storage
        self.equity_history = []
        self.trade_history = []
        self.price_data = {}
        
        # Setup logging
        self.setup_logging()
        
        # Create GUI
        self.create_widgets()
        
        # Start update loop
        self.update_display()
    
    def setup_logging(self):
        """Setup logging to display in GUI"""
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
                    # Keep only last 500 lines
                    lines = int(self.text_widget.index('end-1c').split('.')[0])
                    if lines > 500:
                        self.text_widget.delete('1.0', f'{lines-500}.0')
                    self.text_widget.config(state='disabled')
                except:
                    pass
        
        self.log_handler = GUILogHandler(None)
        self.log_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logging.getLogger().addHandler(self.log_handler)
        logging.getLogger().setLevel(logging.INFO)
    
    def create_widgets(self):
        """Create all GUI widgets with professional design"""
        # Modern color scheme
        self.colors = {
            'bg': '#1a1a1a',
            'panel': '#252525',
            'accent': '#00d4ff',
            'success': '#00ff88',
            'danger': '#ff4444',
            'warning': '#ffaa00',
            'text': '#ffffff',
            'text_secondary': '#b0b0b0',
            'border': '#3a3a3a'
        }
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        self.configure_styles(style)
        
        # Main container with notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_trading_tab()
        self.create_strategy_tab()
        self.create_analytics_tab()
        self.create_settings_tab()
        
        # Status bar
        self.create_status_bar()
        
        # Menu bar
        self.create_menu()
    
    def configure_styles(self, style):
        """Configure modern styles"""
        style.configure('Title.TLabel', font=('Segoe UI', 18, 'bold'),
                       background=self.colors['bg'], foreground=self.colors['accent'])
        style.configure('Header.TLabel', font=('Segoe UI', 12, 'bold'),
                       background=self.colors['panel'], foreground=self.colors['text'])
        style.configure('Metric.TLabel', font=('Segoe UI', 11),
                       background=self.colors['panel'], foreground=self.colors['text'])
        style.configure('Value.TLabel', font=('Segoe UI', 14, 'bold'),
                       background=self.colors['panel'], foreground=self.colors['success'])
    
    def create_dashboard_tab(self):
        """Create main dashboard tab"""
        dashboard_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(dashboard_frame, text='📊 Dashboard')
        
        # Top section - Key metrics
        metrics_frame = tk.Frame(dashboard_frame, bg=self.colors['panel'], relief='flat', bd=1)
        metrics_frame.pack(fill='x', padx=10, pady=10)
        
        metrics = [
            ('Balance', 'balance', '$0.00'),
            ('Equity', 'equity', '$0.00'),
            ('Profit', 'profit', '$0.00'),
            ('Positions', 'positions', '0'),
            ('Win Rate', 'win_rate', '0%'),
            ('Sharpe Ratio', 'sharpe', '0.00')
        ]
        
        self.metric_labels = {}
        for i, (label, key, default) in enumerate(metrics):
            frame = tk.Frame(metrics_frame, bg=self.colors['panel'])
            frame.grid(row=0, column=i, padx=15, pady=10, sticky='nsew')
            
            tk.Label(frame, text=label, font=('Segoe UI', 9),
                    bg=self.colors['panel'], fg=self.colors['text_secondary']).pack()
            value_label = tk.Label(frame, text=default, font=('Segoe UI', 16, 'bold'),
                                 bg=self.colors['panel'], fg=self.colors['success'])
            value_label.pack()
            self.metric_labels[key] = value_label
        
        metrics_frame.columnconfigure(tuple(range(len(metrics))), weight=1)
        
        # Middle section - Charts and info
        middle_frame = tk.Frame(dashboard_frame, bg=self.colors['bg'])
        middle_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left - Equity chart
        chart_frame = tk.LabelFrame(middle_frame, text="Equity Curve", bg=self.colors['panel'],
                                   fg=self.colors['text'], font=('Segoe UI', 10, 'bold'))
        chart_frame.pack(side='left', fill='both', expand=True, padx=5)
        
        self.equity_fig = Figure(figsize=(8, 4), facecolor=self.colors['panel'])
        self.equity_ax = self.equity_fig.add_subplot(111, facecolor='#1e1e1e')
        self.equity_ax.tick_params(colors=self.colors['text'])
        self.equity_ax.set_xlabel('Time', color=self.colors['text'])
        self.equity_ax.set_ylabel('Equity ($)', color=self.colors['text'])
        self.equity_canvas = FigureCanvasTkAgg(self.equity_fig, chart_frame)
        self.equity_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Right - Account info and positions
        right_panel = tk.Frame(middle_frame, bg=self.colors['bg'])
        right_panel.pack(side='right', fill='both', padx=5)
        
        # Account info
        account_frame = tk.LabelFrame(right_panel, text="Account Information", bg=self.colors['panel'],
                                     fg=self.colors['text'], font=('Segoe UI', 10, 'bold'))
        account_frame.pack(fill='x', pady=(0, 5))
        
        self.account_info_text = tk.Text(account_frame, height=8, width=35, bg='#1e1e1e',
                                         fg=self.colors['success'], font=('Consolas', 9),
                                         relief='flat', borderwidth=0)
        self.account_info_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.account_info_text.insert('1.0', 'Not connected')
        self.account_info_text.config(state='disabled')
        
        # Positions
        positions_frame = tk.LabelFrame(right_panel, text="Open Positions", bg=self.colors['panel'],
                                       fg=self.colors['text'], font=('Segoe UI', 10, 'bold'))
        positions_frame.pack(fill='both', expand=True)
        
        # Positions treeview
        pos_tree = ttk.Treeview(positions_frame, columns=('Symbol', 'Type', 'Volume', 'Profit'),
                               show='tree headings', height=8)
        pos_tree.heading('#0', text='Ticket')
        pos_tree.heading('Symbol', text='Symbol')
        pos_tree.heading('Type', text='Type')
        pos_tree.heading('Volume', text='Volume')
        pos_tree.heading('Profit', text='Profit')
        pos_tree.column('#0', width=80)
        pos_tree.column('Symbol', width=80)
        pos_tree.column('Type', width=60)
        pos_tree.column('Volume', width=80)
        pos_tree.column('Profit', width=100)
        pos_tree.pack(fill='both', expand=True, padx=5, pady=5)
        self.positions_tree = pos_tree
        
        # Bottom - Logs
        logs_frame = tk.LabelFrame(dashboard_frame, text="Trading Logs", bg=self.colors['panel'],
                                  fg=self.colors['text'], font=('Segoe UI', 10, 'bold'))
        logs_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(logs_frame, height=8, bg='#1e1e1e',
                                                  fg=self.colors['success'], font=('Consolas', 9),
                                                  relief='flat', borderwidth=0)
        self.log_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.log_handler.text_widget = self.log_text
    
    def create_trading_tab(self):
        """Create trading control tab"""
        trading_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(trading_frame, text='🎯 Trading')
        
        # Left panel - Connection and control
        left_panel = tk.Frame(trading_frame, bg=self.colors['bg'])
        left_panel.pack(side='left', fill='both', padx=10, pady=10)
        
        # Connection section
        conn_frame = tk.LabelFrame(left_panel, text="MT5 Connection", bg=self.colors['panel'],
                                  fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        conn_frame.pack(fill='x', pady=5)
        
        fields = [
            ('MT5 Login:', 'login_var'),
            ('Password:', 'password_var'),
            ('Server:', 'server_var')
        ]
        
        self.connection_vars = {}
        for i, (label, var_name) in enumerate(fields):
            tk.Label(conn_frame, text=label, bg=self.colors['panel'], fg=self.colors['text'],
                    font=('Segoe UI', 9)).grid(row=i, column=0, sticky='w', padx=10, pady=8)
            
            var = tk.StringVar()
            if var_name == 'login_var':
                var.set(Config.MT5_LOGIN)
            elif var_name == 'password_var':
                var.set(Config.MT5_PASSWORD)
            else:
                var.set(Config.MT5_SERVER)
            
            entry = tk.Entry(conn_frame, textvariable=var, width=25, font=('Segoe UI', 9),
                           bg='#2a2a2a', fg=self.colors['text'], insertbackground=self.colors['text'],
                           relief='flat', borderwidth=1)
            if var_name == 'password_var':
                entry.config(show='*')
            entry.grid(row=i, column=1, padx=10, pady=8)
            self.connection_vars[var_name] = var
        
        self.connect_btn = tk.Button(conn_frame, text="🔌 Connect", command=self.connect_broker,
                                    bg=self.colors['accent'], fg='white', font=('Segoe UI', 10, 'bold'),
                                    relief='flat', padx=20, pady=8, cursor='hand2')
        self.connect_btn.grid(row=len(fields), column=0, columnspan=2, pady=15)
        
        self.status_label = tk.Label(conn_frame, text="● Disconnected", bg=self.colors['panel'],
                                     fg=self.colors['danger'], font=('Segoe UI', 10, 'bold'))
        self.status_label.grid(row=len(fields)+1, column=0, columnspan=2, pady=5)
        
        # Trading control
        control_frame = tk.LabelFrame(left_panel, text="Trading Control", bg=self.colors['panel'],
                                      fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        control_frame.pack(fill='x', pady=5)
        
        self.start_btn = tk.Button(control_frame, text="▶ START TRADING", command=self.start_trading,
                                  bg=self.colors['success'], fg='white', font=('Segoe UI', 12, 'bold'),
                                  relief='flat', padx=30, pady=15, cursor='hand2', state='disabled')
        self.start_btn.pack(pady=10)
        
        self.stop_btn = tk.Button(control_frame, text="⏹ STOP TRADING", command=self.stop_trading,
                                 bg=self.colors['danger'], fg='white', font=('Segoe UI', 12, 'bold'),
                                 relief='flat', padx=30, pady=15, cursor='hand2', state='disabled')
        self.stop_btn.pack(pady=10)
        
        # Strategy selection
        strategy_frame = tk.LabelFrame(left_panel, text="Strategy Selection", bg=self.colors['panel'],
                                      fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        strategy_frame.pack(fill='x', pady=5)
        
        self.strategy_var = tk.StringVar(value="Professional Elite")
        strategies = ["Professional Elite", "Advanced Multi-Timeframe", "Moving Average Crossover", "RSI Strategy"]
        strategy_combo = ttk.Combobox(strategy_frame, textvariable=self.strategy_var,
                                     values=strategies, state='readonly', width=28, font=('Segoe UI', 9))
        strategy_combo.pack(pady=10)
        strategy_combo.bind('<<ComboboxSelected>>', self.on_strategy_change)
        
        edit_btn = tk.Button(strategy_frame, text="📝 Edit Strategy", command=self.edit_strategy_file,
                            bg='#4a4a4a', fg=self.colors['text'], font=('Segoe UI', 9),
                            relief='flat', padx=15, pady=8, cursor='hand2')
        edit_btn.pack(pady=5)
        
        # Right panel - Real-time price chart
        right_panel = tk.Frame(trading_frame, bg=self.colors['bg'])
        right_panel.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        price_frame = tk.LabelFrame(right_panel, text="Price Chart", bg=self.colors['panel'],
                                   fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        price_frame.pack(fill='both', expand=True)
        
        self.price_fig = Figure(figsize=(10, 6), facecolor=self.colors['panel'])
        self.price_ax = self.price_fig.add_subplot(111, facecolor='#1e1e1e')
        self.price_ax.tick_params(colors=self.colors['text'])
        self.price_canvas = FigureCanvasTkAgg(self.price_fig, price_frame)
        self.price_canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def create_strategy_tab(self):
        """Create strategy configuration tab"""
        strategy_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(strategy_frame, text='⚙️ Strategy')
        
        # This will be populated with strategy-specific parameters
        self.strategy_params_frame = tk.Frame(strategy_frame, bg=self.colors['bg'])
        self.strategy_params_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.create_strategy_params()
    
    def create_analytics_tab(self):
        """Create analytics and performance tab"""
        analytics_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(analytics_frame, text='📈 Analytics')
        
        # Performance metrics
        perf_frame = tk.LabelFrame(analytics_frame, text="Performance Metrics", bg=self.colors['panel'],
                                  fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        perf_frame.pack(fill='x', padx=10, pady=10)
        
        self.perf_text = scrolledtext.ScrolledText(perf_frame, height=15, bg='#1e1e1e',
                                                   fg=self.colors['success'], font=('Consolas', 10),
                                                   relief='flat')
        self.perf_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.perf_text.insert('1.0', 'Start trading to see performance metrics...')
        self.perf_text.config(state='disabled')
        
        # Trade history
        history_frame = tk.LabelFrame(analytics_frame, text="Trade History", bg=self.colors['panel'],
                                     fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        history_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        history_tree = ttk.Treeview(history_frame, columns=('Time', 'Symbol', 'Type', 'Entry', 'Exit', 'P&L'),
                                   show='tree headings', height=10)
        for col in ('#0', 'Time', 'Symbol', 'Type', 'Entry', 'Exit', 'P&L'):
            history_tree.heading(col, text=col)
            history_tree.column(col, width=100)
        history_tree.pack(fill='both', expand=True, padx=5, pady=5)
        self.history_tree = history_tree
    
    def create_settings_tab(self):
        """Create settings tab"""
        settings_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(settings_frame, text='⚙️ Settings')
        
        # Risk management settings
        risk_frame = tk.LabelFrame(settings_frame, text="Risk Management", bg=self.colors['panel'],
                                  fg=self.colors['text'], font=('Segoe UI', 11, 'bold'))
        risk_frame.pack(fill='x', padx=10, pady=10)
        
        risk_settings = [
            ('Risk Per Trade (%):', 'risk_per_trade', 0.02),
            ('Max Positions:', 'max_positions', 3),
            ('Max Daily Loss (%):', 'max_daily_loss', 0.05),
            ('Max Drawdown (%):', 'max_drawdown', 0.15)
        ]
        
        self.risk_vars = {}
        for i, (label, key, default) in enumerate(risk_settings):
            tk.Label(risk_frame, text=label, bg=self.colors['panel'], fg=self.colors['text'],
                    font=('Segoe UI', 9)).grid(row=i, column=0, sticky='w', padx=10, pady=8)
            
            var = tk.DoubleVar(value=default)
            scale = tk.Scale(risk_frame, from_=0, to=1 if 'max' in key else 0.1,
                           resolution=0.01, orient='horizontal', variable=var,
                           bg=self.colors['panel'], fg=self.colors['text'],
                           troughcolor='#3a3a3a', length=300)
            scale.grid(row=i, column=1, padx=10, pady=8)
            self.risk_vars[key] = var
        
        save_btn = tk.Button(risk_frame, text="💾 Save Settings", command=self.save_settings,
                             bg=self.colors['accent'], fg='white', font=('Segoe UI', 10, 'bold'),
                             relief='flat', padx=20, pady=10, cursor='hand2')
        save_btn.grid(row=len(risk_settings), column=0, columnspan=2, pady=15)
    
    def create_status_bar(self):
        """Create status bar"""
        status_frame = tk.Frame(self.root, bg=self.colors['panel'], relief='flat', bd=1)
        status_frame.pack(side='bottom', fill='x')
        
        self.status_text = tk.Label(status_frame, text="Ready", bg=self.colors['panel'],
                                    fg=self.colors['text'], font=('Segoe UI', 9))
        self.status_text.pack(side='left', padx=10, pady=5)
        
        self.time_label = tk.Label(status_frame, text="", bg=self.colors['panel'],
                                  fg=self.colors['text_secondary'], font=('Segoe UI', 9))
        self.time_label.pack(side='right', padx=10, pady=5)
        self.update_time()
    
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root, bg=self.colors['panel'], fg=self.colors['text'])
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['panel'], fg=self.colors['text'])
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Strategy", command=self.edit_strategy_file)
        file_menu.add_command(label="Open Config", command=self.edit_config_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        tools_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['panel'], fg=self.colors['text'])
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Performance Report", command=self.view_performance)
        tools_menu.add_command(label="Export Logs", command=self.export_logs)
        tools_menu.add_command(label="Backtest Strategy", command=self.run_backtest)
    
    def create_strategy_params(self):
        """Create strategy parameter inputs"""
        # Clear existing
        for widget in self.strategy_params_frame.winfo_children():
            widget.destroy()
        
        strategy_name = self.strategy_var.get()
        
        if strategy_name == "Professional Elite":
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
        
        self.param_vars = {}
        canvas = tk.Canvas(self.strategy_params_frame, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.strategy_params_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        row = 0
        for label, (key, default, min_val, max_val) in params.items():
            frame = tk.Frame(scrollable_frame, bg=self.colors['bg'])
            frame.grid(row=row, column=0, sticky='ew', padx=20, pady=10)
            
            tk.Label(frame, text=label, bg=self.colors['bg'], fg=self.colors['text'],
                    font=('Segoe UI', 10)).pack(side='left', padx=10)
            
            var = tk.DoubleVar(value=default)
            self.param_vars[key] = var
            
            scale = tk.Scale(frame, from_=min_val, to=max_val,
                           resolution=0.1 if max_val > 10 else 1, orient='horizontal',
                           variable=var, bg=self.colors['bg'], fg=self.colors['text'],
                           troughcolor='#3a3a3a', length=300)
            scale.pack(side='left', padx=10)
            
            value_label = tk.Label(frame, text=str(default), bg=self.colors['bg'],
                                  fg=self.colors['accent'], font=('Segoe UI', 10, 'bold'), width=8)
            value_label.pack(side='left', padx=10)
            
            def update_label(val, lbl=value_label):
                lbl.config(text=f"{float(val):.1f}")
            scale.config(command=update_label)
            
            row += 1
        
        apply_btn = tk.Button(scrollable_frame, text="✅ Apply Parameters", command=self.apply_parameters,
                             bg=self.colors['success'], fg='white', font=('Segoe UI', 11, 'bold'),
                             relief='flat', padx=30, pady=15, cursor='hand2')
        apply_btn.grid(row=row, column=0, pady=20)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        scrollable_frame.columnconfigure(0, weight=1)
    
    def on_strategy_change(self, event=None):
        """Handle strategy selection change"""
        self.create_strategy_params()
    
    def connect_broker(self):
        """Connect to MT5 broker"""
        try:
            login = self.connection_vars['login_var'].get()
            password = self.connection_vars['password_var'].get()
            server = self.connection_vars['server_var'].get()
            
            if not all([login, password, server]):
                messagebox.showerror("Error", "Please fill in all connection details")
                return
            
            self.broker = MT5Broker(login, password, server)
            
            if self.broker.connect():
                self.status_label.config(text="● Connected", fg=self.colors['success'])
                self.connect_btn.config(state='disabled')
                self.start_btn.config(state='normal')
                self.update_account_info()
                messagebox.showinfo("Success", "Connected to MT5 successfully!")
            else:
                self.status_label.config(text="● Connection Failed", fg=self.colors['danger'])
                messagebox.showerror("Error", "Failed to connect. Check credentials.")
        except Exception as e:
            messagebox.showerror("Error", f"Connection error: {str(e)}")
            logging.error(f"Connection error: {e}", exc_info=True)
    
    def get_strategy(self):
        """Get strategy instance"""
        strategy_name = self.strategy_var.get()
        params = {key: var.get() for key, var in self.param_vars.items()}
        
        if strategy_name == "Professional Elite":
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
                use_kelly=True,
                kelly_fraction=0.25
            )
            
            self.engine = AdvancedTradingEngine(self.broker, strategy, risk_manager)
            
            if self.engine.start():
                self.is_running = True
                self.start_btn.config(state='disabled')
                self.stop_btn.config(state='normal')
                
                self.trading_thread = threading.Thread(target=self.trading_loop, daemon=True)
                self.trading_thread.start()
                
                messagebox.showinfo("Success", "Trading started!")
            else:
                messagebox.showerror("Error", "Failed to start trading engine")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")
            logging.error(f"Error starting trading: {e}", exc_info=True)
    
    def trading_loop(self):
        """Trading loop in separate thread"""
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
        """Update display information"""
        if self.broker and self.broker.connected:
            self.update_account_info()
            self.update_positions()
            self.update_metrics()
            self.update_charts()
        
        self.root.after(2000, self.update_display)
    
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
        """Update positions display"""
        if not self.engine:
            return
        
        try:
            # Clear existing
            for item in self.positions_tree.get_children():
                self.positions_tree.delete(item)
            
            status = self.engine.get_status()
            positions = status.get('positions', [])
            
            for pos in positions:
                ticket = pos.get('ticket', 'N/A')
                self.positions_tree.insert('', 'end', text=str(ticket),
                                          values=(pos.get('symbol', ''),
                                                 pos.get('type', ''),
                                                 pos.get('volume', 0),
                                                 f"${pos.get('profit', 0):.2f}"))
        except Exception as e:
            logging.error(f"Error updating positions: {e}")
    
    def update_metrics(self):
        """Update key metrics"""
        if not self.engine:
            return
        
        try:
            status = self.engine.get_status()
            account_info = self.broker.get_account_info() if self.broker else {}
            
            self.metric_labels['balance'].config(text=f"${account_info.get('balance', 0):,.2f}")
            self.metric_labels['equity'].config(text=f"${account_info.get('equity', 0):,.2f}")
            self.metric_labels['profit'].config(text=f"${account_info.get('profit', 0):,.2f}")
            self.metric_labels['positions'].config(text=str(status.get('positions_count', 0)))
            
            perf_metrics = status.get('performance_metrics', {})
            self.metric_labels['win_rate'].config(text=f"{perf_metrics.get('win_rate_pct', 0):.1f}%")
            self.metric_labels['sharpe'].config(text=f"{perf_metrics.get('sharpe_ratio', 0):.2f}")
        except Exception as e:
            logging.error(f"Error updating metrics: {e}")
    
    def update_charts(self):
        """Update equity and price charts"""
        try:
            if self.engine:
                account_info = self.broker.get_account_info() if self.broker else {}
                equity = account_info.get('equity', 0)
                
                if equity > 0:
                    self.equity_history.append((datetime.now(), equity))
                    if len(self.equity_history) > 100:
                        self.equity_history.pop(0)
                    
                    if self.equity_history:
                        times = [t[0] for t in self.equity_history]
                        equities = [t[1] for t in self.equity_history]
                        
                        self.equity_ax.clear()
                        self.equity_ax.plot(times, equities, color=self.colors['success'], linewidth=2)
                        self.equity_ax.set_facecolor('#1e1e1e')
                        self.equity_ax.tick_params(colors=self.colors['text'])
                        self.equity_ax.set_xlabel('Time', color=self.colors['text'])
                        self.equity_ax.set_ylabel('Equity ($)', color=self.colors['text'])
                        self.equity_ax.grid(True, alpha=0.3)
                        self.equity_canvas.draw()
        except Exception as e:
            logging.error(f"Error updating charts: {e}")
    
    def update_time(self):
        """Update time in status bar"""
        self.time_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.root.after(1000, self.update_time)
    
    def edit_strategy_file(self):
        """Open strategy file for editing"""
        strategy_name = self.strategy_var.get()
        file_map = {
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
            self.notebook.select(2)  # Switch to analytics tab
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
    
    def run_backtest(self):
        """Run backtest from GUI"""
        messagebox.showinfo("Info", "Backtesting feature coming soon!")
    
    def save_settings(self):
        """Save risk management settings"""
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
    app = ProfessionalTradingGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()

