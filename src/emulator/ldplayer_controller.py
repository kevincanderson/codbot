"""
LDPlayer Emulator Controller
Handles starting, stopping, and managing LDPlayer emulator instances
"""

import subprocess
import time
import logging
import psutil
from typing import List, Dict, Optional
from pathlib import Path

class LDPlayerController:
    """Controller for LDPlayer emulator instances"""
    
    def __init__(self, ldplayer_path: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        
        # Try to find LDPlayer installation path
        if ldplayer_path:
            self.ldplayer_path = Path(ldplayer_path)
        else:
            self.ldplayer_path = self._find_ldplayer_path()
        
        self.console_path = self.ldplayer_path / "ldconsole.exe" if self.ldplayer_path else None
        
    def _find_ldplayer_path(self) -> Optional[Path]:
        """Find LDPlayer installation path"""
        # Common installation paths
        common_paths = [
            Path("C:/LDPlayer/LDPlayer4.0"),
            Path("C:/LDPlayer/LDPlayer9"),
            Path("D:/LDPlayer/LDPlayer4.0"),
            Path("D:/LDPlayer/LDPlayer9"),
            Path.home() / "AppData/Local/LDPlayer",
        ]
        
        for path in common_paths:
            if path.exists() and (path / "ldconsole.exe").exists():
                self.logger.info(f"Found LDPlayer at: {path}")
                return path
        
        self.logger.warning("LDPlayer installation not found in common paths")
        return None
    
    def get_emulator_list(self) -> List[Dict]:
        """Get list of available emulator instances"""
        if not self.console_path or not self.console_path.exists():
            self.logger.error("LDConsole not found")
            return []
        
        try:
            # Run ldconsole list command
            result = subprocess.run(
                [str(self.console_path), "list2"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            emulators = []
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if line.strip():
                        parts = line.split(',')
                        if len(parts) >= 4:
                            emulator = {
                                'index': parts[0].strip(),
                                'name': parts[1].strip(),
                                'status': parts[2].strip(),
                                'package': parts[3].strip() if len(parts) > 3 else '',
                                'path': parts[4].strip() if len(parts) > 4 else ''
                            }
                            emulators.append(emulator)
            else:
                self.logger.error(f"Failed to list emulators: {result.stderr}")
            
            return emulators
        
        except subprocess.TimeoutExpired:
            self.logger.error("Timeout while listing emulators")
            return []
        except Exception as e:
            self.logger.error(f"Error listing emulators: {e}")
            return []
    
    def start_emulator(self, emulator_name: str) -> bool:
        """Start an emulator instance"""
        if not self.console_path:
            self.logger.error("LDConsole not available")
            return False
        
        try:
            self.logger.info(f"Starting emulator: {emulator_name}")
            
            # Start the emulator
            result = subprocess.run(
                [str(self.console_path), "launch", "--name", emulator_name],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                self.logger.info(f"Emulator {emulator_name} started successfully")
                return True
            else:
                self.logger.error(f"Failed to start emulator: {result.stderr}")
                return False
        
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout while starting emulator {emulator_name}")
            return False
        except Exception as e:
            self.logger.error(f"Error starting emulator: {e}")
            return False
    
    def stop_emulator(self, emulator_name: str) -> bool:
        """Stop an emulator instance"""
        if not self.console_path:
            self.logger.error("LDConsole not available")
            return False
        
        try:
            self.logger.info(f"Stopping emulator: {emulator_name}")
            
            result = subprocess.run(
                [str(self.console_path), "quit", "--name", emulator_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                self.logger.info(f"Emulator {emulator_name} stopped successfully")
                return True
            else:
                self.logger.error(f"Failed to stop emulator: {result.stderr}")
                return False
        
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout while stopping emulator {emulator_name}")
            return False
        except Exception as e:
            self.logger.error(f"Error stopping emulator: {e}")
            return False
    
    def wait_for_emulator_ready(self, emulator_name: str, timeout: int = 120) -> bool:
        """Wait for emulator to be ready"""
        self.logger.info(f"Waiting for emulator {emulator_name} to be ready...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            emulators = self.get_emulator_list()
            for emulator in emulators:
                if emulator['name'] == emulator_name and emulator['status'] == 'running':
                    # Additional wait for Android to fully boot
                    self.logger.info("Emulator is running, waiting for Android to boot...")
                    time.sleep(30)  # Wait additional time for Android boot
                    return True
            
            time.sleep(5)  # Check every 5 seconds
        
        self.logger.error(f"Timeout waiting for emulator {emulator_name} to be ready")
        return False
    
    def launch_game(self, package_name: str) -> bool:
        """Launch a game using ADB"""
        try:
            # Use ADB to launch the game
            # Note: This assumes ADB is in PATH or you might need to specify full path
            if package_name == "Call of Dragons":
                # Call of Dragons package name (you may need to adjust this)
                package = "com.farlightgames.callofdragon"
            else:
                package = package_name
            
            result = subprocess.run(
                ["adb", "shell", "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                self.logger.info(f"Game {package_name} launched successfully")
                return True
            else:
                self.logger.error(f"Failed to launch game: {result.stderr}")
                return False
        
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout while launching game {package_name}")
            return False
        except FileNotFoundError:
            self.logger.error("ADB not found. Please install Android SDK or add ADB to PATH")
            return False
        except Exception as e:
            self.logger.error(f"Error launching game: {e}")
            return False
    
    def get_emulator_adb_port(self, emulator_name: str) -> Optional[int]:
        """Get ADB port for specific emulator"""
        # This would require parsing LDPlayer configuration or using their API
        # For now, return default port (you may need to implement this based on LDPlayer docs)
        return 5555
    
    def connect_adb(self, emulator_name: str) -> bool:
        """Connect ADB to emulator"""
        port = self.get_emulator_adb_port(emulator_name)
        if not port:
            return False
        
        try:
            result = subprocess.run(
                ["adb", "connect", f"127.0.0.1:{port}"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return result.returncode == 0
        except Exception as e:
            self.logger.error(f"Error connecting ADB: {e}")
            return False
    
    def is_emulator_running(self, emulator_name: str) -> bool:
        """Check if emulator is currently running"""
        emulators = self.get_emulator_list()
        for emulator in emulators:
            if emulator['name'] == emulator_name:
                return emulator['status'] == 'running'
        return False
