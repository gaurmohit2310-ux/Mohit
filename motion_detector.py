#!/usr/bin/env python3
"""
Motion Detection Module
Optional motion detection for event-based recording
"""

import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)

class MotionDetector:
    def __init__(self, config):
        """Initialize motion detector"""
        self.enabled = config.get('enabled', False)
        self.sensitivity = config.get('sensitivity', 0.5)
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2()
    
    def detect_motion(self, frame):
        """Detect motion in a frame"""
        if not self.enabled:
            return False
        
        try:
            # Apply background subtraction
            foreground_mask = self.background_subtractor.apply(frame)
            
            # Apply morphological operations
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            foreground_mask = cv2.morphologyEx(foreground_mask, cv2.MORPH_OPEN, kernel)
            
            # Calculate motion ratio
            motion_pixels = cv2.countNonZero(foreground_mask)
            total_pixels = foreground_mask.shape[0] * foreground_mask.shape[1]
            motion_ratio = motion_pixels / total_pixels
            
            # Adjust sensitivity threshold (0.0-1.0)
            threshold = (1 - self.sensitivity) * 0.1
            
            return motion_ratio > threshold
        
        except Exception as e:
            logger.error(f"Error detecting motion: {e}")
            return False
    
    def draw_motion_box(self, frame):
        """Draw motion detection boxes on frame"""
        try:
            foreground_mask = self.background_subtractor.apply(frame)
            
            # Find contours
            contours, _ = cv2.findContours(
                foreground_mask,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )
            
            # Draw bounding boxes for significant motion
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:  # Minimum area threshold
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            return frame
        
        except Exception as e:
            logger.error(f"Error drawing motion box: {e}")
            return frame
