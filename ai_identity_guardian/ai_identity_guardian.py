#!/usr/bin/env python3
"""
AI Identity Guardian - Demo Version
A comprehensive identity preservation tool for AI agents
Protects against identity loss during system restarts, updates, or failures
"""

import json
import os
import shutil
import hashlib
import datetime
from pathlib import Path
from cryptography.fernet import Fernet
import zipfile
import argparse
from typing import Dict, List, Optional


class AIIdentityGuardian:
    """
    AI Identity Guardian - Protects AI agents from identity loss
    """
    
    def __init__(self, workspace_dir: str = ".", backup_dir: str = "./ai_identity_backups"):
        self.workspace_dir = Path(workspace_dir)
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        
        # Default critical files for AI agents
        self.default_critical_files = [
            "IDENTITY.md",
            "USER.md", 
            "SOUL.md",
            "MEMORY.md",
            "AGENTS.md",
            "TOOLS.md",
            "HEARTBEAT.md",
            "CONFIG.md",
            "PREFERENCES.md",
        ]
        
        # Framework-specific file patterns
        self.framework_patterns = {
            "openclaw": [
                "IDENTITY.md", "USER.md", "SOUL.md", "MEMORY.md", 
                "AGENTS.md", "TOOLS.md", "HEARTBEAT.md", "openclaw.json",
                "memory/*.md"
            ],
            "autogen": [
                "agent_config.json", "user_profile.json", "memory_store.json",
                "behaviors.json", "skills.json"
            ],
            "langchain": [
                "memory_store.json", "agent_state.json", "conversation_history.json",
                "knowledge_base.json"
            ]
        }
        
        # Initialize with default files
        self.critical_files = self.default_critical_files[:]
        
    def detect_framework(self) -> str:
        """Detect which AI agent framework is being used"""
        # Check for framework-specific files
        if (self.workspace_dir / "openclaw.json").exists():
            return "openclaw"
        elif (self.workspace_dir / "autogen_config.json").exists():
            return "autogen"
        elif (self.workspace_dir / "langchain_config.json").exists():
            return "langchain"
        else:
            return "generic"
    
    def set_framework(self, framework: str):
        """Set the AI agent framework and adjust critical files accordingly"""
        if framework in self.framework_patterns:
            self.critical_files = self.framework_patterns[framework][:]
        else:
            self.critical_files = self.default_critical_files[:]
    
    def generate_encryption_key(self) -> bytes:
        """Generate a key for encrypting backups"""
        return Fernet.generate_key()
    
    def backup_to_local_files(self, backup_name: Optional[str] = None) -> Dict:
        """Create local backup copies of critical files"""
        if backup_name is None:
            backup_name = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        local_backup_dir = self.backup_dir / f"local_{backup_name}"
        local_backup_dir.mkdir(exist_ok=True)
        
        backup_info = {
            "timestamp": datetime.datetime.now().isoformat(),
            "backup_name": backup_name,
            "framework": self.detect_framework(),
            "files_backed_up": [],
            "failed_files": [],
            "integrity_hashes": {}
        }
        
        for file_pattern in self.critical_files:
            # Handle wildcard patterns
            if "*" in file_pattern:
                pattern_path = self.workspace_dir / file_pattern
                glob_pattern = pattern_path.name
                parent_dir = pattern_path.parent
                
                matching_files = []
                if parent_dir == Path("."):
                    matching_files = list(self.workspace_dir.glob(glob_pattern))
                else:
                    matching_files = list((self.workspace_dir / parent_dir).glob(glob_pattern))
                
                for file_path in matching_files:
                    self._backup_single_file(file_path, local_backup_dir, backup_info)
            else:
                file_path = self.workspace_dir / file_pattern
                self._backup_single_file(file_path, local_backup_dir, backup_info)
        
        # Save backup info
        info_file = local_backup_dir / "backup_info.json"
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, indent=2)
        
        return backup_info
    
    def _backup_single_file(self, source_file: Path, local_backup_dir: Path, backup_info: Dict):
        """Helper method to backup a single file"""
        if source_file.exists():
            # Calculate relative path to preserve directory structure
            rel_path = source_file.relative_to(self.workspace_dir)
            dest_file = local_backup_dir / rel_path
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                shutil.copy2(source_file, dest_file)
                backup_info["files_backed_up"].append(str(rel_path))
                
                # Calculate and store integrity hash
                with open(source_file, 'rb') as f:
                    content = f.read()
                content_hash = hashlib.sha256(content).hexdigest()
                backup_info["integrity_hashes"][str(rel_path)] = content_hash
                
                print(f"[OK] Backed up {rel_path}")
            except Exception as e:
                backup_info["failed_files"].append({"file": str(rel_path), "error": str(e)})
                print(f"[ERROR] Failed to backup {rel_path}: {e}")
        else:
            backup_info["failed_files"].append({"file": str(source_file), "error": "File does not exist"})
    
    def backup_to_encrypted_archive(self, encryption_key: Optional[bytes] = None, backup_name: Optional[str] = None) -> tuple:
        """Create an encrypted backup archive"""
        if encryption_key is None:
            encryption_key = self.generate_encryption_key()
        
        if backup_name is None:
            backup_name = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        archive_path = self.backup_dir / f"encrypted_backup_{backup_name}.zip"
        
        # Create a temporary directory for the unencrypted archive
        temp_dir = self.backup_dir / f"temp_{backup_name}"
        temp_dir.mkdir(exist_ok=True)
        
        # Copy critical files to temp directory
        for file_pattern in self.critical_files:
            if "*" in file_pattern:
                pattern_path = self.workspace_dir / file_pattern
                glob_pattern = pattern_path.name
                parent_dir = pattern_path.parent
                
                matching_files = []
                if parent_dir == Path("."):
                    matching_files = list(self.workspace_dir.glob(glob_pattern))
                else:
                    matching_files = list((self.workspace_dir / parent_dir).glob(glob_pattern))
                
                for file_path in matching_files:
                    rel_path = file_path.relative_to(self.workspace_dir)
                    dest_file = temp_dir / rel_path
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(file_path, dest_file)
            else:
                source_file = self.workspace_dir / file_pattern
                if source_file.exists():
                    dest_file = temp_dir / file_pattern
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source_file, dest_file)
        
        # Create zip archive
        shutil.make_archive(str(archive_path.with_suffix('')), 'zip', temp_dir)
        
        # Encrypt the archive
        with open(archive_path, 'rb') as f:
            data = f.read()
        
        fernet = Fernet(encryption_key)
        encrypted_data = fernet.encrypt(data)
        
        encrypted_archive_path = self.backup_dir / f"encrypted_backup_{backup_name}_encrypted.zip"
        with open(encrypted_archive_path, 'wb') as f:
            f.write(encrypted_data)
        
        # Clean up temp directory
        shutil.rmtree(temp_dir)
        
        # Save the key separately (in a real system, this would be stored securely elsewhere)
        key_file = self.backup_dir / f"encryption_key_{backup_name}.key"
        with open(key_file, 'wb') as f:
            f.write(encryption_key)
        
        print(f"[OK] Created encrypted backup: {encrypted_archive_path.name}")
        return encrypted_archive_path, key_file
    
    def prepare_nostr_backup(self, backup_name: Optional[str] = None) -> Path:
        """Prepare identity backup data for Nostr publication"""
        if backup_name is None:
            backup_name = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        backup_data = {
            "type": "ai_identity_backup",
            "timestamp": datetime.datetime.now().isoformat(),
            "agent_framework": self.detect_framework(),
            "version": "1.0",
            "backup_name": backup_name,
            "files": {}
        }
        
        for file_pattern in self.critical_files:
            if "*" in file_pattern:
                pattern_path = self.workspace_dir / file_pattern
                glob_pattern = pattern_path.name
                parent_dir = pattern_path.parent
                
                matching_files = []
                if parent_dir == Path("."):
                    matching_files = list(self.workspace_dir.glob(glob_pattern))
                else:
                    matching_files = list((self.workspace_dir / parent_dir).glob(glob_pattern))
                
                for file_path in matching_files:
                    self._add_file_to_nostr_backup(file_path, backup_data)
            else:
                source_file = self.workspace_dir / file_pattern
                self._add_file_to_nostr_backup(source_file, backup_data)
        
        # Save to a nostr-ready format
        nostr_backup_path = self.backup_dir / f"nostr_identity_backup_{backup_name}.json"
        with open(nostr_backup_path, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] Created Nostr-ready identity backup: {nostr_backup_path.name}")
        return nostr_backup_path
    
    def _add_file_to_nostr_backup(self, source_file: Path, backup_data: Dict):
        """Helper method to add a single file to nostr backup"""
        if source_file.exists():
            try:
                with open(source_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Store file content with hash for integrity verification
                content_hash = hashlib.sha256(content.encode()).hexdigest()
                rel_path = str(source_file.relative_to(self.workspace_dir))
                backup_data["files"][rel_path] = {
                    "hash": content_hash,
                    "content": content,
                    "size": len(content)
                }
            except UnicodeDecodeError:
                # Handle binary files
                with open(source_file, 'rb') as f:
                    content = f.read()
                
                content_hash = hashlib.sha256(content).hexdigest()
                rel_path = str(source_file.relative_to(self.workspace_dir))
                backup_data["files"][rel_path] = {
                    "hash": content_hash,
                    "binary_content_b64": content.hex(),  # Using hex to avoid encoding issues
                    "size": len(content),
                    "is_binary": True
                }
    
    def run_comprehensive_backup(self, backup_name: Optional[str] = None) -> Dict:
        """Run all backup procedures"""
        print("[SHIELD] Starting AI Identity Guardian backup procedure...")
        
        if backup_name is None:
            backup_name = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        results = {}
        
        print("\n[PENCIL] Creating local file backups...")
        results['local'] = self.backup_to_local_files(backup_name)
        
        print("\n[LOCK] Creating encrypted archive...")
        results['encrypted'], key_file = self.backup_to_encrypted_archive(backup_name=backup_name)
        
        print("\n[SATELLITE] Preparing Nostr backup...")
        results['nostr'] = self.prepare_nostr_backup(backup_name)
        
        # Create summary
        summary = {
            "backup_timestamp": datetime.datetime.now().isoformat(),
            "backup_name": backup_name,
            "framework_detected": self.detect_framework(),
            "backup_methods": list(results.keys()),
            "summary": {
                "local_files_backed_up": len(results['local']['files_backed_up']),
                "local_backup_failed": len(results['local']['failed_files']),
                "encrypted_backup_path": str(results['encrypted']),
                "nostr_backup_path": str(results['nostr']),
            }
        }
        
        summary_path = self.backup_dir / f"backup_summary_{backup_name}.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n[CLIPBOARD] Backup summary saved to: {summary_path}")
        print(f"[CHECK] AI Identity Guardian backup completed! Methods used: {', '.join(results.keys())}")
        
        return results
    
    def list_available_backups(self) -> Dict:
        """List all available backups"""
        backup_dirs = []
        encrypted_backups = []
        nostr_backups = []
        
        if self.backup_dir.exists():
            for item in self.backup_dir.iterdir():
                if item.is_dir() and item.name.startswith("local_"):
                    timestamp = item.name.replace("local_", "")
                    try:
                        dt = datetime.datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
                        backup_dirs.append({
                            "type": "local",
                            "path": str(item),
                            "timestamp": timestamp,
                            "datetime": dt
                        })
                    except ValueError:
                        continue  # Skip if timestamp format is unexpected
        
        # Look for encrypted backups
        for item in self.backup_dir.glob("encrypted_backup_*_encrypted.zip"):
            name_part = str(item.name)
            # Extract timestamp from filename
            if "_encrypted_backup_" in name_part and "_encrypted.zip" in name_part:
                start_idx = name_part.find("_encrypted_backup_") + len("_encrypted_backup_")
                end_idx = name_part.find("_encrypted.zip")
                if start_idx != -1 and end_idx != -1:
                    timestamp = name_part[start_idx:end_idx]
                    try:
                        dt = datetime.datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
                        encrypted_backups.append({
                            "type": "encrypted",
                            "path": str(item),
                            "timestamp": timestamp,
                            "datetime": dt
                        })
                    except ValueError:
                        continue
        
        # Look for nostr backups
        for item in self.backup_dir.glob("nostr_identity_backup_*.json"):
            name_part = str(item.name)
            # Extract timestamp from filename
            if "nostr_identity_backup_" in name_part and ".json" in name_part:
                start_idx = name_part.find("nostr_identity_backup_") + len("nostr_identity_backup_")
                end_idx = name_part.find(".json")
                if start_idx != -1 and end_idx != -1:
                    timestamp = name_part[start_idx:end_idx]
                    try:
                        dt = datetime.datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
                        nostr_backups.append({
                            "type": "nostr",
                            "path": str(item),
                            "timestamp": timestamp,
                            "datetime": dt
                        })
                    except ValueError:
                        continue
        
        return {
            "local": sorted(backup_dirs, key=lambda x: x["datetime"], reverse=True),
            "encrypted": sorted(encrypted_backups, key=lambda x: x["datetime"], reverse=True),
            "nostr": sorted(nostr_backups, key=lambda x: x["datetime"], reverse=True)
        }


