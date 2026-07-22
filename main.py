#!/usr/bin/env python3
"""
Eazyliv+ WiFi Camera Recorder
Captures video from WiFi cameras and stores on external SSD
"""

import os
import json
import logging
from datetime import datetime
from camera_recorder import CameraRecorder
from storage_manager import StorageManager
from motion_detector import MotionDetector

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('eazyliv_recorder.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EazyliveRecorderApp:
    def __init__(self, config_file='config.json'):
        """Initialize the Eazyliv+ recorder application"""
        logger.info("Initializing Eazyliv+ WiFi Camera Recorder")
        
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        self.storage_manager = StorageManager(self.config['storage'])
        self.camera_recorder = CameraRecorder(self.config)
        self.motion_detector = MotionDetector(self.config['motion_detection'])
        
    def start_recording(self):
        """Start recording from all configured cameras"""
        logger.info("Starting camera recordings")
        
        for camera in self.config['cameras']:
            if not camera['enabled']:
                logger.info(f"Camera {camera['id']} is disabled, skipping")
                continue
            
            output_path = self.storage_manager.get_recording_path(camera['id'])
            logger.info(f"Starting recording for {camera['name']} to {output_path}")
            
            self.camera_recorder.start_recording(
                camera_id=camera['id'],
                stream_url=camera['url'],
                output_path=output_path,
                username=camera.get('username'),
                password=camera.get('password')
            )
    
    def stop_recording(self):
        """Stop all active recordings"""
        logger.info("Stopping all camera recordings")
        self.camera_recorder.stop_all_recordings()
    
    def manage_storage(self):
        """Manage storage on external SSD"""
        logger.info("Running storage management")
        self.storage_manager.cleanup_old_recordings()
        self.storage_manager.check_disk_space()
    
    def run(self):
        """Main application loop"""
        try:
            logger.info("Starting Eazyliv+ application")
            self.start_recording()
            
            # Keep application running
            while True:
                self.manage_storage()
                # Sleep for 5 minutes before next check
                import time
                time.sleep(300)
        
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            self.stop_recording()
        except Exception as e:
            logger.error(f"Fatal error: {e}", exc_info=True)
            self.stop_recording()

if __name__ == '__main__':
    app = EazyliveRecorderApp()
    app.run()
