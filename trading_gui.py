"""
Forex Trading GUI Application
Easy-to-use desktop interface for algorithmic trading
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import logging
import sys
import os
from datetime import datetime
from pathlib import Path

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy
from strategies.moving_average_crossover import MovingAverageCrossover
from strategies.rsi_strategy import RSIStrategy
from risk_manager import RiskManager
from advanced_trading_engine import AdvancedTradingEngine
from monitoring.dashboard import TradingDashboard

class TradingGUI:
    """Main GUI Application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Forex Algorithmic Trading System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2b2b2b')
        
        # Trading components
        self.broker = None
        self.engine = None
        self.dashboard = None
        self.is_running = False
        self.trading_thread = None
        
        # Setup logging to GUI
        self.setup_logging()
        
        # Create GUI
        self.create_widgets()
        
        # Load saved settings
        self.load_settings()
    
    def setup_logging(self):
        """Setup logging to display in GUI"""
        class GUILogHandler(logging.Handler):
            def __init__(self, text_widget):
                super().__init__()
                self.text_widget = text_widget
            
            def emit(self, record):
                msg = self.format(record)
                self.text_widget.config(state='normal')
                self.text_widget.insert('end', msg + '\n')
                self.text_widget.see('end')
                self.text_widget.config(state='disabled')
        
        # Create handler
        self.log_handler = GUILogHandler(None)  # Will be set later
        self.log_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logging.getLogger().addHandler(self.log_handler)
        logging.getLogger().setLevel(logging.INFO)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#2b2b2b', foreground='white')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), background='#2b2b2b', foreground='white')
        style.configure('Status.TLabel', font=('Arial', 10), background='#2b2b2b', foreground='#00ff00')
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title
        title = tk.Label(main_frame, text="Forex Algorithmic Trading System", 
                        font=('Arial', 18, 'bold'), bg='#2b2b2b', fg='#00ff00')
        title.pack(pady=(0, 10))
        
        # Top frame for controls
        top_frame = tk.Frame(main_frame, bg='#2b2b2b')
        top_frame.pack(fill='x', pady=5)
        
        # Left panel - Connection & Control
        left_panel = tk.Frame(top_frame, bg='#3b3b3b', relief='raised', bd=2)
        left_panel.pack(side='left', fill='both', expand=True, padx=5)
        
        # Connection section
        conn_frame = tk.LabelFrame(left_panel, text="Connection", bg='#3b3b3b', fg='white', 
                                  font=('Arial', 10, 'bold'))
        conn_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(conn_frame, text="MT5 Login:", bg='#3b3b3b', fg='white').grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.login_var = tk.StringVar(value=Config.MT5_LOGIN)
        tk.Entry(conn_frame, textvariable=self.login_var, width=20).grid(row=0, column=1, padx=5, pady=2)
        
        tk.Label(conn_frame, text="Password:", bg='#3b3b3b', fg='white').grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.password_var = tk.StringVar(value=Config.MT5_PASSWORD)
        tk.Entry(conn_frame, textvariable=self.password_var, show='*', width=20).grid(row=1, column=1, padx=5, pady=2)
        
        tk.Label(conn_frame, text="Server:", bg='#3b3b3b', fg='white').grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.server_var = tk.StringVar(value=Config.MT5_SERVER)
        tk.Entry(conn_frame, textvariable=self.server_var, width=20).grid(row=2, column=1, padx=5, pady=2)
        
        self.connect_btn = tk.Button(conn_frame, text="Connect", command=self.connect_broker,
                                     bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'), width=15)
        self.connect_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.status_label = tk.Label(conn_frame, text="Status: Disconnected", bg='#3b3b3b', 
                                     fg='#ff0000', font=('Arial', 10, 'bold'))
        self.status_label.grid(row=4, column=0, columnspan=2, pady=5)
        
        # Control section
        control_frame = tk.LabelFrame(left_panel, text="Trading Control", bg='#3b3b3b', fg='white',
                                     font=('Arial', 10, 'bold'))
        control_frame.pack(fill='x', padx=10, pady=5)
        
        self.start_btn = tk.Button(control_frame, text="▶ Start Trading", command=self.start_trading,
                                  bg='#4CAF50', fg='white', font=('Arial', 12, 'bold'), width=20, height=2,
                                  state='disabled')
        self.start_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(control_frame, text="⏹ Stop Trading", command=self.stop_trading,
                                 bg='#f44336', fg='white', font=('Arial', 12, 'bold'), width=20, height=2,
                                 state='disabled')
        self.stop_btn.pack(pady=5)
        
        # Strategy selection
        strategy_frame = tk.LabelFrame(left_panel, text="Strategy Selection", bg='#3b3b3b', fg='white',
                                      font=('Arial', 10, 'bold'))
        strategy_frame.pack(fill='x', padx=10, pady=5)
        
        self.strategy_var = tk.StringVar(value="Advanced Multi-Timeframe")
        strategies = ["Advanced Multi-Timeframe", "Moving Average Crossover", "RSI Strategy"]
        strategy_combo = ttk.Combobox(strategy_frame, textvariable=self.strategy_var, 
                                     values=strategies, state='readonly', width=25)
        strategy_combo.pack(pady=5)
        strategy_combo.bind('<<ComboboxSelected>>', self.on_strategy_change)
        
        # Edit strategy button
        edit_strategy_btn = tk.Button(strategy_frame, text="📝 Edit Strategy File", 
                                     command=self.edit_strategy_file, bg='#2196F3', fg='white',
                                     font=('Arial', 10), width=25)
        edit_strategy_btn.pack(pady=5)
        
        # Right panel - Status & Info
        right_panel = tk.Frame(top_frame, bg='#3b3b3b', relief='raised', bd=2)
        right_panel.pack(side='right', fill='both', expand=True, padx=5)
        
        # Account info
        account_frame = tk.LabelFrame(right_panel, text="Account Information", bg='#3b3b3b', fg='white',
                                     font=('Arial', 10, 'bold'))
        account_frame.pack(fill='x', padx=10, pady=5)
        
        self.account_info_text = tk.Text(account_frame, height=8, width=40, bg='#1e1e1e', 
                                         fg='#00ff00', font=('Courier', 9))
        self.account_info_text.pack(padx=5, pady=5)
        self.account_info_text.insert('1.0', 'Not connected')
        self.account_info_text.config(state='disabled')
        
        # Positions info
        positions_frame = tk.LabelFrame(right_panel, text="Open Positions", bg='#3b3b3b', fg='white',
                                       font=('Arial', 10, 'bold'))
        positions_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.positions_text = tk.Text(positions_frame, height=6, width=40, bg='#1e1e1e',
                                      fg='#00ff00', font=('Courier', 9))
        self.positions_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.positions_text.insert('1.0', 'No positions')
        self.positions_text.config(state='disabled')
        
        # Bottom panel - Strategy Parameters & Logs
        bottom_frame = tk.Frame(main_frame, bg='#2b2b2b')
        bottom_frame.pack(fill='both', expand=True, pady=5)
        
        # Strategy parameters (left)
        params_panel = tk.Frame(bottom_frame, bg='#3b3b3b', relief='raised', bd=2)
        params_panel.pack(side='left', fill='both', expand=True, padx=5)
        
        params_label = tk.Label(params_panel, text="Strategy Parameters", bg='#3b3b3b', fg='white',
                               font=('Arial', 12, 'bold'))
        params_label.pack(pady=5)
        
        # Parameters frame with scrollbar
        params_canvas = tk.Canvas(params_panel, bg='#3b3b3b', highlightthickness=0)
        params_scrollbar = ttk.Scrollbar(params_panel, orient="vertical", command=params_canvas.yview)
        params_scrollable_frame = tk.Frame(params_canvas, bg='#3b3b3b')
        
        params_scrollable_frame.bind(
            "<Configure>",
            lambda e: params_canvas.configure(scrollregion=params_canvas.bbox("all"))
        )
        
        params_canvas.create_window((0, 0), window=params_scrollable_frame, anchor="nw")
        params_canvas.configure(yscrollcommand=params_scrollbar.set)
        
        self.params_frame = params_scrollable_frame
        params_canvas.pack(side="left", fill="both", expand=True)
        params_scrollbar.pack(side="right", fill="y")
        
        # Logs (right)
        logs_panel = tk.Frame(bottom_frame, bg='#3b3b3b', relief='raised', bd=2)
        logs_panel.pack(side='right', fill='both', expand=True, padx=5)
        
        logs_label = tk.Label(logs_panel, text="Trading Logs", bg='#3b3b3b', fg='white',
                             font=('Arial', 12, 'bold'))
        logs_label.pack(pady=5)
        
        self.log_text = scrolledtext.ScrolledText(logs_panel, height=15, bg='#1e1e1e', 
                                                   fg='#00ff00', font=('Courier', 9))
        self.log_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.log_handler.text_widget = self.log_text
        
        # Menu bar
        self.create_menu()
        
        # Initialize strategy parameters
        self.create_strategy_params()
        
        # Start update loop
        self.update_display()
    
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Strategy File", command=self.edit_strategy_file)
        file_menu.add_command(label="Open Config File", command=self.edit_config_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="View Performance Report", command=self.view_performance)
        tools_menu.add_command(label="Export Logs", command=self.export_logs)
        tools_menu.add_command(label="Open Strategies Folder", command=self.open_strategies_folder)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_strategy_params(self):
        """Create strategy parameter inputs"""
        # Clear existing
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        
        strategy_name = self.strategy_var.get()
        
        if strategy_name == "Advanced Multi-Timeframe":
            params = {
                'ADX Period': ('adx_period', 14, 5, 30),
                'ADX Threshold': ('adx_threshold', 25, 15, 40),
                'BB Period': ('bb_period', 20, 10, 30),
                'BB Std Dev': ('bb_std', 2.0, 1.0, 3.0),
                'MACD Fast': ('macd_fast', 12, 8, 20),
                'MACD Slow': ('macd_slow', 26, 20, 35),
                'Stop Loss (ATR x)': ('stop_loss_atr_mult', 2.0, 1.0, 4.0),
                'Take Profit (ATR x)': ('take_profit_atr_mult', 3.0, 1.5, 5.0),
                'Trail Stop (pips)': ('trail_stop_pips', 30, 10, 50),
                'Trail Activation (pips)': ('trail_activation_pips', 20, 10, 40),
            }
        elif strategy_name == "Moving Average Crossover":
            params = {
                'Fast Period': ('fast_period', 10, 5, 20),
                'Slow Period': ('slow_period', 30, 20, 50),
                'Stop Loss (pips)': ('stop_loss_pips', 50, 20, 100),
                'Take Profit (pips)': ('take_profit_pips', 100, 50, 200),
            }
        else:  # RSI Strategy
            params = {
                'RSI Period': ('rsi_period', 14, 10, 20),
                'RSI Oversold': ('oversold', 30, 20, 40),
                'RSI Overbought': ('overbought', 70, 60, 80),
                'Stop Loss (pips)': ('stop_loss_pips', 50, 20, 100),
                'Take Profit (pips)': ('take_profit_pips', 100, 50, 200),
            }
        
        self.param_vars = {}
        row = 0
        for label, (key, default, min_val, max_val) in params.items():
            tk.Label(self.params_frame, text=label + ":", bg='#3b3b3b', fg='white',
                    font=('Arial', 9)).grid(row=row, column=0, sticky='w', padx=5, pady=2)
            
            var = tk.DoubleVar(value=default)
            self.param_vars[key] = var
            
            scale = tk.Scale(self.params_frame, from_=min_val, to=max_val, resolution=0.1 if max_val > 10 else 1,
                           orient='horizontal', variable=var, bg='#3b3b3b', fg='white',
                           troughcolor='#1e1e1e', length=200)
            scale.grid(row=row, column=1, padx=5, pady=2, sticky='ew')
            
            value_label = tk.Label(self.params_frame, text=str(default), bg='#3b3b3b', fg='#00ff00',
                                  font=('Arial', 9), width=8)
            value_label.grid(row=row, column=2, padx=5, pady=2)
            
            # Update label when scale changes
            def update_label(val, lbl=value_label):
                lbl.config(text=f"{float(val):.1f}")
            scale.config(command=update_label)
            
            row += 1
        
        # Apply button
        apply_btn = tk.Button(self.params_frame, text="Apply Parameters", command=self.apply_parameters,
                             bg='#2196F3', fg='white', font=('Arial', 10, 'bold'), width=20)
        apply_btn.grid(row=row, column=0, columnspan=3, pady=10)
        
        self.params_frame.columnconfigure(1, weight=1)
    
    def on_strategy_change(self, event=None):
        """Handle strategy selection change"""
        self.create_strategy_params()
    
    def connect_broker(self):
        """Connect to MT5 broker"""
        try:
            login = self.login_var.get()
            password = self.password_var.get()
            server = self.server_var.get()
            
            if not all([login, password, server]):
                messagebox.showerror("Error", "Please fill in all connection details")
                return
            
            self.broker = MT5Broker(login, password, server)
            
            if self.broker.connect():
                self.status_label.config(text="Status: Connected", fg='#00ff00')
                self.connect_btn.config(state='disabled')
                self.start_btn.config(state='normal')
                self.update_account_info()
                messagebox.showinfo("Success", "Connected to MT5 successfully!")
            else:
                self.status_label.config(text="Status: Connection Failed", fg='#ff0000')
                messagebox.showerror("Error", "Failed to connect to MT5. Check your credentials.")
        except Exception as e:
            messagebox.showerror("Error", f"Connection error: {str(e)}")
            logging.error(f"Connection error: {e}", exc_info=True)
    
    def get_strategy(self):
        """Get strategy instance based on selection"""
        strategy_name = self.strategy_var.get()
        params = {key: var.get() for key, var in self.param_vars.items()}
        
        if strategy_name == "Advanced Multi-Timeframe":
            # Add default params
            params.setdefault('higher_tf_period', 60)
            params.setdefault('lower_tf_period', 15)
            params.setdefault('use_trailing_stop', True)
            params.setdefault('use_break_even', True)
            return AdvancedMultiTimeframeStrategy(params)
        elif strategy_name == "Moving Average Crossover":
            return MovingAverageCrossover(params)
        else:  # RSI Strategy
            return RSIStrategy(params)
    
    def start_trading(self):
        """Start trading"""
        if not self.broker or not self.broker.connected:
            messagebox.showerror("Error", "Please connect to broker first")
            return
        
        try:
            # Get strategy
            strategy = self.get_strategy()
            
            # Get account info
            account_info = self.broker.get_account_info()
            initial_balance = account_info['balance'] if account_info else Config.ACCOUNT_BALANCE
            
            # Create risk manager
            risk_manager = RiskManager(
                account_balance=initial_balance,
                risk_per_trade=Config.RISK_PER_TRADE,
                max_positions=Config.MAX_POSITIONS,
                max_daily_loss=Config.MAX_DAILY_LOSS,
                max_drawdown=Config.MAX_DRAWDOWN,
                use_kelly=True,
                kelly_fraction=0.25
            )
            
            # Create trading engine
            self.engine = AdvancedTradingEngine(self.broker, strategy, risk_manager)
            
            if self.engine.start():
                self.is_running = True
                self.start_btn.config(state='disabled')
                self.stop_btn.config(state='normal')
                
                # Start trading in separate thread
                self.trading_thread = threading.Thread(target=self.trading_loop, daemon=True)
                self.trading_thread.start()
                
                messagebox.showinfo("Success", "Trading started successfully!")
            else:
                messagebox.showerror("Error", "Failed to start trading engine")
        except Exception as e:
            messagebox.showerror("Error", f"Error starting trading: {str(e)}")
            logging.error(f"Error starting trading: {e}", exc_info=True)
    
    def trading_loop(self):
        """Trading loop in separate thread"""
        while self.is_running and self.engine:
            try:
                self.engine.run_cycle()
                import time
                time.sleep(1)  # Wait 1 second between cycles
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
            messagebox.showinfo("Success", "Parameters applied! Changes will take effect on new trades.")
        else:
            messagebox.showinfo("Info", "Parameters saved. Will be applied when trading starts.")
    
    def update_display(self):
        """Update display information"""
        if self.broker and self.broker.connected:
            self.update_account_info()
            self.update_positions()
        
        # Schedule next update
        self.root.after(2000, self.update_display)  # Update every 2 seconds
    
    def update_account_info(self):
        """Update account information display"""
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
Profit: ${account_info['profit']:,.2f}
Currency: {account_info['currency']}"""
                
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
            status = self.engine.get_status()
            positions = status.get('positions', [])
            
            if positions:
                pos_text = "Open Positions:\n\n"
                for pos in positions:
                    pos_text += f"Ticket: {pos.get('ticket', 'N/A')}\n"
                    pos_text += f"Symbol: {pos.get('symbol', 'N/A')}\n"
                    pos_text += f"Type: {pos.get('type', 'N/A')}\n"
                    pos_text += f"Volume: {pos.get('volume', 0)}\n"
                    pos_text += f"Profit: ${pos.get('profit', 0):.2f}\n"
                    pos_text += "-" * 30 + "\n"
            else:
                pos_text = "No open positions"
            
            self.positions_text.config(state='normal')
            self.positions_text.delete('1.0', 'end')
            self.positions_text.insert('1.0', pos_text)
            self.positions_text.config(state='disabled')
        except Exception as e:
            logging.error(f"Error updating positions: {e}")
    
    def edit_strategy_file(self):
        """Open strategy file for editing"""
        strategy_name = self.strategy_var.get()
        
        if strategy_name == "Advanced Multi-Timeframe":
            file_path = "strategies/advanced_multi_timeframe.py"
        elif strategy_name == "Moving Average Crossover":
            file_path = "strategies/moving_average_crossover.py"
        else:
            file_path = "strategies/rsi_strategy.py"
        
        if os.path.exists(file_path):
            os.startfile(file_path)
        else:
            messagebox.showerror("Error", f"Strategy file not found: {file_path}")
    
    def edit_config_file(self):
        """Open config file for editing"""
        file_path = "config.py"
        if os.path.exists(file_path):
            os.startfile(file_path)
        else:
            messagebox.showerror("Error", "Config file not found")
    
    def open_strategies_folder(self):
        """Open strategies folder"""
        folder_path = os.path.abspath("strategies")
        if os.path.exists(folder_path):
            os.startfile(folder_path)
        else:
            messagebox.showerror("Error", "Strategies folder not found")
    
    def view_performance(self):
        """View performance report"""
        if not self.engine:
            messagebox.showinfo("Info", "Start trading first to generate performance report")
            return
        
        try:
            report = self.engine.get_performance_report()
            
            # Create new window for report
            report_window = tk.Toplevel(self.root)
            report_window.title("Performance Report")
            report_window.geometry("800x600")
            
            text_widget = scrolledtext.ScrolledText(report_window, bg='#1e1e1e', fg='#00ff00',
                                                   font=('Courier', 10))
            text_widget.pack(fill='both', expand=True, padx=10, pady=10)
            text_widget.insert('1.0', report)
            text_widget.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error", f"Error generating report: {str(e)}")
    
    def export_logs(self):
        """Export logs to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(self.log_text.get('1.0', 'end'))
                messagebox.showinfo("Success", f"Logs exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error exporting logs: {str(e)}")
    
    def load_settings(self):
        """Load saved settings"""
        # Settings would be loaded from a file if implemented
        pass
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Forex Algorithmic Trading System
Version 2.0

Advanced Features:
- Multi-timeframe analysis
- Kelly Criterion position sizing
- Portfolio optimization
- Walk-forward backtesting
- Real-time monitoring

© 2024"""
        messagebox.showinfo("About", about_text)
    
    def on_closing(self):
        """Handle window closing"""
        if self.is_running:
            if messagebox.askokcancel("Quit", "Trading is running. Do you want to stop and quit?"):
                self.stop_trading()
                self.root.destroy()
        else:
            self.root.destroy()

def main():
    """Main entry point"""
    root = tk.Tk()
    app = TradingGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()