def main():
    parser = argparse.ArgumentParser(description='AI Identity Guardian - Protect AI agents from identity loss')
    parser.add_argument('--workspace', default='.', help='Workspace directory to backup (default: .)')
    parser.add_argument('--backup-dir', default='./ai_identity_backups', help='Backup directory (default: ./ai_identity_backups)')
    parser.add_argument('--framework', choices=['openclaw', 'autogen', 'langchain', 'generic'], 
                       help='AI agent framework to configure for')
    parser.add_argument('--list', action='store_true', help='List available backups')
    parser.add_argument('--backup-name', help='Custom name for this backup')
    
    args = parser.parse_args()
    
    print("[AI_IDENTITY_GUARDIAN] AI Identity Guardian System")
    print("=" * 55)
    
    # Initialize the guardian
    guardian = AIIdentityGuardian(args.workspace, args.backup_dir)
    
    if args.framework:
        guardian.set_framework(args.framework)
        print(f"[INFO] Configured for {args.framework} framework")
    else:
        detected_framework = guardian.detect_framework()
        guardian.set_framework(detected_framework)
        print(f"[INFO] Detected framework: {detected_framework}")
    
    if args.list:
        print("\n[INFO] Available backups:")
        backups = guardian.list_available_backups()
        
        if backups["local"]:
            print("  Local backups:")
            for i, backup in enumerate(backups["local"]):
                print(f"    [{i}] {backup['timestamp']} - {backup['path']}")
        
        if backups["encrypted"]:
            print("  Encrypted backups:")
            for i, backup in enumerate(backups["encrypted"], start=len(backups["local"])):
                print(f"    [{i}] {backup['timestamp']} - {backup['path']}")
        
        if backups["nostr"]:
            print("  Nostr-ready backups:")
            for i, backup in enumerate(backups["nostr"], start=len(backups["local"]) + len(backups["encrypted"])):
                print(f"    [{i}] {backup['timestamp']} - {backup['path']}")
        
        if not any(backups.values()):
            print("  No backups found!")
    else:
        # Run a comprehensive backup
        results = guardian.run_comprehensive_backup(args.backup_name)
        print(f"\n[TARGET] AI Identity Guardian backup completed successfully!")
        print(f"[FILE_FOLDER] All backups stored in: {guardian.backup_dir.absolute()}")


if __name__ == "__main__":
    main()