"""
Main GUI Window for Call of Dragons Farmer
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import logging
import threading
from typing import Dict, List
import json
from pathlib import Path

from automation.task_manager import TaskManager
from emulator.ldplayer_controller import LDPlayerController
from automation.image_validator import ImageValidator

class CallOfDragonsFarmerGUI:
    """Main GUI application window"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.root = tk.Tk()
        self.task_manager = TaskManager()
        self.emulator_controller = LDPlayerController()
        self.image_validator = ImageValidator()
        
        # GUI state
        self.emulator_vars = {}  # Stores which emulators are selected
        self.task_vars = {}      # Stores which tasks are selected for each emulator
        self.running = False
        
        self.setup_gui()
        self.load_configuration()
    
    def setup_gui(self):
        """Setup the main GUI layout"""
        self.root.title("Call of Dragons Farmer")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Call of Dragons Farmer", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Emulator selection frame
        self.create_emulator_frame(main_frame)
        
        # Task selection frame
        self.create_task_frame(main_frame)
        
        # Log frame
        self.create_log_frame(main_frame)
        
        # Control buttons
        self.create_control_frame(main_frame)
    
    def create_emulator_frame(self, parent):
        """Create emulator selection frame"""
        emulator_frame = ttk.LabelFrame(parent, text="Emulator Selection", padding="10")
        emulator_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N), padx=(0, 10))
        
        # Refresh button
        refresh_btn = ttk.Button(emulator_frame, text="Refresh Emulators", 
                                command=self.refresh_emulators)
        refresh_btn.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        # Emulators listbox with scrollbar
        self.emulator_listbox = tk.Listbox(emulator_frame, selectmode=tk.MULTIPLE, height=8)
        scrollbar_emulator = ttk.Scrollbar(emulator_frame, orient=tk.VERTICAL, 
                                          command=self.emulator_listbox.yview)
        self.emulator_listbox.configure(yscrollcommand=scrollbar_emulator.set)
        
        self.emulator_listbox.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_emulator.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        emulator_frame.columnconfigure(0, weight=1)
        emulator_frame.rowconfigure(1, weight=1)
    
    def create_task_frame(self, parent):
        """Create task selection frame"""
        task_frame = ttk.LabelFrame(parent, text="Task Selection", padding="10")
        task_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N))
        
        # Available tasks
        self.tasks = [
            {"name": "Task 1 - Basic Farming", "id": "task1", "description": "Basic resource collection"},
            {"name": "Task 2 - Event Participation", "id": "task2", "description": "Participate in daily events"},
            {"name": "Task 3 - Alliance Activities", "id": "task3", "description": "Alliance help and donations"},
            {"name": "Task 4 - Research Queue", "id": "task4", "description": "Manage research queue"},
            {"name": "Task 5 - Building Upgrades", "id": "task5", "description": "Monitor and upgrade buildings"},
        ]
        
        # Create checkboxes for tasks
        self.task_checkboxes = {}
        for i, task in enumerate(self.tasks):
            var = tk.BooleanVar()
            checkbox = ttk.Checkbutton(task_frame, text=task["name"], variable=var)
            checkbox.grid(row=i, column=0, sticky=tk.W, pady=2)
            self.task_checkboxes[task["id"]] = var
        
        task_frame.columnconfigure(0, weight=1)
    
    def create_log_frame(self, parent):
        """Create log display frame"""
        log_frame = ttk.LabelFrame(parent, text="Activity Log", padding="10")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Clear log button
        clear_btn = ttk.Button(log_frame, text="Clear Log", command=self.clear_log)
        clear_btn.grid(row=1, column=0, sticky=tk.E, pady=(5, 0))
        
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
    
    def create_control_frame(self, parent):
        """Create control buttons frame"""
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        # Start button
        self.start_btn = ttk.Button(control_frame, text="Start Automation", 
                                   command=self.start_automation, style="Accent.TButton")
        self.start_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Stop button
        self.stop_btn = ttk.Button(control_frame, text="Stop Automation", 
                                  command=self.stop_automation, state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=1, padx=(0, 10))
        
        # Status label
        self.status_label = ttk.Label(control_frame, text="Ready", foreground="green")
        self.status_label.grid(row=0, column=2, padx=(20, 0))
    
    def refresh_emulators(self):
        """Refresh the list of available emulators"""
        self.log_message("Refreshing emulator list...")
        try:
            emulators = self.emulator_controller.get_emulator_list()
            self.emulator_listbox.delete(0, tk.END)
            
            for emulator in emulators:
                self.emulator_listbox.insert(tk.END, f"{emulator['name']} ({emulator['status']})")
            
            self.log_message(f"Found {len(emulators)} emulators")
        except Exception as e:
            self.log_message(f"Error refreshing emulators: {e}")
            messagebox.showerror("Error", f"Failed to refresh emulators: {e}")
    
    def start_automation(self):
        """Start the automation process"""
        selected_indices = self.emulator_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("Warning", "Please select at least one emulator")
            return
        
        selected_tasks = [task_id for task_id, var in self.task_checkboxes.items() if var.get()]
        if not selected_tasks:
            messagebox.showwarning("Warning", "Please select at least one task")
            return
        
        self.running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Running", foreground="orange")
        
        # Start automation in a separate thread
        automation_thread = threading.Thread(target=self._run_automation, 
                                            args=(selected_indices, selected_tasks))
        automation_thread.daemon = True
        automation_thread.start()
    
    def stop_automation(self):
        """Stop the automation process"""
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Stopping...", foreground="red")
        self.log_message("Stopping automation...")
    
    def _run_automation(self, selected_indices, selected_tasks):
        """Run automation in background thread"""
        try:
            for index in selected_indices:
                if not self.running:
                    break
                
                emulator_name = self.emulator_listbox.get(index).split(" (")[0]
                self.log_message(f"Starting automation for emulator: {emulator_name}")
                
                # Start emulator
                self.log_message(f"Starting emulator: {emulator_name}")
                success = self.emulator_controller.start_emulator(emulator_name)
                
                if not success:
                    self.log_message(f"Failed to start emulator: {emulator_name}")
                    continue
                
                # Wait for emulator to load
                self.log_message("Waiting for emulator to load...")
                self.emulator_controller.wait_for_emulator_ready(emulator_name)
                
                # Launch Call of Dragons
                self.log_message("Launching Call of Dragons...")
                self.emulator_controller.launch_game("Call of Dragons")
                
                # Wait 60 seconds
                self.log_message("Waiting 60 seconds for game to load...")
                import time
                time.sleep(60)
                
                # Verify game launched
                self.log_message("Verifying game launch...")
                if self.image_validator.verify_game_launched():
                    self.log_message("Game successfully launched!")
                    
                    # Run selected tasks
                    for task_id in selected_tasks:
                        if not self.running:
                            break
                        self.log_message(f"Running task: {task_id}")
                        self.task_manager.run_task(task_id, emulator_name)
                else:
                    self.log_message("Failed to verify game launch")
        
        except Exception as e:
            self.log_message(f"Automation error: {e}")
        
        finally:
            if self.running:
                self.running = False
                self.root.after(0, self._automation_finished)
    
    def _automation_finished(self):
        """Called when automation finishes"""
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Finished", foreground="green")
        self.log_message("Automation completed")
    
    def log_message(self, message):
        """Add a message to the log"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        # Thread-safe GUI update
        self.root.after(0, lambda: self._append_to_log(log_entry))
        
        # Also log to file
        self.logger.info(message)
    
    def _append_to_log(self, text):
        """Append text to log widget (called from main thread)"""
        self.log_text.insert(tk.END, text)
        self.log_text.see(tk.END)
    
    def clear_log(self):
        """Clear the log display"""
        self.log_text.delete(1.0, tk.END)
    
    def load_configuration(self):
        """Load configuration from file"""
        config_file = Path("config/settings.json")
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                # Apply configuration settings here
                self.log_message("Configuration loaded")
            except Exception as e:
                self.log_message(f"Error loading configuration: {e}")
    
    def save_configuration(self):
        """Save current configuration to file"""
        config_dir = Path("config")
        config_dir.mkdir(exist_ok=True)
        
        config = {
            "selected_tasks": {task_id: var.get() for task_id, var in self.task_checkboxes.items()},
            # Add other configuration items here
        }
        
        try:
            with open(config_dir / "settings.json", 'w') as f:
                json.dump(config, f, indent=2)
            self.log_message("Configuration saved")
        except Exception as e:
            self.log_message(f"Error saving configuration: {e}")
    
    def on_closing(self):
        """Handle application closing"""
        if self.running:
            if messagebox.askokcancel("Quit", "Automation is running. Are you sure you want to quit?"):
                self.running = False
                self.save_configuration()
                self.root.destroy()
        else:
            self.save_configuration()
            self.root.destroy()
    
    def run(self):
        """Start the GUI application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.refresh_emulators()
        self.log_message("Call of Dragons Farmer started")
        self.root.mainloop()
