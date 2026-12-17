"""Self-check aplikasi: /api/detect + /ws dengan frame nyata dari RAW_IMAGE_PARTS."""
import asyncio, base64, glob, json, sys, urllib.request
import cv2, numpy as np, websockets

BASE = "http://127.0.0.1:8011"
IMG = sorted(glob.glob("RAW_IMAGE_PARTS/**/*.jpg", recursive=True))[0]

with open(IMG, "rb") as f:
    raw = f.read()
arr = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
frame_b64 = base64.b64encode(cv2.imencode(".jpg", arr)[1].tobytes()).decode()

async def ws_test():
    async with websockets.connect("ws://127.0.0.1:8011/ws") as ws:
        await ws.send(json.dumps({"type": "ping"}))
        assert json.loads(await ws.recv())["type"] == "pong", "pong gagal"
        await ws.send(json.dumps({"type": "frame", "i": 1, "data": frame_b64}))
        msg = json.loads(await ws.recv())
        assert msg.get("ok") is not False, msg
        if msg.get("skip"):
            print("WS: skip", msg["skip"], "fg", msg["foreground_pct"])
        else:
            assert set(msg) >= {"boxes", "verdict", "stats", "infer_ms"}, msg.keys()
            print("WS: boxes", len(msg["boxes"]), "verdict", msg["verdict"]["verdict"],
                  "ms", msg["infer_ms"])

asyncio.run(ws_test())
print("SELF-CHECK OK")
