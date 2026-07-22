#!/usr/bin/env python3
"""
Storage Management Module
Handles recording storage on external SSD
"""

import os
import shutil
import logging
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)

class StorageManager:
    def __init__(self, storage_config):
        """Initialize storage manager"""
        self.external_ssd_path = storage_config['external_ssd_path']
        self.recording_folder = storage_config['recording_folder']
        self.max_storage_gb = storage_config.get('max_storage_gb', 500)
        self.retention_days = storage_config.get('retention_days', 30)
        
        self.recordings_path = os.path.join(self.external_ssd_path, self.recording_folder)
        self._verify_storage()
    
    def _verify_storage(self):
        """Verify external SSD is accessible"""
        try:
            if not os.path.exists(self.external_ssd_path):
                logger.error(f"External SSD path not found: {self.external_ssd_path}")
                raise Exception("External SSD not mounted")
            
            # Create recordings directory if it doesn't exist
            os.makedirs(self.recordings_path, exist_ok=True)
            logger.info(f"Storage verified at {self.recordings_path}")
        
        except Exception as e:
            logger.error(f"Storage verification failed: {e}")
            raise
    
    def get_recording_path(self, camera_id):
        """Get output path for a camera recording"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        camera_folder = os.path.join(self.recordings_path, camera_id)
        os.makedirs(camera_folder, exist_ok=True)
        
        return os.path.join(camera_folder, f"recording_{timestamp}.mp4")
    
    def get_disk_space(self):
        """Get available disk space on external SSD"""
        try:
            stat = shutil.disk_usage(self.external_ssd_path)
            free_gb = stat.free / (1024**3)
            total_gb = stat.total / (1024**3)
            used_gb = stat.used / (1024**3)
            
            return {
                'total_gb': total_gb,
                'used_gb': used_gb,
                'free_gb': free_gb,
                'percent_used': (used_gb / total_gb) * 100
            }
        
        except Exception as e:
            logger.error(f"Failed to get disk space: {e}")
            return None
    
    def check_disk_space(self):
        """Check and log disk space usage"""
        space = self.get_disk_space()
        if space:
            logger.info(
                f"Disk Space - Total: {space['total_gb']:.2f}GB, "
                f"Used: {space['used_gb']:.2f}GB, "
                f"Free: {space['free_gb']:.2f}GB ({space['percent_used']:.1f}% used)"
            )
            
            if space['percent_used'] > 90:
                logger.warning("External SSD is 90% full!")
            
            return space
        return None
    
    def cleanup_old_recordings(self):
        """Remove recordings older than retention period"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            deleted_count = 0
            deleted_size = 0
            
            for root, dirs, files in os.walk(self.recordings_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    file_stat = os.stat(file_path)
                    file_mtime = datetime.fromtimestamp(file_stat.st_mtime)
                    
                    if file_mtime < cutoff_date:
                        file_size = file_stat.st_size
                        os.remove(file_path)
                        deleted_count += 1
                        deleted_size += file_size
                        logger.info(f"Deleted old recording: {file_path}")
            
            if deleted_count > 0:
                deleted_size_gb = deleted_size / (1024**3)
                logger.info(
                    f"Cleanup completed: Deleted {deleted_count} files "
                    f"({deleted_size_gb:.2f}GB)"
                )
        
        except Exception as e:
            logger.error(f"Error during cleanup: {e}", exc_info=True)
    
    def get_recording_stats(self):
        """Get statistics about stored recordings"""
        try:
            total_size = 0
            total_files = 0
            
            for root, dirs, files in os.walk(self.recordings_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    total_size += os.path.getsize(file_path)
                    total_files += 1
            
            return {
                'total_files': total_files,
                'total_size_gb': total_size / (1024**3),
                'average_file_size_mb': (total_size / (1024**2)) / max(total_files, 1)
            }
        
        except Exception as e:
            logger.error(f"Error getting recording stats: {e}")
            return None
