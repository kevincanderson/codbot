"""
Task Manager - Handles automation tasks and workflows
"""

import logging
import time
import random
from typing import Dict, List, Optional, Callable
from pathlib import Path
import json

from automation.image_validator import ImageValidator

class TaskManager:
    """Manages and executes automation tasks"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.image_validator = ImageValidator()
        
        # Task registry
        self.tasks = {
            "task1": {
                "name": "Basic Farming",
                "description": "Collect resources and manage basic activities",
                "function": self._task_basic_farming
            },
            "task2": {
                "name": "Event Participation",
                "description": "Participate in daily events",
                "function": self._task_event_participation
            },
            "task3": {
                "name": "Alliance Activities",
                "description": "Alliance help and donations",
                "function": self._task_alliance_activities
            },
            "task4": {
                "name": "Research Queue",
                "description": "Manage research queue",
                "function": self._task_research_queue
            },
            "task5": {
                "name": "Building Upgrades",
                "description": "Monitor and upgrade buildings",
                "function": self._task_building_upgrades
            }
        }
        
        # Task state tracking
        self.current_task = None
        self.task_running = False
        
    def run_task(self, task_id: str, emulator_name: str) -> bool:
        """Run a specific task"""
        if task_id not in self.tasks:
            self.logger.error(f"Unknown task: {task_id}")
            return False
        
        task = self.tasks[task_id]
        self.current_task = task_id
        self.task_running = True
        
        try:
            self.logger.info(f"Starting task: {task['name']} on emulator {emulator_name}")
            
            # Run the task function
            success = task["function"](emulator_name)
            
            if success:
                self.logger.info(f"Task {task['name']} completed successfully")
            else:
                self.logger.warning(f"Task {task['name']} completed with issues")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error running task {task['name']}: {e}")
            return False
        
        finally:
            self.task_running = False
            self.current_task = None
    
    def stop_current_task(self):
        """Stop the currently running task"""
        self.task_running = False
        self.logger.info("Task stop requested")
    
    def _random_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """Add random delay to simulate human behavior"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def _safe_click(self, element_name: str, wait_time: int = 2) -> bool:
        """Safely click an element with error handling"""
        try:
            if self.image_validator.wait_for_element(element_name, timeout=wait_time):
                self._random_delay(0.5, 1.5)
                return self.image_validator.click_element(element_name)
            else:
                self.logger.warning(f"Element not found: {element_name}")
                return False
        except Exception as e:
            self.logger.error(f"Error clicking element {element_name}: {e}")
            return False
    
    def _task_basic_farming(self, emulator_name: str) -> bool:
        """Task 1: Basic resource farming"""
        self.logger.info("Running basic farming task")
        
        try:
            # Step 1: Check if we're on the main city screen
            if not self.image_validator.wait_for_element("main_city", timeout=10):
                self.logger.warning("Not on main city screen, attempting to navigate")
                # Try to click home button or escape to main screen
                self._safe_click("home_button", 5)
                if not self.image_validator.wait_for_element("main_city", timeout=10):
                    self.logger.error("Could not reach main city screen")
                    return False
            
            # Step 2: Collect resources from buildings
            resource_buildings = ["farm", "lumber_mill", "quarry", "mine"]
            for building in resource_buildings:
                if not self.task_running:
                    break
                
                self.logger.info(f"Collecting from {building}")
                if self._safe_click(f"{building}_collect", 3):
                    self._random_delay(1, 2)
                    # Click collect button if it appears
                    self._safe_click("collect_button", 2)
                    self._random_delay(0.5, 1.0)
            
            # Step 3: Check for free chests
            self.logger.info("Checking for free chests")
            if self._safe_click("free_chest", 3):
                self._random_delay(1, 2)
                self._safe_click("open_button", 2)
                self._random_delay(2, 3)
            
            # Step 4: Collect alliance gifts
            self.logger.info("Collecting alliance gifts")
            if self._safe_click("alliance_button", 3):
                self._random_delay(1, 2)
                if self._safe_click("alliance_gifts", 3):
                    self._safe_click("collect_all_button", 2)
                    self._random_delay(1, 2)
                # Go back to main screen
                self._safe_click("back_button", 2)
            
            self.logger.info("Basic farming task completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in basic farming task: {e}")
            return False
    
    def _task_event_participation(self, emulator_name: str) -> bool:
        """Task 2: Event participation"""
        self.logger.info("Running event participation task")
        
        try:
            # Step 1: Navigate to events
            if self._safe_click("events_button", 5):
                self._random_delay(2, 3)
                
                # Step 2: Check for daily events
                daily_events = ["daily_quest", "daily_login", "alliance_event"]
                for event in daily_events:
                    if not self.task_running:
                        break
                    
                    self.logger.info(f"Checking event: {event}")
                    if self._safe_click(event, 3):
                        self._random_delay(1, 2)
                        # Try to claim or participate
                        if self._safe_click("claim_button", 2):
                            self._random_delay(1, 2)
                        elif self._safe_click("participate_button", 2):
                            self._random_delay(1, 2)
                        
                        # Go back
                        self._safe_click("back_button", 2)
                        self._random_delay(0.5, 1.0)
                
                # Return to main screen
                self._safe_click("back_button", 2)
            
            self.logger.info("Event participation task completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in event participation task: {e}")
            return False
    
    def _task_alliance_activities(self, emulator_name: str) -> bool:
        """Task 3: Alliance activities"""
        self.logger.info("Running alliance activities task")
        
        try:
            # Step 1: Navigate to alliance
            if self._safe_click("alliance_button", 5):
                self._random_delay(2, 3)
                
                # Step 2: Help alliance members
                self.logger.info("Helping alliance members")
                if self._safe_click("alliance_help", 3):
                    self._random_delay(1, 2)
                    # Click help all
                    self._safe_click("help_all_button", 2)
                    self._random_delay(1, 2)
                    self._safe_click("back_button", 2)
                
                # Step 3: Donate to alliance tech
                self.logger.info("Checking alliance donations")
                if self._safe_click("alliance_tech", 3):
                    self._random_delay(1, 2)
                    # Try to donate
                    self._safe_click("donate_button", 2)
                    self._random_delay(1, 2)
                    self._safe_click("back_button", 2)
                
                # Return to main screen
                self._safe_click("back_button", 2)
            
            self.logger.info("Alliance activities task completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in alliance activities task: {e}")
            return False
    
    def _task_research_queue(self, emulator_name: str) -> bool:
        """Task 4: Research queue management"""
        self.logger.info("Running research queue task")
        
        try:
            # Step 1: Navigate to academy/research
            if self._safe_click("academy_button", 5):
                self._random_delay(2, 3)
                
                # Step 2: Check if research is completed
                if self._safe_click("research_complete", 3):
                    self.logger.info("Research completed, starting new research")
                    self._random_delay(1, 2)
                    
                    # Try to start new research (this would need more specific logic)
                    research_options = ["military_research", "economy_research", "development_research"]
                    for research in research_options:
                        if self._safe_click(research, 3):
                            if self._safe_click("research_button", 2):
                                self.logger.info(f"Started {research}")
                                break
                        self._random_delay(0.5, 1.0)
                
                # Return to main screen
                self._safe_click("back_button", 2)
            
            self.logger.info("Research queue task completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in research queue task: {e}")
            return False
    
    def _task_building_upgrades(self, emulator_name: str) -> bool:
        """Task 5: Building upgrades"""
        self.logger.info("Running building upgrades task")
        
        try:
            # Step 1: Check for completed buildings
            if self._safe_click("building_complete", 5):
                self.logger.info("Building completed")
                self._random_delay(1, 2)
                
                # Try to start new upgrade
                buildings_to_upgrade = ["farm", "lumber_mill", "quarry", "mine", "barracks", "stable"]
                for building in buildings_to_upgrade:
                    if not self.task_running:
                        break
                    
                    if self._safe_click(building, 3):
                        self._random_delay(1, 2)
                        if self._safe_click("upgrade_button", 2):
                            self.logger.info(f"Started upgrading {building}")
                            self._random_delay(1, 2)
                            break
                        self._safe_click("back_button", 1)
            
            self.logger.info("Building upgrades task completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in building upgrades task: {e}")
            return False
    
    def get_task_info(self, task_id: str) -> Optional[Dict]:
        """Get information about a specific task"""
        if task_id in self.tasks:
            task = self.tasks[task_id].copy()
            task.pop('function', None)  # Remove function reference
            return task
        return None
    
    def get_all_tasks(self) -> Dict:
        """Get information about all available tasks"""
        result = {}
        for task_id, task in self.tasks.items():
            result[task_id] = {
                "name": task["name"],
                "description": task["description"]
            }
        return result
    
    def is_task_running(self) -> bool:
        """Check if a task is currently running"""
        return self.task_running
    
    def get_current_task(self) -> Optional[str]:
        """Get the ID of the currently running task"""
        return self.current_task
