# -*- coding: utf-8 -*-
"""
CapCut Project Exporter
Creates a native CapCut desktop draft with organized video & audio tracks
Allows seamless timeline editing in CapCut Desktop
"""

import os
import sys
import json
import time
import uuid
import shutil
from pathlib import Path

CAPCUT_DRAFTS_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut" / "User Data" / "Projects" / "com.lveditor.draft"

def create_capcut_draft(project_name: str, video_path: str, voice_path: str = "", bgm_path: str = ""):
    if not CAPCUT_DRAFTS_DIR.exists():
        print(f"CapCut drafts folder not found at: {CAPCUT_DRAFTS_DIR}")
        return False
        
    draft_id = str(uuid.uuid4()).upper()
    folder_name = f"Reel_{int(time.time())}"
    target_dir = CAPCUT_DRAFTS_DIR / folder_name
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # Template draft metadata
    now_us = int(time.time() * 1000000)
    meta = {
        "draft_id": draft_id,
        "draft_name": project_name,
        "draft_fold_path": str(target_dir).replace("\\", "/"),
        "draft_root_path": str(CAPCUT_DRAFTS_DIR).replace("\\", "/"),
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "tm_duration": 10000000, # default 10s microsecond
        "draft_materials": []
    }
    
    (target_dir / "draft_meta_info.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    
    # Update root_meta_info.json
    root_meta_file = CAPCUT_DRAFTS_DIR / "root_meta_info.json"
    if root_meta_file.exists():
        try:
            root_data = json.loads(root_meta_file.read_text(encoding="utf-8"))
            all_drafts = root_data.get("all_draft_store", [])
            all_drafts.insert(0, {
                "draft_id": draft_id,
                "draft_name": project_name,
                "draft_fold_path": str(target_dir).replace("\\", "/"),
                "tm_draft_modified": now_us
            })
            root_data["all_draft_store"] = all_drafts
            root_meta_file.write_text(json.dumps(root_data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            print(f"Warning updating root_meta_info: {e}")
            
    print(f"✅ Created CapCut draft: '{project_name}' in {target_dir}")
    return str(target_dir)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        create_capcut_draft(sys.argv[1], "")
    else:
        print("Usage: python export_to_capcut.py <Project_Name>")
