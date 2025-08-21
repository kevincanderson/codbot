"""
Image Validator - Handles screenshot comparison and game state verification
"""

import cv2
import numpy as np
import logging
import subprocess
from typing import Optional, Tuple, List
from pathlib import Path
import time

class ImageValidator:
    """Handles image recognition and game state validation"""
    
    def __init__(self, reference_images_path: str = "resources/images"):
        self.logger = logging.getLogger(__name__)
        self.reference_path = Path(reference_images_path)
        self.reference_path.mkdir(parents=True, exist_ok=True)
        
        # Template matching threshold
        self.match_threshold = 0.8
        
    def take_screenshot(self, save_path: Optional[str] = None) -> Optional[np.ndarray]:
        """Take screenshot using ADB"""
        try:
            # Take screenshot via ADB
            result = subprocess.run(
                ["adb", "shell", "screencap", "-p"],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode == 0:
                # Convert binary data to image
                image_data = result.stdout
                # Remove carriage returns that ADB might add
                image_data = image_data.replace(b'\r\n', b'\n')
                
                # Convert to numpy array
                image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
                
                if save_path:
                    cv2.imwrite(save_path, image)
                    self.logger.info(f"Screenshot saved to {save_path}")
                
                return image
            else:
                self.logger.error(f"Failed to take screenshot: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            self.logger.error("Timeout while taking screenshot")
            return None
        except FileNotFoundError:
            self.logger.error("ADB not found. Please install Android SDK")
            return None
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {e}")
            return None
    
    def load_reference_image(self, image_name: str) -> Optional[np.ndarray]:
        """Load a reference image for comparison"""
        image_path = self.reference_path / image_name
        
        if not image_path.exists():
            self.logger.warning(f"Reference image not found: {image_path}")
            return None
        
        try:
            image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
            if image is None:
                self.logger.error(f"Failed to load image: {image_path}")
                return None
            
            return image
        except Exception as e:
            self.logger.error(f"Error loading reference image: {e}")
            return None
    
    def find_template(self, screenshot: np.ndarray, template: np.ndarray, 
                     threshold: Optional[float] = None) -> Optional[Tuple[int, int, float]]:
        """Find template in screenshot using template matching"""
        if threshold is None:
            threshold = self.match_threshold
        
        try:
            # Convert to grayscale for template matching
            screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            
            # Perform template matching
            result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= threshold:
                # Return the center coordinates of the match and confidence
                h, w = template_gray.shape
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                return (center_x, center_y, max_val)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error in template matching: {e}")
            return None
    
    def verify_game_launched(self, reference_image: str = "game_launched.png", 
                           max_attempts: int = 3) -> bool:
        """Verify that Call of Dragons game has launched successfully"""
        self.logger.info("Verifying game launch...")
        
        # Load reference image
        template = self.load_reference_image(reference_image)
        if template is None:
            self.logger.warning(f"Reference image {reference_image} not found. Creating template...")
            # If reference doesn't exist, take a screenshot now for future use
            screenshot = self.take_screenshot()
            if screenshot is not None:
                save_path = str(self.reference_path / reference_image)
                cv2.imwrite(save_path, screenshot)
                self.logger.info(f"Template saved to {save_path}. Please crop it to show only the game UI element.")
                return True  # Assume success for first time setup
            return False
        
        # Try multiple times to verify
        for attempt in range(max_attempts):
            self.logger.info(f"Verification attempt {attempt + 1}/{max_attempts}")
            
            screenshot = self.take_screenshot()
            if screenshot is None:
                continue
            
            # Look for the template
            match = self.find_template(screenshot, template)
            if match:
                center_x, center_y, confidence = match
                self.logger.info(f"Game verified! Match found at ({center_x}, {center_y}) with confidence {confidence:.3f}")
                return True
            
            # Wait before next attempt
            if attempt < max_attempts - 1:
                time.sleep(5)
        
        self.logger.warning("Game launch verification failed")
        return False
    
    def find_ui_element(self, element_name: str, screenshot: Optional[np.ndarray] = None) -> Optional[Tuple[int, int]]:
        """Find a UI element in the current screen"""
        if screenshot is None:
            screenshot = self.take_screenshot()
            if screenshot is None:
                return None
        
        template = self.load_reference_image(f"{element_name}.png")
        if template is None:
            return None
        
        match = self.find_template(screenshot, template)
        if match:
            return (match[0], match[1])  # Return just coordinates
        
        return None
    
    def wait_for_element(self, element_name: str, timeout: int = 30) -> bool:
        """Wait for a UI element to appear"""
        self.logger.info(f"Waiting for element: {element_name}")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.find_ui_element(element_name):
                self.logger.info(f"Element {element_name} found")
                return True
            time.sleep(2)
        
        self.logger.warning(f"Element {element_name} not found within {timeout} seconds")
        return False
    
    def click_element(self, element_name: str) -> bool:
        """Find and click on a UI element"""
        coordinates = self.find_ui_element(element_name)
        if coordinates:
            return self.click_coordinates(coordinates[0], coordinates[1])
        
        self.logger.warning(f"Could not find element to click: {element_name}")
        return False
    
    def click_coordinates(self, x: int, y: int) -> bool:
        """Click at specific coordinates using ADB"""
        try:
            result = subprocess.run(
                ["adb", "shell", "input", "tap", str(x), str(y)],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                self.logger.info(f"Clicked at coordinates ({x}, {y})")
                return True
            else:
                self.logger.error(f"Failed to click: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error clicking coordinates: {e}")
            return False
    
    def save_debug_screenshot(self, name: str = None) -> str:
        """Save a screenshot for debugging purposes"""
        if name is None:
            import datetime
            name = f"debug_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        debug_path = self.reference_path / "debug"
        debug_path.mkdir(exist_ok=True)
        
        screenshot = self.take_screenshot()
        if screenshot is not None:
            save_path = str(debug_path / name)
            cv2.imwrite(save_path, screenshot)
            self.logger.info(f"Debug screenshot saved: {save_path}")
            return save_path
        
        return ""
    
    def create_reference_images_guide(self):
        """Create a guide for setting up reference images"""
        guide_text = """
Reference Images Setup Guide
============================

To use the image validation system, you need to create reference images for game UI elements.

Required reference images:
1. game_launched.png - A unique element visible when the game is fully loaded
2. main_menu.png - Main menu screen identifier
3. battle_button.png - Battle/attack button
4. collect_button.png - Resource collection button
5. alliance_button.png - Alliance menu button

How to create reference images:
1. Run the app once to generate debug screenshots
2. Use an image editor to crop the debug screenshots
3. Save cropped images with the exact names listed above
4. Place them in the resources/images/ folder

Tips:
- Choose unique UI elements that don't change
- Crop images to be as small as possible while remaining unique
- Avoid areas with changing text or numbers
- Test your reference images by running verification
        """
        
        guide_path = self.reference_path / "setup_guide.txt"
        with open(guide_path, 'w') as f:
            f.write(guide_text)
        
        self.logger.info(f"Reference images guide created: {guide_path}")
        return str(guide_path)
