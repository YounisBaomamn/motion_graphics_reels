# -*- coding: utf-8 -*-
import json
import urllib.request
from pathlib import Path

MCP_URL = "http://localhost:5199/api/external-mcp/mcp"
PROJ_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_features")
SCENES_DIR = PROJ_DIR / "scenes"
AUDIO_WAV = PROJ_DIR / "audio" / "odoo20_sales_master.wav"


class McpClient:
    def __init__(self, url: str):
        self.url = url
        self.session_id = None
        self._id = 0

    def _post(self, payload: dict) -> dict:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.session_id:
            headers["mcp-session-id"] = self.session_id
        req = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            sid = resp.headers.get("mcp-session-id")
            if sid:
                self.session_id = sid
            raw = resp.read().decode("utf-8")
            ctype = resp.headers.get("Content-Type", "")
            if "text/event-stream" in ctype:
                for line in raw.splitlines():
                    if line.startswith("data: "):
                        return json.loads(line[6:])
            return json.loads(raw)

    def initialize(self):
        self._id += 1
        res = self._post({
            "jsonrpc": "2.0",
            "id": self._id,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "odoo20-sales-builder", "version": "1.0"},
            },
        })
        # Send initialized notification
        try:
            self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except Exception:
            pass
        return res

    def call(self, name: str, arguments: dict) -> dict:
        self._id += 1
        res = self._post({
            "jsonrpc": "2.0",
            "id": self._id,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        })
        if "error" in res:
            raise RuntimeError(f"MCP error in {name}: {res['error']}")
        content = res.get("result", {}).get("content", [])
        text = content[0].get("text", "{}") if content else "{}"
        parsed = json.loads(text)
        if res.get("result", {}).get("isError"):
            raise RuntimeError(f"Tool error in {name}: {parsed}")
        return parsed


def main():
    mcp = McpClient(MCP_URL)
    mcp.initialize()

    # 1. Create new project
    proj = mcp.call("create_project", {
        "name": "Odoo 20 Sales Features (مبيعات أودو 20)",
        "description": "Odoo 20 Sales Features Reel - Brand: odoo_enterprise",
        "compositionWidth": 1080,
        "compositionHeight": 1920,
        "fps": 30,
    })
    project_id = proj["project"]["id"] if "project" in proj else proj["id"]
    editor_url = proj.get("editorUrl") or f"http://localhost:5199/#/editor/{project_id}"
    print(f"[MCP] Created project: {project_id} -> {editor_url}")

    # 2. Target project (in case needed) & begin_edit_session
    sess = mcp.call("begin_edit_session", {
        "approvalMode": "auto",
        "clientName": "Antigravity",
        "editorProjectId": project_id,
    })
    edit_sid = sess["editSessionId"]
    print(f"[MCP] Edit session: {edit_sid}")

    # 3. Import assets
    paths = [str(SCENES_DIR / f"scene_{i:02d}.mp4") for i in range(1, 7)] + [str(AUDIO_WAV)]
    imp = mcp.call("import_assets", {
        "editSessionId": edit_sid,
        "editorProjectId": project_id,
        "paths": paths,
    })
    assets = imp.get("assets", [])
    print(f"[MCP] Imported {len(assets)} assets")

    # 4. Ensure audio track A1 exists
    tracks_res = mcp.call("edit_track", {
        "action": "list",
        "editSessionId": edit_sid,
        "editorProjectId": project_id,
    })
    tracks = tracks_res.get("tracks", [])
    has_audio = any(t.get("type") == "audio" or str(t.get("alias", "")).startswith("A") for t in tracks)
    if not has_audio:
        mcp.call("edit_track", {
            "action": "create",
            "editSessionId": edit_sid,
            "editorProjectId": project_id,
            "json": json.dumps({"trackType": "audio", "name": "Master Audio"}),
        })

    # 5. Add video scenes sequentially on V1 and audio on A1
    adds = []
    cur_frame = 0
    for a in assets:
        atype = a.get("type")
        aid = a.get("id")
        dur_frames = int(a.get("durationInFrames") or round((a.get("durationInSeconds") or 5.0) * 30))
        if atype == "video":
            adds.append({
                "type": "video",
                "assetId": aid,
                "track": "V1",
                "fromFrame": cur_frame,
                "durationInFrames": dur_frames,
            })
            cur_frame += dur_frames
        elif atype == "audio":
            adds.append({
                "type": "audio",
                "assetId": aid,
                "track": "A1",
                "fromFrame": 0,
                "durationInFrames": dur_frames,
            })

    mcp.call("edit_item", {
        "editSessionId": edit_sid,
        "editorProjectId": project_id,
        "adds": adds,
    })
    print(f"[MCP] Added {len(adds)} timeline items (total video frames: {cur_frame})")

    # 6. Review & apply
    rev = mcp.call("review_edit_session", {
        "editSessionId": edit_sid,
        "editorProjectId": project_id,
        "summary": "Assembled 6 Odoo 20 Sales motion graphics scenes and mastered Arabic voiceover + SFX/BGM.",
    })
    print("[MCP] Review result:", json.dumps(rev, ensure_ascii=False))
    print(f"EDITOR_URL={editor_url}")


if __name__ == "__main__":
    main()
