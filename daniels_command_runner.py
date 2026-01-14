"""
Daniel's Command Runner
A simple, beginner-friendly program to automate entering commands into any console.
Works on Windows and Mac. Single file, no complexity.

Author: Built for Daniel
Version: 2.0
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv
import threading
import time
import json
import os
import sys

# Try to import pyautogui - will install if missing
try:
    import pyautogui
    pyautogui.FAILSAFE = True  # Move mouse to corner to emergency stop
    pyautogui.PAUSE = 0.1
except ImportError:
    print("Installing required package: pyautogui...")
    os.system(f"{sys.executable} -m pip install pyautogui")
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.1


class DanielsCommandRunner:
    """Main application - A friendly step-by-step command automation tool"""
    
    def __init__(self):
        """Initialize Daniel's Command Runner with comprehensive debugging"""
        self.log_message("🔧 Initializing Daniel's Command Runner...")

        # Apple-inspired color palette - clean and minimal
        self.colors = {
            'bg_primary': '#f8f9fa',      # Very light grey background
            'bg_secondary': '#ffffff',    # Pure white for cards
            'bg_tertiary': '#f2f2f7',     # Light grey for inputs
            'bg_button': '#0066cc',       # Stronger blue for primary buttons - more distinct
            'bg_button_hover': '#004499', # Much darker blue for hover
            'bg_button_secondary': '#8e8e93', # Dark grey for secondary buttons - high contrast
            'bg_button_secondary_hover': '#636366', # Much darker grey for hover
            'accent': '#007aff',          # Apple system blue
            'accent_hover': '#0056cc',
            'success': '#28cd41',         # Brighter green for better visibility
            'success_hover': '#1da633',
            'warning': '#ff9f0a',         # Brighter orange for better visibility
            'warning_hover': '#e8890b',
            'destructive': '#ff453a',     # Brighter red for better visibility
            'destructive_hover': '#d63027',
            'text_primary': '#1c1c1e',    # Dark grey for primary text
            'text_secondary': '#3c3c43',  # Medium grey for secondary text
            'text_tertiary': '#8e8e93',   # Light grey for tertiary text
            'border': '#c6c6c8',          # Very light grey borders
            'border_focus': '#007aff',   # Blue for focus states
            'separator': '#e5e5ea'        # Light separator color
        }

        # Create main window - Apple-style clean design with responsive scaling
        print("🔧 Creating main window...")
        self.root = tk.Tk()
        self.root.title("Daniel's Command Runner")
        self.root.geometry("900x800")
        self.root.minsize(800, 700)
        self.root.configure(bg=self.colors['bg_primary'])
        print("✅ Main window created")

        # Make window responsive
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # State variables
        self.current_step = 0
        self.command_box_x = None
        self.command_box_y = None
        self.send_button_x = None
        self.send_button_y = None
        self.commands = []
        self.current_command_index = 0
        self.is_running = False
        self.is_paused = False
        self.stop_requested = False
        self.wait_time = 3.0
        self.capturing_coordinates = False
        self.capture_target = None  # 'command_box' or 'send_button'
        
        # Settings file path
        self.settings_file = os.path.join(os.path.expanduser("~"), ".daniels_command_runner.json")
        
        # Build the interface
        self.log_message("🎨 Setting up styles...")
        self.setup_styles()

        self.log_message("🖥️ Creating interface...")
        self.create_interface()

        self.log_message("💾 Loading saved settings...")
        self.load_saved_settings()

        # Bind global Enter key for coordinate capture
        self.log_message("⌨️ Binding keyboard shortcuts...")
        self.root.bind('<Return>', self.on_enter_pressed)
        self.root.bind('<Escape>', self.on_escape_pressed)

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.log_message("✅ Initialization complete!")
    
    def setup_styles(self):
        """Configure visual styles - Apple-inspired minimal design"""
        self.log_message("🎨 Creating ttk style object...")
        self.style = ttk.Style()
        self.log_message(f"🎨 Style theme: {self.style.theme_use()}")

        self.style.theme_use('clam')

        # Configure ttk styles - Apple-inspired minimal design
        self.style.configure('Card.TFrame', background=self.colors['bg_secondary'])
        self.style.configure('Primary.TFrame', background=self.colors['bg_primary'])
        self.style.configure('Title.TLabel', background=self.colors['bg_primary'],
                       foreground=self.colors['text_primary'], font=('SF Pro Display', 32, 'bold'))
        self.style.configure('Subtitle.TLabel', background=self.colors['bg_primary'],
                       foreground=self.colors['text_secondary'], font=('SF Pro Text', 14))
        self.style.configure('Header.TLabel', background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'], font=('SF Pro Display', 18, 'bold'))
        self.style.configure('Body.TLabel', background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'], font=('SF Pro Text', 14))
        self.style.configure('Dim.TLabel', background=self.colors['bg_secondary'],
                       foreground=self.colors['text_tertiary'], font=('SF Pro Text', 13))
        self.style.configure('Success.TLabel', background=self.colors['bg_secondary'],
                       foreground=self.colors['success'], font=('SF Pro Text', 14, 'bold'))

        # Apple-style step badges - subtle with proper contrast
        self.style.configure('StepNum.TLabel', background=self.colors['bg_button'],
                       foreground='white', font=('SF Pro Display', 15, 'bold'))

        # Minimal button styles - Apple-inspired
        self.style.configure('Primary.TButton',
                       background=self.colors['bg_button'],
                       foreground='white',
                       borderwidth=0,
                       relief='flat',
                       font=('SF Pro Text', 14, 'bold'),
                       padding=(20, 10))
        self.style.map('Primary.TButton',
                 background=[('active', self.colors['bg_button_hover']),
                           ('pressed', self.colors['bg_button_hover']),
                           ('disabled', self.colors['border'])],
                 foreground=[('active', 'white'), ('pressed', 'white'), ('disabled', self.colors['text_tertiary'])])

        self.style.configure('Secondary.TButton',
                       background=self.colors['bg_button_secondary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=0,
                       relief='flat',
                       font=('SF Pro Text', 14, 'bold'),
                       padding=(32, 16))
        self.style.map('Secondary.TButton',
                 background=[('active', self.colors['bg_button_secondary_hover']),
                           ('pressed', self.colors['bg_button_secondary_hover'])],
                 foreground=[('active', self.colors['text_primary']), ('pressed', self.colors['text_primary'])])

        self.style.configure('Success.TButton',
                       background=self.colors['success'],
                       foreground='white',
                       borderwidth=0,
                       relief='flat',
                       font=('SF Pro Text', 13, 'bold'),
                       padding=(28, 12))
        self.style.map('Success.TButton',
                 background=[('active', self.colors['success_hover']),
                           ('pressed', self.colors['success_hover'])],
                 foreground=[('active', 'white'), ('pressed', 'white')])

        self.style.configure('Warning.TButton',
                       background=self.colors['warning'],
                       foreground='white',
                       borderwidth=0,
                       relief='flat',
                       font=('SF Pro Text', 14, 'bold'),
                       padding=(32, 16))
        self.style.map('Warning.TButton',
                 background=[('active', self.colors['warning_hover']),
                           ('pressed', self.colors['warning_hover'])],
                 foreground=[('active', 'white'), ('pressed', 'white')])

        self.style.configure('Destructive.TButton',
                       background=self.colors['destructive'],
                       foreground='white',
                       borderwidth=0,
                       relief='flat',
                       font=('SF Pro Text', 14, 'bold'),
                       padding=(32, 16))
        self.style.map('Destructive.TButton',
                 background=[('active', self.colors['destructive_hover']),
                           ('pressed', self.colors['destructive_hover'])],
                 foreground=[('active', 'white'), ('pressed', 'white')])
    
    def create_interface(self):
        """Build the main interface"""
        # Main container
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        self.main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Show welcome screen first
        self.show_welcome_screen()
    
    def _debug_log_and_call(self, action, func):
        """Debug helper to log button clicks and call functions"""
        self.log_message(f"🔘 {action}")
        try:
            func()
        except Exception as e:
            self.log_message(f"❌ Error in {action}: {e}")
            raise

    def clear_main_frame(self):
        """Clear all widgets from main frame"""
        self.log_message("🧹 Clearing main frame...")
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    # ==================== WELCOME SCREEN ====================
    
    def show_welcome_screen(self):
        """Display the welcome/intro screen"""
        self.clear_main_frame()
        
        # Welcome container - clean Apple-style
        self.log_message("🏠 Creating welcome screen...")
        welcome_frame = tk.Frame(self.main_frame, bg=self.colors['bg_primary'])
        welcome_frame.pack(expand=True)

        # Icon
        icon = tk.Label(welcome_frame, text="⚡", font=('SF Pro Display', 64),
                       bg=self.colors['bg_primary'], fg=self.colors['bg_button'])
        icon.pack(pady=(20, 15))

        # Title
        title_text = tk.Label(welcome_frame, text="Daniel's Command Runner",
                             font=('SF Pro Display', 36, 'bold'),
                             bg=self.colors['bg_primary'], fg=self.colors['text_primary'])
        title_text.pack(pady=(0, 20))

        # Subtitle
        subtitle = tk.Label(welcome_frame, text="Automate command execution in any console interface",
                           font=('SF Pro Text', 16),
                           bg=self.colors['bg_primary'], fg=self.colors['text_secondary'])
        subtitle.pack(pady=(0, 40))

        # Feature highlights in clean layout
        features_frame = tk.Frame(welcome_frame, bg=self.colors['bg_primary'])
        features_frame.pack(pady=(0, 50))

        features = [
            ("📄", "Upload commands from CSV files"),
            ("🎯", "Precisely target input fields"),
            ("⏱️", "Flexible timing controls"),
            ("🛡️", "Safety features & emergency stops")
        ]

        for icon_text, desc in features:
            feature_frame = tk.Frame(features_frame, bg=self.colors['bg_primary'])
            feature_frame.pack(pady=8)

            icon_label = tk.Label(feature_frame, text=icon_text, font=('SF Pro Text', 18),
                                 bg=self.colors['bg_primary'], fg=self.colors['text_primary'])
            icon_label.pack(side='left', padx=(0, 12))

            desc_label = tk.Label(feature_frame, text=desc, font=('SF Pro Text', 15),
                                 bg=self.colors['bg_primary'], fg=self.colors['text_primary'])
            desc_label.pack(side='left')
        
        # Get Started button - Apple-style primary button using ttk
        start_btn = ttk.Button(welcome_frame, text="Get Started",
                              style='Primary.TButton',
                              command=lambda: self._debug_log_and_call("Get Started clicked", self.show_main_interface))
        start_btn.pack(pady=40)
        
        # Version info
        version = tk.Label(welcome_frame, text="Version 2.0 • Works on Windows & Mac",
                          font=('Segoe UI', 9),
                          bg=self.colors['bg_primary'], fg=self.colors['text_secondary'])
        version.pack(pady=(20, 0))
    
    # ==================== MAIN INTERFACE ====================
    
    def show_main_interface(self):
        """Display the main step-by-step interface"""
        self.log_message("📋 Switching to main interface...")
        self.clear_main_frame()
        
        # Header - clean and minimal
        header = tk.Frame(self.main_frame, bg=self.colors['bg_primary'])
        header.pack(fill='x', pady=(20, 30))

        title = tk.Label(header, text="Daniel's Command Runner",
                        font=('SF Pro Display', 28, 'bold'),
                        bg=self.colors['bg_primary'], fg=self.colors['text_primary'])
        title.pack(side='left')

        # Help button - minimal secondary style using ttk
        help_btn = ttk.Button(header, text="Help",
                             style='Secondary.TButton',
                             command=self.show_help)
        help_btn.pack(side='right')
        
        # Scrollable content - responsive design with modern scrollbar
        container = tk.Frame(self.main_frame, bg=self.colors['bg_primary'])
        container.pack(fill='both', expand=True)

        canvas = tk.Canvas(container, bg=self.colors['bg_primary'],
                          highlightthickness=0, width=800)
        scrollbar = ttk.Scrollbar(container, orient='vertical',
                                 command=canvas.yview)
        self.content_frame = tk.Frame(canvas, bg=self.colors['bg_primary'])

        # Configure scrollbar styling
        self.style.configure('Modern.Vertical.TScrollbar',
                       background=self.colors['bg_tertiary'],
                       troughcolor=self.colors['bg_primary'],
                       borderwidth=0,
                       arrowcolor=self.colors['text_primary'])

        scrollbar.configure(style='Modern.Vertical.TScrollbar')

        self.content_frame.bind('<Configure>',
                               lambda e: canvas.configure(scrollregion=canvas.bbox('all')))

        canvas.create_window((0, 0), window=self.content_frame, anchor='nw', width=800)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Make canvas responsive to window resizing
        def on_canvas_resize(event):
            canvas.itemconfig(canvas.find_withtag('all')[0], width=event.width)

        canvas.bind('<Configure>', on_canvas_resize)
        
        # Enable mouse wheel scrolling
        canvas.bind_all('<MouseWheel>', lambda e: canvas.yview_scroll(-1*(e.delta//120), 'units'))
        
        # Create all steps
        self.log_message("📝 Creating step 1...")
        self.create_step_1()
        self.log_message("📝 Creating step 2...")
        self.create_step_2()
        self.log_message("📝 Creating step 3...")
        self.create_step_3()
        self.log_message("📝 Creating step 4...")
        self.create_step_4()
        self.log_message("📝 Creating step 5...")
        self.create_step_5()
        self.log_message("▶️ Creating execution panel...")
        self.create_execution_panel()

        # Update step states
        self.log_message("🔄 Updating step states...")
        self.update_step_states()
    
    def create_card(self, parent, step_num, title, description):
        """Create a styled step card - Apple-inspired design with responsive width"""
        card = tk.Frame(parent, bg=self.colors['bg_secondary'],
                       padx=24, pady=24,
                       relief='flat', borderwidth=0)
        card.pack(fill='x', padx=(20, 20), pady=(0, 16))

        # Subtle border effect
        card.config(highlightbackground=self.colors['border'],
                   highlightthickness=1, highlightcolor=self.colors['border'])

        # Header row
        header = tk.Frame(card, bg=self.colors['bg_secondary'])
        header.pack(fill='x', pady=(0, 12))

        # Step number badge - Apple-style
        badge_frame = tk.Frame(header, bg=self.colors['bg_button'],
                              padx=14, pady=6,
                              relief='flat', borderwidth=0)
        badge_frame.pack(side='left')

        badge = tk.Label(badge_frame, text=str(step_num),
                        font=('SF Pro Display', 16, 'bold'),
                        bg=self.colors['bg_button'], fg='white')
        badge.pack()

        # Title
        title_label = tk.Label(header, text=f"  {title}",
                              font=('SF Pro Display', 18, 'bold'),
                              bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
        title_label.pack(side='left', anchor='w')

        # Description with responsive wrap length
        desc_label = tk.Label(card, text=description,
                             font=('SF Pro Text', 14),
                             bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'],
                             justify='left', wraplength=700)
        desc_label.pack(fill='x', anchor='w')

        return card
    
    # ==================== STEP 1: OPEN CONSOLE ====================
    
    def create_step_1(self):
        """Step 1: Open your target console"""
        card = self.create_card(
            self.content_frame, "1", "Open Your Target Console",
            "First, open the software/console where you want to enter commands. "
            "Keep it visible on screen alongside this window."
        )
        
        # Content
        content = tk.Frame(card, bg=self.colors['bg_secondary'])
        content.pack(fill='x', pady=(10, 0))
        
        # Status indicator
        self.step1_status = tk.Label(content, text="⏳ Waiting...",
                                    font=('Segoe UI', 10),
                                    bg=self.colors['bg_secondary'], 
                                    fg=self.colors['warning'])
        self.step1_status.pack(side='left')
        
        # Complete button - success style using ttk
        self.step1_btn = ttk.Button(content, text="✓ I've Opened My Console",
                                   style='Success.TButton',
                                   command=self.complete_step_1)
        self.step1_btn.pack(side='right')
    
    def complete_step_1(self):
        """Mark step 1 as complete"""
        self.log_message("✅ Step 1 completed: Console opened")
        self.step1_status.config(text="✓ Console is open", fg=self.colors['success'])
        self.step1_btn.state(['disabled'])
        self.current_step = max(self.current_step, 1)
        self.update_step_states()
    
    # ==================== STEP 2: COMMAND BOX LOCATION ====================
    
    def create_step_2(self):
        """Step 2: Identify command entry box location"""
        card = self.create_card(
            self.content_frame, "2", "Locate the Command Entry Box",
            "Tell the program where to type commands. Click 'Start Capture', "
            "then move your mouse to the command input box and press ENTER to save."
        )
        
        # Content
        content = tk.Frame(card, bg=self.colors['bg_secondary'])
        content.pack(fill='x', pady=(10, 0))
        
        # Left side - coordinates display
        coord_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        coord_frame.pack(side='left', fill='x', expand=True)
        
        coord_label = tk.Label(coord_frame, text="Saved Position:",
                              font=('Segoe UI', 10),
                              bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'])
        coord_label.pack(anchor='w')
        
        # Editable coordinate entries
        entry_frame = tk.Frame(coord_frame, bg=self.colors['bg_secondary'])
        entry_frame.pack(anchor='w', pady=(5, 0))
        
        tk.Label(entry_frame, text="X:", font=('Segoe UI', 10),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side='left')
        
        self.cmd_box_x_entry = tk.Entry(entry_frame, width=10,
                                        font=('SF Mono', 13),
                                        bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                        insertbackground=self.colors['text_primary'],
                                        relief='flat', borderwidth=0,
                                        highlightbackground=self.colors['border'],
                                        highlightthickness=1, highlightcolor=self.colors['border_focus'])
        self.cmd_box_x_entry.pack(side='left', padx=(5, 15))
        self.cmd_box_x_entry.insert(0, "---")
        self.cmd_box_x_entry.bind('<FocusOut>', self.on_coord_manual_edit)
        
        tk.Label(entry_frame, text="Y:", font=('Segoe UI', 10),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side='left')
        
        self.cmd_box_y_entry = tk.Entry(entry_frame, width=10,
                                        font=('SF Mono', 13),
                                        bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                        insertbackground=self.colors['text_primary'],
                                        relief='flat', borderwidth=0,
                                        highlightbackground=self.colors['border'],
                                        highlightthickness=1, highlightcolor=self.colors['border_focus'])
        self.cmd_box_y_entry.pack(side='left', padx=(5, 0))
        self.cmd_box_y_entry.insert(0, "---")
        self.cmd_box_y_entry.bind('<FocusOut>', self.on_coord_manual_edit)
        
        # Right side - capture button
        btn_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        btn_frame.pack(side='right')
        
        self.step2_btn = ttk.Button(btn_frame, text="🎯 Start Capture",
                                    style='Primary.TButton',
                                    command=lambda: self.start_coordinate_capture('command_box'))
        self.step2_btn.pack()
        
        # Capture status
        self.step2_status = tk.Label(card, text="",
                                    font=('Segoe UI', 10, 'italic'),
                                    bg=self.colors['bg_secondary'], fg=self.colors['warning'])
        self.step2_status.pack(anchor='w', pady=(5, 0))
        
        # Warning note
        note = tk.Label(card, text="⚠️ Important: Don't move or resize your console window after setting this!",
                       font=('Segoe UI', 9),
                       bg=self.colors['bg_secondary'], fg=self.colors['warning'])
        note.pack(anchor='w', pady=(10, 0))
    
    # ==================== STEP 3: SEND BUTTON LOCATION ====================
    
    def create_step_3(self):
        """Step 3: Identify send button location"""
        card = self.create_card(
            self.content_frame, "3", "Locate the Send/Enter Button",
            "Tell the program where to click to send each command. "
            "Click 'Start Capture', move mouse to the button, press ENTER."
        )
        
        # Content
        content = tk.Frame(card, bg=self.colors['bg_secondary'])
        content.pack(fill='x', pady=(10, 0))
        
        # Left side - coordinates display
        coord_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        coord_frame.pack(side='left', fill='x', expand=True)
        
        coord_label = tk.Label(coord_frame, text="Saved Position:",
                              font=('Segoe UI', 10),
                              bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'])
        coord_label.pack(anchor='w')
        
        # Editable coordinate entries
        entry_frame = tk.Frame(coord_frame, bg=self.colors['bg_secondary'])
        entry_frame.pack(anchor='w', pady=(5, 0))
        
        tk.Label(entry_frame, text="X:", font=('Segoe UI', 10),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side='left')
        
        self.send_btn_x_entry = tk.Entry(entry_frame, width=10,
                                         font=('SF Mono', 13),
                                         bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                         insertbackground=self.colors['text_primary'],
                                         relief='flat', borderwidth=0,
                                         highlightbackground=self.colors['border'],
                                         highlightthickness=1, highlightcolor=self.colors['border_focus'])
        self.send_btn_x_entry.pack(side='left', padx=(5, 15))
        self.send_btn_x_entry.insert(0, "---")
        self.send_btn_x_entry.bind('<FocusOut>', self.on_coord_manual_edit)
        
        tk.Label(entry_frame, text="Y:", font=('Segoe UI', 10),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side='left')
        
        self.send_btn_y_entry = tk.Entry(entry_frame, width=10,
                                         font=('SF Mono', 13),
                                         bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                         insertbackground=self.colors['text_primary'],
                                         relief='flat', borderwidth=0,
                                         highlightbackground=self.colors['border'],
                                         highlightthickness=1, highlightcolor=self.colors['border_focus'])
        self.send_btn_y_entry.pack(side='left', padx=(5, 0))
        self.send_btn_y_entry.insert(0, "---")
        self.send_btn_y_entry.bind('<FocusOut>', self.on_coord_manual_edit)
        
        # Right side - capture button
        btn_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        btn_frame.pack(side='right')
        
        self.step3_btn = ttk.Button(btn_frame, text="🎯 Start Capture",
                                    style='Primary.TButton',
                                    command=lambda: self.start_coordinate_capture('send_button'))
        self.step3_btn.pack()
        
        # Capture status
        self.step3_status = tk.Label(card, text="",
                                    font=('Segoe UI', 10, 'italic'),
                                    bg=self.colors['bg_secondary'], fg=self.colors['warning'])
        self.step3_status.pack(anchor='w', pady=(5, 0))
    
    # ==================== STEP 4: UPLOAD COMMANDS ====================
    
    def create_step_4(self):
        """Step 4: Upload commands CSV"""
        card = self.create_card(
            self.content_frame, "4", "Upload Your Commands",
            "Select a CSV file with your commands. Should have ONE column only. "
            "The first row (header/title) will be automatically skipped."
        )
        
        # Content
        content = tk.Frame(card, bg=self.colors['bg_secondary'])
        content.pack(fill='x', pady=(10, 0))
        
        # File path display
        self.file_label = tk.Label(content, text="No file selected",
                                  font=('Segoe UI', 10),
                                  bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'])
        self.file_label.pack(side='left', fill='x', expand=True, anchor='w')
        
        # Browse button - primary style
        self.step4_btn = ttk.Button(content, text="📁 Browse CSV",
                                   style='Primary.TButton',
                                   command=self.upload_csv)
        self.step4_btn.pack(side='right')
        
        # Command count
        self.command_count_label = tk.Label(card, text="",
                                           font=('Segoe UI', 10),
                                           bg=self.colors['bg_secondary'], fg=self.colors['success'])
        self.command_count_label.pack(anchor='w', pady=(10, 0))
        
        # Preview area
        self.preview_frame = tk.Frame(card, bg=self.colors['bg_tertiary'],
                                    relief='flat', borderwidth=0)
        self.preview_frame.config(highlightbackground=self.colors['border'],
                                highlightthickness=1, highlightcolor=self.colors['border'])
        self.preview_label = tk.Label(self.preview_frame, text="",
                                     font=('SF Mono', 11),
                                     bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                     justify='left', anchor='w')
        self.preview_label.pack(padx=14, pady=12, anchor='w')
    
    # ==================== STEP 5: TIMING SETTINGS ====================
    
    def create_step_5(self):
        """Step 5: Configure timing"""
        card = self.create_card(
            self.content_frame, "5", "Set Timing Between Commands",
            "How long should the program wait after each command before sending the next one?"
        )
        
        # Content
        content = tk.Frame(card, bg=self.colors['bg_secondary'])
        content.pack(fill='x', pady=(10, 0))
        
        # Wait time input
        time_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        time_frame.pack(anchor='w')
        
        tk.Label(time_frame, text="Wait",
                font=('SF Pro Text', 14),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side='left')

        self.wait_time_entry = tk.Entry(time_frame, width=8,
                                        font=('SF Mono', 14),
                                        bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                        insertbackground=self.colors['text_primary'],
                                        relief='flat', borderwidth=0,
                                        highlightbackground=self.colors['border'],
                                        highlightthickness=1, highlightcolor=self.colors['border_focus'],
                                        justify='center')
        self.wait_time_entry.pack(side='left', padx=10)
        self.wait_time_entry.insert(0, "3.0")

        tk.Label(time_frame, text="seconds between each command",
                font=('SF Pro Text', 14),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side='left')

        # Quick presets
        preset_frame = tk.Frame(card, bg=self.colors['bg_secondary'])
        preset_frame.pack(anchor='w', pady=(10, 0))

        tk.Label(preset_frame, text="Quick presets:",
                font=('SF Pro Text', 12),
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).pack(side='left')
        
        for seconds in [1, 3, 5, 10, 30]:
            btn = ttk.Button(preset_frame, text=f"{seconds}s",
                            style='Secondary.TButton',
                            command=lambda s=seconds: self.set_wait_time(s))
            btn.pack(side='left', padx=(6, 0))
        
        # Advanced: External trigger info
        trigger_frame = tk.Frame(card, bg=self.colors['bg_secondary'])
        trigger_frame.pack(fill='x', pady=(15, 0))
        
        trigger_info = tk.Label(trigger_frame,
                               text="💡 Advanced: You can also set up an external trigger file for precise timing.\n"
                                    "Create a file at the path below when your command completes:",
                               font=('SF Pro Text', 12),
                               bg=self.colors['bg_secondary'], fg=self.colors['text_tertiary'],
                               justify='left')
        trigger_info.pack(anchor='w')

        self.trigger_file_entry = tk.Entry(trigger_frame,
                                           font=('SF Mono', 12),
                                           bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                           insertbackground=self.colors['text_primary'],
                                           relief='flat', borderwidth=0,
                                           highlightbackground=self.colors['border'],
                                           highlightthickness=1, highlightcolor=self.colors['border_focus'])
        self.trigger_file_entry.pack(fill='x', pady=(5, 0))

        # Set default trigger path based on OS
        if os.name == 'nt':  # Windows
            default_trigger = r"C:\temp\command_done.txt"
        else:  # Mac/Linux
            default_trigger = "/tmp/command_done.txt"
        self.trigger_file_entry.insert(0, default_trigger)

        self.use_trigger_var = tk.BooleanVar(value=False)
        trigger_check = tk.Checkbutton(trigger_frame,
                                       text="Use external trigger instead of fixed wait time",
                                       variable=self.use_trigger_var,
                                       font=('SF Pro Text', 13),
                                       bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_button'],
                                       activebackground=self.colors['bg_secondary'],
                                       activeforeground=self.colors['text_primary'])
        trigger_check.pack(anchor='w', pady=(5, 0))

        # Step 5 completion indicator
        completion_frame = tk.Frame(card, bg=self.colors['bg_secondary'])
        completion_frame.pack(fill='x', pady=(20, 0))

        completion_label = tk.Label(completion_frame,
                                   text="✅ Step 5 Complete - Configure timing above, then proceed to run commands",
                                   font=('SF Pro Text', 13, 'bold'),
                                   bg=self.colors['bg_secondary'], fg=self.colors['success'])
        completion_label.pack(anchor='w')

        # Mark step 5 as always complete since it's just configuration
        self.current_step = max(self.current_step, 5)
    
    def set_wait_time(self, seconds):
        """Set wait time from preset button"""
        self.wait_time_entry.delete(0, tk.END)
        self.wait_time_entry.insert(0, str(float(seconds)))
    
    # ==================== EXECUTION PANEL ====================
    
    def create_execution_panel(self):
        """Create the run/control panel"""
        # Separator with gradient effect
        sep_frame = tk.Frame(self.content_frame, bg=self.colors['bg_primary'], height=40)
        sep_frame.pack(fill='x', pady=(25, 15))

        sep_line = tk.Frame(sep_frame, bg=self.colors['bg_button'], height=3)
        sep_line.pack(fill='x', pady=(15, 0))

        # Execution card with Apple-inspired styling
        exec_card = tk.Frame(self.content_frame, bg=self.colors['bg_secondary'],
                           padx=24, pady=24,
                           relief='flat', borderwidth=0)
        exec_card.pack(fill='x', pady=(0, 20))
        exec_card.config(highlightbackground=self.colors['border'],
                        highlightthickness=1, highlightcolor=self.colors['border'])

        # Title
        title = tk.Label(exec_card, text="🚀 Ready to Run",
                        font=('SF Pro Display', 20, 'bold'),
                        bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
        title.pack(anchor='w')
        
        # Status message
        self.status_label = tk.Label(exec_card, text="Complete all steps above to begin",
                                    font=('SF Pro Text', 15),
                                    bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'])
        self.status_label.pack(anchor='w', pady=(10, 20))
        
        # Progress bar
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(exec_card, variable=self.progress_var,
                                            maximum=100, length=400)
        self.progress_bar.pack(fill='x', pady=(0, 5))
        
        # Progress text
        self.progress_text = tk.Label(exec_card, text="",
                                     font=('SF Pro Text', 14),
                                     bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'])
        self.progress_text.pack(anchor='w', pady=(0, 24))

        # Button row with Apple-style spacing
        btn_frame = tk.Frame(exec_card, bg=self.colors['bg_secondary'])
        btn_frame.pack(fill='x', pady=(0, 28))
        
        # Test button - warning style
        self.test_btn = ttk.Button(btn_frame, text="🧪 Test First Command",
                                  style='Warning.TButton',
                                  command=self.run_test)
        self.test_btn.pack(side='left', padx=(0, 16))

        # Run All button - success style
        self.run_btn = ttk.Button(btn_frame, text="▶ Run All Commands",
                                 style='Success.TButton',
                                 command=self.start_execution)
        self.run_btn.pack(side='left', padx=(0, 16))

        # Pause button - secondary style
        self.pause_btn = ttk.Button(btn_frame, text="⏸ Pause",
                                   style='Secondary.TButton',
                                   state='disabled',
                                   command=self.toggle_pause)
        self.pause_btn.pack(side='left', padx=(0, 16))

        # Stop button - destructive style
        self.stop_btn = ttk.Button(btn_frame, text="⏹ Stop",
                                  style='Destructive.TButton',
                                  state='disabled',
                                  command=self.stop_execution)
        self.stop_btn.pack(side='left')
        
        # Log area with Apple-inspired styling
        log_label = tk.Label(exec_card, text="Activity Log:",
                            font=('SF Pro Text', 15, 'bold'),
                            bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
        log_label.pack(anchor='w', pady=(28, 12))

        log_frame = tk.Frame(exec_card, bg=self.colors['bg_tertiary'],
                           relief='flat', borderwidth=0)
        log_frame.pack(fill='x')
        log_frame.config(highlightbackground=self.colors['border'],
                        highlightthickness=1, highlightcolor=self.colors['border'])

        self.log_text = tk.Text(log_frame, height=8,
                               font=('SF Mono', 12),
                               bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                               insertbackground=self.colors['text_primary'],
                               relief='flat', borderwidth=0,
                               padx=16, pady=14,
                               wrap='word')
        self.log_text.pack(fill='x')
        self.log_text.config(state='disabled')
    
    # ==================== COORDINATE CAPTURE ====================
    
    def start_coordinate_capture(self, target):
        """Start capturing mouse coordinates"""
        self.log_message(f"🎯 Starting coordinate capture for: {target}")
        self.capture_target = target
        self.capturing_coordinates = True
        
        if target == 'command_box':
            self.step2_status.config(text="👆 Move mouse to the command box, then press ENTER to save...",
                                    fg=self.colors['warning'])
            self.step2_btn.state(['disabled'])
        else:
            self.step3_status.config(text="👆 Move mouse to the send button, then press ENTER to save...",
                                    fg=self.colors['warning'])
            self.step3_btn.state(['disabled'])
        
        # Start showing live coordinates
        self.update_live_coordinates()
    
    def update_live_coordinates(self):
        """Show live mouse position during capture"""
        if self.capturing_coordinates:
            x, y = pyautogui.position()
            
            if self.capture_target == 'command_box':
                self.cmd_box_x_entry.delete(0, tk.END)
                self.cmd_box_x_entry.insert(0, str(x))
                self.cmd_box_y_entry.delete(0, tk.END)
                self.cmd_box_y_entry.insert(0, str(y))
            else:
                self.send_btn_x_entry.delete(0, tk.END)
                self.send_btn_x_entry.insert(0, str(x))
                self.send_btn_y_entry.delete(0, tk.END)
                self.send_btn_y_entry.insert(0, str(y))
            
            self.root.after(50, self.update_live_coordinates)
    
    def on_enter_pressed(self, event=None):
        """Handle Enter key press - save coordinates if capturing"""
        if self.capturing_coordinates:
            x, y = pyautogui.position()
            self.capturing_coordinates = False
            
            if self.capture_target == 'command_box':
                self.command_box_x = x
                self.command_box_y = y
                self.cmd_box_x_entry.delete(0, tk.END)
                self.cmd_box_x_entry.insert(0, str(x))
                self.cmd_box_y_entry.delete(0, tk.END)
                self.cmd_box_y_entry.insert(0, str(y))
                self.step2_status.config(text=f"✓ Command box location saved!", fg=self.colors['success'])
                self.step2_btn.state(['!disabled'])
                self.current_step = max(self.current_step, 2)

                # Sample color at command box coordinates for verification
                try:
                    screenshot = pyautogui.screenshot(region=(x-3, y-3, 6, 6))
                    pixels = [screenshot.getpixel((i, j)) for i in range(6) for j in range(6)]
                    avg_color = tuple(sum(c[i] for c in pixels) // len(pixels) for i in range(3))
                    self.log_message(f"✅ Command box coordinates saved: ({x}, {y}) - Color: RGB{avg_color}")
                except Exception as e:
                    self.log_message(f"✅ Command box coordinates saved: ({x}, {y}) - Color sampling failed: {e}")
            else:
                self.send_button_x = x
                self.send_button_y = y
                self.send_btn_x_entry.delete(0, tk.END)
                self.send_btn_x_entry.insert(0, str(x))
                self.send_btn_y_entry.delete(0, tk.END)
                self.send_btn_y_entry.insert(0, str(y))
                self.step3_status.config(text=f"✓ Send button location saved!", fg=self.colors['success'])
                self.step3_btn.state(['!disabled'])
                self.current_step = max(self.current_step, 3)

                # Sample color at send button coordinates for verification
                try:
                    screenshot = pyautogui.screenshot(region=(x-3, y-3, 6, 6))
                    pixels = [screenshot.getpixel((i, j)) for i in range(6) for j in range(6)]
                    avg_color = tuple(sum(c[i] for c in pixels) // len(pixels) for i in range(3))
                    self.log_message(f"✅ Send button coordinates saved: ({x}, {y}) - Color: RGB{avg_color}")
                except Exception as e:
                    self.log_message(f"✅ Send button coordinates saved: ({x}, {y}) - Color sampling failed: {e}")
            
            self.capture_target = None
            self.save_settings()
            self.update_step_states()
    
    def on_escape_pressed(self, event=None):
        """Cancel coordinate capture on Escape"""
        if self.capturing_coordinates:
            self.capturing_coordinates = False
            
            if self.capture_target == 'command_box':
                self.step2_status.config(text="Capture cancelled", fg=self.colors['text_secondary'])
                self.step2_btn.state(['!disabled'])
            else:
                self.step3_status.config(text="Capture cancelled", fg=self.colors['text_secondary'])
                self.step3_btn.state(['!disabled'])
            
            self.capture_target = None
    
    def on_coord_manual_edit(self, event=None):
        """Handle manual coordinate entry"""
        try:
            # Update command box coords
            x_val = self.cmd_box_x_entry.get()
            y_val = self.cmd_box_y_entry.get()
            if x_val.isdigit() and y_val.isdigit():
                self.command_box_x = int(x_val)
                self.command_box_y = int(y_val)
            
            # Update send button coords
            x_val = self.send_btn_x_entry.get()
            y_val = self.send_btn_y_entry.get()
            if x_val.isdigit() and y_val.isdigit():
                self.send_button_x = int(x_val)
                self.send_button_y = int(y_val)
            
            self.save_settings()
        except:
            pass
    
    # ==================== CSV HANDLING ====================
    
    def upload_csv(self):
        """Handle CSV file upload"""
        self.log_message("📁 Opening file dialog...")
        filepath = filedialog.askopenfilename(
            title="Select Commands CSV",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            self.log_message(f"📖 Reading CSV file: {filepath}")
            self.commands = []

            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
                
                # Skip first row (header) and get first column
                for i, row in enumerate(rows):
                    if i == 0:  # Skip header row
                        self.log_message(f"📋 Skipping header row: {row}")
                        continue
                    if row and row[0].strip():
                        command = row[0].strip()
                        self.commands.append(command)
                        if len(self.commands) <= 3:  # Log first few commands
                            self.log_message(f"📝 Loaded command {len(self.commands)}: '{command[:50]}{'...' if len(command) > 50 else ''}'")
            
            if not self.commands:
                raise ValueError("No commands found in file (remember: first row is skipped as header)")

            # Update UI
            self.log_message(f"✅ Successfully loaded {len(self.commands)} commands from CSV")
            filename = os.path.basename(filepath)
            self.file_label.config(text=f"📄 {filename}", fg=self.colors['success'])
            self.command_count_label.config(text=f"✓ Loaded {len(self.commands)} commands")
            
            # Show preview
            preview_text = "First 5 commands:\n"
            for i, cmd in enumerate(self.commands[:5]):
                preview_text += f"  {i+1}. {cmd[:60]}{'...' if len(cmd) > 60 else ''}\n"
            if len(self.commands) > 5:
                preview_text += f"  ... and {len(self.commands) - 5} more"
            
            self.preview_label.config(text=preview_text)
            self.preview_frame.pack(fill='x', pady=(10, 0))
            
            self.current_step = max(self.current_step, 4)
            self.log_message(f"Loaded {len(self.commands)} commands from {filename}")
            self.update_step_states()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load CSV:\n{str(e)}")
            self.log_message(f"Error loading CSV: {str(e)}")
    
    # ==================== EXECUTION ====================
    
    def validate_setup(self):
        """Check if all required settings are configured"""
        self.log_message("🔍 Validating setup...")
        errors = []
        
        if self.command_box_x is None or self.command_box_y is None:
            self.log_message("❌ Command box coordinates not set")
            errors.append("• Command box location not set (Step 2)")
        else:
            self.log_message(f"✅ Command box coordinates: ({self.command_box_x}, {self.command_box_y})")

        if self.send_button_x is None or self.send_button_y is None:
            self.log_message("❌ Send button coordinates not set")
            errors.append("• Send button location not set (Step 3)")
        else:
            self.log_message(f"✅ Send button coordinates: ({self.send_button_x}, {self.send_button_y})")

        if not self.commands:
            self.log_message("❌ No commands loaded")
            errors.append("• No commands loaded (Step 4)")
        else:
            self.log_message(f"✅ Commands loaded: {len(self.commands)} commands")
        
        try:
            wait_time_str = self.wait_time_entry.get()
            self.log_message(f"⏱️ Wait time setting: '{wait_time_str}'")
            wait = float(wait_time_str)
            if wait < 0.1:
                self.log_message("❌ Wait time too short (< 0.1s)")
                errors.append("• Wait time must be at least 0.1 seconds")
            else:
                self.log_message(f"✅ Wait time validated: {wait}s")
        except ValueError as e:
            self.log_message(f"❌ Invalid wait time: {e}")
            errors.append("• Invalid wait time")

        self.log_message(f"🔍 Validation complete: {len(errors)} errors found")
        return errors
    
    def run_test(self):
        """Run test with first command only"""
        errors = self.validate_setup()
        if errors:
            messagebox.showwarning("Setup Incomplete",
                                  "Please complete these steps first:\n\n" + "\n".join(errors))
            return

        # Quick PyAutoGUI test
        try:
            current_pos = pyautogui.position()
            self.log_message(f"PyAutoGUI working - mouse at {current_pos}")

            # Check active window
            try:
                import subprocess
                result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                      capture_output=True, text=True, timeout=5)
                active_app = result.stdout.strip()
                self.log_message(f"🎯 Active application: {active_app}")
            except Exception as e:
                self.log_message(f"⚠️ Could not detect active application: {e}")

        except Exception as e:
            self.log_message(f"❌ PyAutoGUI error: {e}")
            messagebox.showerror("PyAutoGUI Error", f"PyAutoGUI is not working: {e}")
            return
        
        # Check current active application before asking
        current_app = "Unknown"
        try:
            import subprocess
            result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                  capture_output=True, text=True, timeout=2)
            current_app = result.stdout.strip()
        except:
            pass

        response = messagebox.askokcancel(
            "🚨 FINAL CONFIRMATION REQUIRED!",
            f"This will run ONLY the first command:\n\n"
            f"'{self.commands[0][:50]}{'...' if len(self.commands[0]) > 50 else ''}'\n\n"
            f"⚠️ CURRENT ACTIVE APP: {current_app}\n\n"
            "🚨 ULTIMATE CHECKLIST:\n"
            "✅ Target app is OPEN\n"
            "✅ Target app is FRONTMOST (in front)\n"
            "✅ You CLICKED in target app's input field\n"
            "✅ Coordinates captured with target app active\n\n"
            "🎯 If ready, click OK - 5 second countdown begins\n\n"
            "❌ If you see clicks in Daniel's Command Runner,\n"
            "   STOP and recapture coordinates!\n\n"
            "Are you 100% sure target app is active?"
        )

        if not response:
            return
        
        if response:
            self.log_message("🧪 Starting test execution...")
            self.log_message("⚠️ IMPORTANT: Make sure your target application is ACTIVE and FRONTMOST!")
            self.run_btn.state(['disabled'])
            self.test_btn.state(['disabled'])
            
            # Run single command
            thread = threading.Thread(target=self._run_single_command_test, daemon=True)
            thread.start()
    
    def _run_single_command_test(self):
        """Execute test with first command"""
        time.sleep(3)

        try:
            command = self.commands[0]

            # Validate coordinates
            if self.command_box_x is None or self.command_box_y is None:
                raise ValueError("Command box coordinates not set")
            if self.send_button_x is None or self.send_button_y is None:
                raise ValueError("Send button coordinates not set")

            # Get current mouse position before any clicks
            before_pos = pyautogui.position()
            self.root.after(0, lambda: self.log_message(f"📍 Mouse was at: {before_pos}"))

            self.root.after(0, lambda: self.log_message(f"Test: Clicking command box at ({self.command_box_x}, {self.command_box_y})"))

            # Click command box multiple times for focus
            for i in range(3):
                try:
                    pyautogui.click(self.command_box_x, self.command_box_y)
                    self.root.after(0, lambda i=i: self.log_message(f"✅ Test: Click {i+1} on command box: SUCCESS"))
                    time.sleep(0.2)
                except Exception as e:
                    self.root.after(0, lambda i=i, e=e: self.log_message(f"❌ Test: Click {i+1} on command box FAILED: {e}"))
                    # Attempt alternative click if primary fails
                    try:
                        pyautogui.moveTo(self.command_box_x, self.command_box_y)
                        pyautogui.mouseDown()
                        pyautogui.mouseUp()
                        self.root.after(0, lambda i=i: self.log_message(f"✅ Test: Alternative click {i+1} on command box: SUCCESS"))
                    except Exception as e2:
                        self.root.after(0, lambda i=i, e2=e2: self.log_message(f"❌ Test: Alternative click {i+1} also FAILED: {e2}"))
                    raise

            # Final mouse position check after command box clicks
            final_pos = pyautogui.position()
            self.root.after(0, lambda: self.log_message(f"📍 Mouse after command box clicks: {final_pos}"))

            time.sleep(0.3)

            self.root.after(0, lambda: self.log_message("Test: Clearing text"))

            # Clear and type
            try:
                pyautogui.hotkey('ctrl' if os.name == 'nt' else 'command', 'a')
                self.root.after(0, lambda: self.log_message("✅ Test: Select all (Ctrl+A): SUCCESS"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Test: Select all (Ctrl+A) FAILED: {e}"))
                raise

            time.sleep(0.1)

            self.root.after(0, lambda: self.log_message(f"Test: Typing '{command[:30]}{'...' if len(command) > 30 else ''}'"))

            # Use clipboard for reliable text entry
            try:
                self._type_text(command)
                self.root.after(0, lambda: self.log_message("✅ Test: Text typing via clipboard: SUCCESS"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Test: Text typing FAILED: {e}"))
                raise

            time.sleep(0.3)

            # Get mouse position before send button click
            before_send_pos = pyautogui.position()
            self.root.after(0, lambda: self.log_message(f"📍 Mouse before send button: {before_send_pos}"))

            self.root.after(0, lambda: self.log_message(f"Test: Clicking send button at ({self.send_button_x}, {self.send_button_y})"))

            # Click send
            try:
                pyautogui.click(self.send_button_x, self.send_button_y)
                self.root.after(0, lambda: self.log_message("✅ Test: Send button click: SUCCESS"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Test: Send button click FAILED: {e}"))
                raise

            # Get mouse position after send button click
            after_send_pos = pyautogui.position()
            self.root.after(0, lambda: self.log_message(f"📍 Mouse after send button: {after_send_pos}"))

            self.root.after(0, self._on_test_complete)
            
        except pyautogui.FailSafeException:
            self.root.after(0, lambda: self._on_error("Emergency stop - mouse moved to corner"))
        except Exception as e:
            self.root.after(0, lambda: self._on_error(str(e)))
    
    def _on_test_complete(self):
        """Handle test completion"""
        self.log_message("✓ Test command sent successfully!")
        self.run_btn.state(['!disabled'])
        self.test_btn.state(['!disabled'])
        
        # Ask to continue
        response = messagebox.askyesno(
            "Test Complete",
            "The test command was sent!\n\n"
            "Did it work correctly?\n\n"
            "Click 'Yes' to run ALL remaining commands\n"
            "Click 'No' to adjust settings"
        )
        
        if response:
            self.current_command_index = 1  # Skip first command (already done)
            self.start_execution(skip_first=True)
    
    def start_execution(self, skip_first=False):
        """Start running all commands"""
        errors = self.validate_setup()
        if errors:
            messagebox.showwarning("Setup Incomplete",
                                  "Please complete these steps first:\n\n" + "\n".join(errors))
            return
        
        if not skip_first:
            # Check current active application
            current_app = "Unknown"
            try:
                import subprocess
                result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                      capture_output=True, text=True, timeout=2)
                current_app = result.stdout.strip()
            except:
                pass

            response = messagebox.askokcancel(
                "Start Full Execution - CLICK IN TARGET APP!",
                f"Ready to run {len(self.commands)} commands.\n\n"
                f"⚠️ CURRENT ACTIVE APP: {current_app}\n\n"
                "🚨 CRITICAL SEQUENCE - Do THIS:\n"
                "1. ALT+TAB or CMD+TAB to your target app\n"
                "2. CLICK INSIDE the target app's input field\n"
                "3. Make sure target app is FRONTMOST\n"
                "4. Click OK - you have 5 seconds\n\n"
                "🎯 Automation will click 3 times at coordinates\n"
                "   to ensure target app focus!\n\n"
                "❌ If clicks appear in wrong app,\n"
                "   STOP and recapture coordinates!\n\n"
                "Safety:\n"
                "• Mouse to corner = emergency stop\n"
                "• Pause button works anytime\n\n"
                "Ready?"
            )
            
            if not response:
                self.log_message("❌ User cancelled full execution")
                return

            self.log_message("▶️ Starting full command execution...")
            self.current_command_index = 0
        
        # Get wait time
        try:
            self.wait_time = float(self.wait_time_entry.get())
        except ValueError:
            self.wait_time = 3.0
        
        # Update UI state
        self.log_message("⚙️ Preparing execution environment...")
        self.is_running = True
        self.is_paused = False
        self.stop_requested = False

        self.run_btn.state(['disabled'])
        self.test_btn.state(['disabled'])
        self.pause_btn.state(['!disabled'])
        self.stop_btn.state(['!disabled'])
        self.status_label.config(text="Running...", fg=self.colors['success'])

        # Start execution thread
        self.log_message("🧵 Starting execution thread...")
        thread = threading.Thread(target=self._execute_commands, daemon=True)
        thread.start()
        self.log_message("✅ Execution thread started")
    
    def _execute_commands(self):
        """Main execution loop"""
        self.log_message(f"🚀 Execution thread started - processing {len(self.commands)} commands")

        # Check active application at start
        try:
            import subprocess
            result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                  capture_output=True, text=True, timeout=2)
            active_app = result.stdout.strip()
            self.root.after(0, lambda: self.log_message(f"🎯 Active application at start: {active_app}"))
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"⚠️ Could not detect active app: {e}"))

        if self.current_command_index == 0:
            self.root.after(0, lambda: self.log_message("⏳ Starting in 5 seconds..."))
            self.root.after(0, lambda: self.log_message("⚠️ Keep target application ACTIVE during execution!"))

            # Final application check
            try:
                import subprocess
                result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                      capture_output=True, text=True, timeout=1)
                final_app = result.stdout.strip()
                self.root.after(0, lambda: self.log_message(f"🎯 FINAL CHECK - Active app: {final_app}"))
                if 'python' in final_app.lower() or 'daniel' in final_app.lower():
                    self.root.after(0, lambda: self.log_message("🚨 WARNING: Still in Daniel's Command Runner! Automation will fail!"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"⚠️ Could not check final app: {e}"))

            # Countdown with visual feedback
            for i in range(5, 0, -1):
                self.root.after(0, lambda i=i: self.log_message(f"⏰ {i} seconds... SWITCH TO TARGET APP NOW!"))
                self.status_label.config(text=f"⏰ SWITCH TO TARGET APP - {i} seconds!", fg=self.colors['destructive'])
                self.root.update()  # Force GUI update
                time.sleep(1)

            self.status_label.config(text="Running automation...", fg=self.colors['success'])
            self.root.after(0, lambda: self.log_message("🚀 Starting automation now!"))

            # Final check of active application
            try:
                import subprocess
                result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                      capture_output=True, text=True, timeout=1)
                final_app = result.stdout.strip()
                self.root.after(0, lambda: self.log_message(f"🎯 Final active application: {final_app}"))

                # Warn if still in Daniel's Command Runner
                if 'python' in final_app.lower() or 'daniel' in final_app.lower():
                    self.root.after(0, lambda: self.log_message("⚠️ WARNING: Still in Daniel's Command Runner! Switch to target app!"))

            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"⚠️ Could not check final active app: {e}"))

        total = len(self.commands)
        self.log_message(f"📊 Total commands to execute: {total}")
        
        while self.current_command_index < total:
            # Check for stop
            if self.stop_requested:
                self.root.after(0, self._on_stopped)
                return
            
            # Check for pause
            while self.is_paused:
                if self.stop_requested:
                    self.root.after(0, self._on_stopped)
                    return
                time.sleep(0.1)
            
            command = self.commands[self.current_command_index]
            idx = self.current_command_index
            
            # Update progress
            progress = ((idx + 1) / total) * 100
            self.root.after(0, lambda p=progress, i=idx, t=total: self._update_progress(p, i, t))
            
            try:
                # Validate coordinates
                if self.command_box_x is None or self.command_box_y is None:
                    raise ValueError("Command box coordinates not set")
                if self.send_button_x is None or self.send_button_y is None:
                    raise ValueError("Send button coordinates not set")

                # Check what's actually at the coordinates (screen sampling)
                try:
                    # Sample a larger area around the command box coordinates
                    region_size = 20
                    screenshot = pyautogui.screenshot(region=(self.command_box_x-region_size//2, self.command_box_y-region_size//2, region_size, region_size))
                    # Get average color
                    pixels = []
                    for x in range(region_size):
                        for y in range(region_size):
                            pixels.append(screenshot.getpixel((x, y)))
                    avg_color = tuple(sum(c[i] for c in pixels) // len(pixels) for i in range(3))
                    self.root.after(0, lambda: self.log_message(f"🎨 Screen color at command box: RGB{avg_color}"))

                    # Check if coordinates are within screen bounds
                    screen_width, screen_height = pyautogui.size()
                    if not (0 <= self.command_box_x <= screen_width and 0 <= self.command_box_y <= screen_height):
                        self.root.after(0, lambda: self.log_message(f"🚨 COORDINATES OUT OF BOUNDS! Screen: {screen_width}x{screen_height}, Target: ({self.command_box_x}, {self.command_box_y})"))
                    elif not (0 <= self.send_button_x <= screen_width and 0 <= self.send_button_y <= screen_height):
                        self.root.after(0, lambda: self.log_message(f"🚨 SEND BUTTON OUT OF BOUNDS! Screen: {screen_width}x{screen_height}, Target: ({self.send_button_x}, {self.send_button_y})"))
                    else:
                        self.root.after(0, lambda: self.log_message(f"✅ Coordinates within screen bounds: {screen_width}x{screen_height}"))

                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"⚠️ Could not sample screen: {e}"))

                # Check active application
                try:
                    import subprocess
                    result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                                          capture_output=True, text=True, timeout=2)
                    active_app = result.stdout.strip()
                    self.root.after(0, lambda: self.log_message(f"🎯 Active application: {active_app}"))

                    # Warn if coordinates might be wrong
                    if 'python' in active_app.lower() or 'cursor' in active_app.lower():
                        self.root.after(0, lambda: self.log_message("⚠️ WARNING: Coordinates captured in wrong application!"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"⚠️ Could not detect active app: {e}"))

                # Debug logging
                self.root.after(0, lambda: self.log_message(f"🖱️ Clicking command box at ({self.command_box_x}, {self.command_box_y})"))

                # Get current mouse position before any clicks
                before_pos = pyautogui.position()
                self.root.after(0, lambda: self.log_message(f"📍 Mouse was at: {before_pos}"))

                # Take screenshot before clicks to verify application is responding
                try:
                    screenshot_before = pyautogui.screenshot(region=(self.command_box_x-20, self.command_box_y-20, 40, 40))
                    self.root.after(0, lambda: self.log_message("📸 Screenshot taken before clicks for verification"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"⚠️ Could not take before screenshot: {e}"))

                # Click command box multiple times to ensure focus
                for i in range(3):
                    try:
                        # Log before click
                        self.root.after(0, lambda i=i: self.log_message(f"🖱️ Attempting click {i+1} at ({self.command_box_x}, {self.command_box_y})"))

                        # Move mouse to position first
                        pyautogui.moveTo(self.command_box_x, self.command_box_y, duration=0.1)

                        # Verify mouse moved
                        actual_pos = pyautogui.position()
                        distance = ((actual_pos[0] - self.command_box_x) ** 2 + (actual_pos[1] - self.command_box_y) ** 2) ** 0.5
                        if distance > 10:
                            self.root.after(0, lambda: self.log_message(f"⚠️ Mouse positioning failed! Distance: {distance:.1f} pixels"))

                        # Perform click
                        pyautogui.click(self.command_box_x, self.command_box_y)
                        self.root.after(0, lambda i=i: self.log_message(f"✅ Click {i+1} on command box: SUCCESS"))

                        time.sleep(0.3)  # Longer delay

                    except Exception as e:
                        self.root.after(0, lambda i=i, e=e: self.log_message(f"❌ Click {i+1} on command box FAILED: {e}"))
                        # Try alternative method
                        try:
                            self.root.after(0, lambda i=i: self.log_message(f"🔄 Trying alternative click method {i+1}"))
                            pyautogui.mouseDown(self.command_box_x, self.command_box_y, button='left')
                            time.sleep(0.1)
                            pyautogui.mouseUp(self.command_box_x, self.command_box_y, button='left')
                            self.root.after(0, lambda i=i: self.log_message(f"✅ Alternative click {i+1} completed"))
                        except Exception as e2:
                            self.root.after(0, lambda i=i, e2=e2: self.log_message(f"❌ Alternative click {i+1} also FAILED: {e2}"))
                        raise

                # Final mouse position check
                final_pos = pyautogui.position()
                self.root.after(0, lambda: self.log_message(f"📍 Mouse after focus clicks: {final_pos}"))

                # Debug logging
                self.root.after(0, lambda: self.log_message("⌨️ Clearing text with Ctrl+A"))

                # Clear and type
                try:
                    pyautogui.hotkey('ctrl' if os.name == 'nt' else 'command', 'a')
                    self.root.after(0, lambda: self.log_message("✅ Select all (Ctrl+A): SUCCESS"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"❌ Select all (Ctrl+A) FAILED: {e}"))
                    raise

                time.sleep(0.1)

                # Test basic keyboard input
                try:
                    pyautogui.press('a')
                    self.root.after(0, lambda: self.log_message("✅ Test keystroke 'a': SUCCESS"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"❌ Test keystroke 'a' FAILED: {e}"))

                time.sleep(0.1)

                # Clear the test character
                try:
                    pyautogui.press('backspace')
                    self.root.after(0, lambda: self.log_message("✅ Backspace test: SUCCESS"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"❌ Backspace test FAILED: {e}"))

                time.sleep(0.1)

                # Debug logging
                self.root.after(0, lambda: self.log_message(f"Typing command: {command[:30]}{'...' if len(command) > 30 else ''}"))

                # Type command
                self._type_text(command)
                time.sleep(0.3)

                # Verify application responded to input
                try:
                    screenshot_after = pyautogui.screenshot(region=(self.command_box_x-20, self.command_box_y-20, 40, 40))
                    # Simple check if screen changed (indicating text was entered)
                    if screenshot_before and screenshot_after:
                        # Compare a few pixels to see if anything changed
                        changes = 0
                        for x in range(10, 30):
                            for y in range(10, 30):
                                if screenshot_before.getpixel((x, y)) != screenshot_after.getpixel((x, y)):
                                    changes += 1
                        if changes > 50:  # Significant visual changes
                            self.root.after(0, lambda: self.log_message(f"✅ Visual feedback detected: {changes} pixels changed"))
                        else:
                            self.root.after(0, lambda: self.log_message(f"⚠️ Limited visual feedback: only {changes} pixels changed"))
                    else:
                        self.root.after(0, lambda: self.log_message("⚠️ Could not verify visual feedback"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"⚠️ Could not check visual feedback: {e}"))

                # Debug logging
                self.root.after(0, lambda: self.log_message(f"🖱️ Clicking send button at ({self.send_button_x}, {self.send_button_y})"))

                # Get mouse position before send button click
                before_send_pos = pyautogui.position()
                self.root.after(0, lambda: self.log_message(f"📍 Mouse before send button: {before_send_pos}"))

                # Move mouse to send button position first
                try:
                    pyautogui.moveTo(self.send_button_x, self.send_button_y, duration=0.1)

                    # Verify mouse moved
                    actual_pos = pyautogui.position()
                    distance = ((actual_pos[0] - self.send_button_x) ** 2 + (actual_pos[1] - self.send_button_y) ** 2) ** 0.5
                    if distance > 10:
                        self.root.after(0, lambda: self.log_message(f"⚠️ Send button positioning failed! Distance: {distance:.1f} pixels"))

                    # Perform click
                    pyautogui.click(self.send_button_x, self.send_button_y)
                    self.root.after(0, lambda: self.log_message("✅ Send button click: SUCCESS"))

                except Exception as e:
                    self.root.after(0, lambda e=e: self.log_message(f"❌ Send button click FAILED: {e}"))
                    # Try alternative method
                    try:
                        self.root.after(0, lambda: self.log_message("🔄 Trying alternative send button click"))
                        pyautogui.mouseDown(self.send_button_x, self.send_button_y, button='left')
                        time.sleep(0.1)
                        pyautogui.mouseUp(self.send_button_x, self.send_button_y, button='left')
                        self.root.after(0, lambda: self.log_message("✅ Alternative send button click completed"))
                    except Exception as e2:
                        self.root.after(0, lambda e2=e2: self.log_message(f"❌ Alternative send button click also FAILED: {e2}"))
                    raise

                # Check mouse position after send button click
                after_send_pos = pyautogui.position()
                self.root.after(0, lambda: self.log_message(f"📍 Mouse after send button: {after_send_pos}"))
                
                # Log
                cmd_display = command[:40] + '...' if len(command) > 40 else command
                self.root.after(0, lambda c=cmd_display, i=idx: self.log_message(f"[{i+1}] Sent: {c}"))
                
                # Wait
                if self.use_trigger_var.get():
                    self._wait_for_trigger()
                else:
                    time.sleep(self.wait_time)
                
                self.current_command_index += 1
                
            except pyautogui.FailSafeException:
                self.root.after(0, lambda: self._on_error("Emergency stop - mouse moved to corner"))
                return
            except Exception as e:
                # Log the detailed error for debugging
                error_msg = f"Automation error: {str(e)}\nCommand: {command}\nCoords: ({self.command_box_x}, {self.command_box_y}) -> ({self.send_button_x}, {self.send_button_y})"
                self.root.after(0, lambda: self.log_message(f"ERROR: {str(e)}"))
                self.root.after(0, lambda err=error_msg: self._on_error(err))
                return
        
        self.log_message("🎉 All commands executed successfully!")
        self.root.after(0, self._on_complete)
    
    def _type_text(self, text):
        """Type text reliably using clipboard"""
        self.log_message(f"⌨️ Typing text: '{text[:30]}{'...' if len(text) > 30 else ''}'")
        import subprocess

        if os.name == 'nt':  # Windows
            # Use pyperclip approach
            try:
                self.log_message("📋 Windows: Using pyperclip for clipboard")
                import pyperclip
                pyperclip.copy(text)
                self.log_message("📋 Windows: Text copied to clipboard")
                pyautogui.hotkey('ctrl', 'v')
                self.log_message("📋 Windows: Paste command sent")
            except Exception as e:
                self.log_message(f"❌ Windows clipboard failed: {e}")
                # Fallback to direct typing
                for char in text:
                    if char.isascii():
                        pyautogui.press(char) if len(char) == 1 else pyautogui.write(char)
                    time.sleep(0.01)
        else:  # Mac/Linux
            # Use pbcopy on Mac
            try:
                self.log_message("🍎 Mac: Using pbcopy for clipboard")
                process = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
                process.communicate(text.encode('utf-8'))
                self.log_message("🍎 Mac: Text copied to clipboard")
                pyautogui.hotkey('command', 'v')
                self.log_message("🍎 Mac: Paste command sent")
            except Exception as e:
                self.log_message(f"❌ Mac clipboard failed: {e}")
                # Fallback
                pyautogui.write(text)
    
    def _wait_for_trigger(self):
        """Wait for external trigger file"""
        trigger_path = self.trigger_file_entry.get().strip()
        
        if not trigger_path:
            time.sleep(self.wait_time)
            return
        
        # Remove existing trigger file
        try:
            if os.path.exists(trigger_path):
                os.remove(trigger_path)
        except:
            pass
        
        # Wait for file to appear (with timeout)
        timeout = 300  # 5 minutes
        start = time.time()
        
        while not os.path.exists(trigger_path):
            if self.stop_requested or self.is_paused:
                return
            if time.time() - start > timeout:
                self.root.after(0, lambda: self.log_message("⚠️ Trigger timeout, using default wait"))
                time.sleep(self.wait_time)
                return
            time.sleep(0.5)
        
        # Remove trigger file
        try:
            os.remove(trigger_path)
        except:
            pass
    
    def _update_progress(self, progress, current_idx, total):
        """Update progress display"""
        self.progress_var.set(progress)
        self.progress_text.config(text=f"Command {current_idx + 1} of {total} ({progress:.0f}%)")
    
    def toggle_pause(self):
        """Toggle pause state"""
        if self.is_paused:
            self.is_paused = False
            self.pause_btn.config(text="⏸ Pause")
            self.status_label.config(text="Running...", fg=self.colors['success'])
            self.log_message("▶ Resumed")
        else:
            self.is_paused = True
            self.pause_btn.config(text="▶ Resume")
            self.status_label.config(text="⏸ Paused", fg=self.colors['warning'])
            self.log_message("⏸ Paused - click Resume to continue")
    
    def stop_execution(self):
        """Stop execution"""
        self.stop_requested = True
        self.log_message("Stopping...")
    
    def _on_complete(self):
        """Handle completion"""
        self.is_running = False
        self.progress_var.set(100)
        self.status_label.config(text=f"✓ Completed all {len(self.commands)} commands!", fg=self.colors['success'])
        self.progress_text.config(text="Done!")
        self.log_message(f"🎉 All {len(self.commands)} commands completed successfully!")
        self._restore_buttons()
        messagebox.showinfo("Complete", f"Successfully ran all {len(self.commands)} commands!")
    
    def _on_stopped(self):
        """Handle stop"""
        self.is_running = False
        self.status_label.config(text=f"Stopped at command {self.current_command_index + 1}", 
                                fg=self.colors['warning'])
        self.log_message(f"⏹ Stopped at command {self.current_command_index + 1}")
        self._restore_buttons()
    
    def _on_error(self, error_msg):
        """Handle error"""
        self.log_message(f"🚨 Execution error occurred: {error_msg}")
        self.is_running = False
        self.status_label.config(text="Error occurred", fg=self.colors['destructive'])
        self.log_message(f"❌ Error: {error_msg}")
        self._restore_buttons()
        messagebox.showerror("Error", f"An error occurred:\n{error_msg}")
    
    def _restore_buttons(self):
        """Restore button states"""
        self.log_message("🔄 Restoring button states after execution")
        self.run_btn.state(['!disabled'])
        self.test_btn.state(['!disabled'])
        self.pause_btn.state(['disabled'])
        self.stop_btn.state(['disabled'])
    
    # ==================== UTILITIES ====================
    
    def log_message(self, message):
        """Add message to log"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")  # Also print to console

        if not hasattr(self, 'log_text'):
            return  # Log text not created yet

        self.log_text.config(state='normal')
        self.log_text.insert('end', f"[{timestamp}] {message}\n")
        self.log_text.see('end')
        self.log_text.config(state='disabled')
    
    def update_step_states(self):
        """Update UI based on completed steps"""
        if hasattr(self, 'status_label'):
            # Check if ready to run
            errors = self.validate_setup()
            if not errors:
                self.status_label.config(text="✓ All set! Ready to run.", fg=self.colors['success'])
                self.run_btn.state(['!disabled'])
                self.test_btn.state(['!disabled'])
            else:
                self.status_label.config(text="Complete all steps above to begin", fg=self.colors['text_secondary'])
    
    def save_settings(self):
        """Save settings to file"""
        self.log_message("💾 Saving settings...")
        settings = {
            'command_box_x': self.command_box_x,
            'command_box_y': self.command_box_y,
            'send_button_x': self.send_button_x,
            'send_button_y': self.send_button_y,
            'wait_time': self.wait_time_entry.get() if hasattr(self, 'wait_time_entry') else '3.0'
        }
        
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f)
        except:
            pass
    
    def load_saved_settings(self):
        """Load previously saved settings"""
        try:
            self.log_message(f"📂 Loading settings from: {self.settings_file}")
            with open(self.settings_file, 'r') as f:
                settings = json.load(f)
            
            if settings.get('command_box_x') is not None:
                self.command_box_x = settings['command_box_x']
                self.command_box_y = settings['command_box_y']
            
            if settings.get('send_button_x') is not None:
                self.send_button_x = settings['send_button_x']
                self.send_button_y = settings['send_button_y']
            
        except:
            pass
    
    def show_help(self):
        """Show help dialog"""
        help_text = """
QUICK GUIDE
═══════════

1️⃣ OPEN YOUR CONSOLE
   Open the software where you want to enter commands.
   Keep it visible alongside this window.

2️⃣ SET COMMAND BOX LOCATION
   Click 'Start Capture', move mouse to where you
   type commands, press ENTER to save.

3️⃣ SET SEND BUTTON LOCATION
   Same process - capture where to click to send.

4️⃣ UPLOAD COMMANDS
   Select a CSV file. One column only.
   First row (header) is automatically skipped.

5️⃣ SET TIMING
   How long to wait between commands.
   Or use external trigger for precise timing.

6️⃣ RUN!
   Test with one command first, then run all.


SAFETY TIPS
═══════════
• Move mouse to any screen corner = Emergency Stop
• Pause button works anytime during execution
• Don't move target window after setting locations


CSV FILE FORMAT
═══════════════
Your CSV should look like this:

    Commands
    show version
    show interfaces
    configure terminal
    hostname MyRouter
    exit

(First row is skipped, one command per row)
"""
        messagebox.showinfo("Help - How to Use", help_text)
    
    def on_closing(self):
        """Handle window close"""
        if self.is_running:
            if messagebox.askokcancel("Quit", "Commands are still running. Stop and quit?"):
                self.stop_requested = True
                time.sleep(0.5)
                self.root.destroy()
        else:
            self.save_settings()
            self.root.destroy()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()


# ==================== ENTRY POINT ====================

if __name__ == "__main__":
    app = DanielsCommandRunner()
    app.run()
