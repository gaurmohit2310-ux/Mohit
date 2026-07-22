#!/usr/bin/env python3
"""
Camera Recording Module
Handles video stream capture and recording
"""

import cv2
import threading
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class CameraRecorder:
    def __init__(self, config):
        """Initialize camera recorder"""
        self.config = config
        self.active_recordings = {}
        self.recording_threads = {}
    
    def start_recording(self, camera_id, stream_url, output_path, username=None, password=None):
        """Start recording from a camera stream"""
        if camera_id in self.active_recordings:
            logger.warning(f"Recording already active for camera {camera_id}")
            return
        
        # Create output directory
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Start recording in separate thread
        thread = threading.Thread(
            target=self._record_stream,
            args=(camera_id, stream_url, output_path, username, password),
            daemon=True
        )
        thread.start()
        self.recording_threads[camera_id] = thread
        self.active_recordings[camera_id] = True
    
    def _record_stream(self, camera_id, stream_url, output_path, username, password):
        """Record video stream to file"""
        try:
            # Prepare stream URL with credentials if provided
            if username and password:
                stream_url = stream_url.replace('://', f'://{username}:{password}@')
            
            # Open video capture
            cap = cv2.VideoCapture(stream_url)
            
            if not cap.isOpened():
                logger.error(f"Failed to open stream for camera {camera_id}")
                return
            
            # Get video properties
            fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            logger.info(f"Camera {camera_id} - Resolution: {width}x{height}, FPS: {fps}")
            
            # Set up video writer
            fourcc = cv2.VideoWriter_fourcc(*'H264')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            if not out.isOpened():
                logger.error(f"Failed to open output file {output_path}")
                cap.release()
                return
            
            frame_count = 0
            logger.info(f"Recording camera {camera_id} to {output_path}")
            
            while self.active_recordings.get(camera_id, False):
                ret, frame = cap.read()
                if not ret:
                    logger.warning(f"Failed to read frame from camera {camera_id}")
                    break
                
                # Write frame to output file
                out.write(frame)
                frame_count += 1
                
                # Log progress every 300 frames (10 seconds at 30fps)
                if frame_count % 300 == 0:
                    logger.debug(f"Camera {camera_id} - Recorded {frame_count} frames")
            
            # Release resources
            cap.release()
            out.release()
            logger.info(f"Recording stopped for camera {camera_id}. Total frames: {frame_count}")
        
        except Exception as e:
            logger.error(f"Error recording camera {camera_id}: {e}", exc_info=True)
        
        finally:
            self.active_recordings[camera_id] = False
    
    def stop_recording(self, camera_id):
        """Stop recording from a specific camera"""
        if camera_id in self.active_recordings:
            self.active_recordings[camera_id] = False
            logger.info(f"Stopping recording for camera {camera_id}")
    
    def stop_all_recordings(self):
        """Stop all active recordings"""
        for camera_id in list(self.active_recordings.keys()):
            self.stop_recording(camera_id)
        
        # Wait for threads to finish
        for thread in self.recording_threads.values():
            thread.join(timeout=5)
