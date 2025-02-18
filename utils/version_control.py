import json
import shutil
from datetime import datetime
import os

class VersionControl:
    def __init__(self):
        self.backup_dir = "backups/"
        os.makedirs(self.backup_dir, exist_ok=True)
    
    def create_backup(self, version_name: str):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{self.backup_dir}{version_name}_{timestamp}"
        shutil.copytree(".", backup_path, ignore=shutil.ignore_patterns(
            'backups/*', '__pycache__/*', '*.pyc', 'venv/*'
        ))
        return {"version": version_name, "path": backup_path}

version_control = VersionControl() 