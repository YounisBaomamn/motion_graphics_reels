# -*- coding: utf-8 -*-
"""
Assemble the Antigravity AI for Students Reel in OpenChatCut via a fresh MCP HTTP session.
"""

import json
import urllib.request
from pathlib import Path

MCP_URL = "http://localhost:5199/api/external-mcp/mcp"
PROJECT_DIR = Path(r"D:\motion_graphics_reels\projects\antigravity_students_reel")
SCENES_DIR = PROJECT_DIR / "scenes"
AUDIO_DIR = PROJECT_DIR / "audio"
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")


class McpClient:
    def __init__(self, url: str):
        self.url = url
        self.session_id = None
        self.req_id = 0

    def _post(self, payload: dict) -> dict:
        data = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.session_id:
            headers["mcp-session-id"] = self.session_id

        req = urllib.request.Request(self.url, data=data, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            if not self.session_id:
                sid = resp.headers.get("mcp-session-id")
                if sid:
                    self.session_id = sid
            ct = resp.headers.get("Content-Type", "")
            raw = resp.read().decode("utf-8")
            if "text/event-stream" in ct:
                # Parse last JSON data line
                last_json = None
                for line in raw.splitlines():
                    if line.startswith("data:"):
                        chunk = line[5:].strip()
                        if chunk:
                            last_json = json.loads(chunk)
                return last_json or {}
            return json.loads(raw)

    def initialize(self):
        self.req_id += 1
        res = self._post(
            {
                "jsonrpc": "2.0",
                "id": self.req_id,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "antigravity-reel-assembler", "version": "1.0.0"},
                },
            }
        )
        # Send initialized notification
        try:
            self._post({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        except Exception:
            pass
        return res

    def call_tool(self, name: str, arguments: dict) -> dict:
        self.req_id += 1
        res = self._post(
            {
                "jsonrpc": "2.0",
                "id": self.req_id,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments},
            }
        )
        if "error" in res:
            raise RuntimeError(f"MCP error in {name}: {res['error']}")
        result = res.get("result", {})
        if result.get("isError"):
            raise RuntimeError(f"Tool error in {name}: {result}")
        content = result.get("content", [])
        if content and content[0].get("type") == "text":
            try:
                return json.loads(content[0]["text"])
            except Exception:
                return {"raw": content[0]["text"]}
        return result


def main():
    with open(PROJECT_DIR / "timeline_meta.json", "r", encoding="utf-8") as f:
        meta = json.load(f)

    mcp = McpClient(MCP_URL)
    mcp.initialize()
    print(f"[MCP] Session initialized: {mcp.session_id}")

    # 1. Create Project
    proj = mcp.call_tool(
        "create_project",
        {
            "name": "Antigravity AI for Students Reel",
            "description": "أهم ميزات الذكاء الاصطناعي للطلاب في Antigravity: Skills و MCP و Agent",
            "compositionWidth": 1080,
            "compositionHeight": 1920,
            "fps": 30,
        },
    )
    print("[MCP] create_project:", json.dumps(proj, ensure_ascii=False))
    project_id = proj.get("projectId") or proj.get("id") or proj.get("result", {}).get("id")
    if not project_id:
        raise RuntimeError(f"Could not extract projectId from: {proj}")

    # 2. Target project
    tgt = mcp.call_tool(
        "target_project",
        {"projectId": project_id, "editorBaseUrl": "http://localhost:5199"},
    )
    print("[MCP] target_project:", json.dumps(tgt, ensure_ascii=False))

    # 3. Begin edit session (auto apply)
    sess = mcp.call_tool(
        "begin_edit_session",
        {"approvalMode": "auto", "clientName": "Antigravity"},
    )
    edit_session_id = sess["editSessionId"]
    print(f"[MCP] editSessionId: {edit_session_id}")

    # 4. Import all scene videos, narration wavs, and BGM/SFX
    scene_ids = ["scene0", "scene1", "scene2", "scene3", "scene4"]
    paths_to_import = []
    for sid in scene_ids:
        paths_to_import.append(str(SCENES_DIR / f"{sid}.mp4"))
        paths_to_import.append(str(AUDIO_DIR / f"{sid}.wav"))
    paths_to_import.append(str(SFX_DIR / "lofi_ambient.wav"))
    paths_to_import.append(str(SFX_DIR / "whoosh.wav"))

    imp = mcp.call_tool(
        "import_assets",
        {"editSessionId": edit_session_id, "paths": paths_to_import},
    )
    print("[MCP] import_assets done")

    # Map imported asset paths/names to assetIds
    assets_list = imp.get("assets") or imp.get("imported") or imp.get("items") or []
    if not assets_list:
        # fallback: read_project
        rp = mcp.call_tool("read_project", {})
        assets_list = rp.get("assets", []) or rp.get("mediaPool", [])

    asset_by_name = {}
    for a in assets_list:
        name = a.get("name") or Path(a.get("path", "")).name
        aid = a.get("id") or a.get("assetId")
        if name and aid:
            asset_by_name[name] = aid
    print(f"[MCP] Mapped {len(asset_by_name)} assets:", list(asset_by_name.keys()))

    # 5. Ensure audio tracks exist (A1 Narration, A2 BGM)
    tracks_res = mcp.call_tool(
        "edit_track",
        {"action": "list", "editSessionId": edit_session_id},
    )
    tracks = tracks_res.get("tracks", [])
    audio_tracks = [t for t in tracks if t.get("type") == "audio" or str(t.get("alias", "")).startswith("A")]
    if len(audio_tracks) < 2:
        mcp.call_tool(
            "edit_track",
            {
                "action": "create",
                "editSessionId": edit_session_id,
                "json": json.dumps({"trackType": "audio", "count": 2 - len(audio_tracks)}),
            },
        )

    # 6. Place video scenes + narration audio + BGM + whoosh SFX
    adds = []
    cur_frame = 0
    fps = 30
    for idx, sid in enumerate(scene_ids):
        dur_sec = meta[sid]["scene_duration"]
        dur_frames = int(round(dur_sec * fps))
        vid_id = asset_by_name.get(f"{sid}.mp4")
        aud_id = asset_by_name.get(f"{sid}.wav")
        if vid_id:
            adds.append(
                {
                    "type": "video",
                    "assetId": vid_id,
                    "track": "V1",
                    "fromFrame": cur_frame,
                }
            )
        if aud_id:
            adds.append(
                {
                    "type": "audio",
                    "assetId": aud_id,
                    "track": "A1",
                    "fromFrame": cur_frame,
                }
            )
        if idx > 0 and "whoosh.wav" in asset_by_name:
            adds.append(
                {
                    "type": "audio",
                    "assetId": asset_by_name["whoosh.wav"],
                    "track": "A2",
                    "fromFrame": max(0, cur_frame - 6),
                }
            )
        cur_frame += dur_frames

    if "lofi_ambient.wav" in asset_by_name:
        adds.append(
            {
                "type": "audio",
                "assetId": asset_by_name["lofi_ambient.wav"],
                "track": "A2",
                "fromFrame": 0,
                "durationInFrames": cur_frame,
            }
        )

    edit_res = mcp.call_tool(
        "edit_item",
        {"editSessionId": edit_session_id, "adds": adds},
    )
    print("[MCP] edit_item adds applied:", len(adds))

    # Lower volume on BGM & whoosh if itemIds returned
    added_items = edit_res.get("added", []) or edit_res.get("adds", [])
    vol_updates = []
    for item in added_items:
        iid = item.get("id") or item.get("itemId")
        aid = item.get("assetId")
        if iid and aid == asset_by_name.get("lofi_ambient.wav"):
            vol_updates.append({"type": "audio", "itemId": iid, "volume": 0.12, "fadeOutSeconds": 1.5})
        elif iid and aid == asset_by_name.get("whoosh.wav"):
            vol_updates.append({"type": "audio", "itemId": iid, "volume": 0.35})
    if vol_updates:
        mcp.call_tool(
            "edit_item",
            {"editSessionId": edit_session_id, "updates": vol_updates},
        )
        print("[MCP] Updated BGM/SFX volume levels")

    # 7. Review & commit edit session
    rev = mcp.call_tool(
        "review_edit_session",
        {
            "editSessionId": edit_session_id,
            "summary": "Assembled 5-scene Antigravity AI for Students Reel (1080x1920 @ 30fps) with Arabic narration, RTL subtitles, and BGM/SFX.",
        },
    )
    print("[MCP] review_edit_session:", json.dumps(rev, ensure_ascii=False))

    url_res = mcp.call_tool("get_editor_url", {"projectId": project_id})
    print("[MCP] EDITOR_URL:", json.dumps(url_res, ensure_ascii=False))


if __name__ == "__main__":
    main()
