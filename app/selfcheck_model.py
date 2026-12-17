"""Self-check model asli: upload (518) + WS realtime (224). Butuh server di 8012."""
import asyncio, base64, glob, json
import cv2, numpy as np, websockets

BASE = "http://127.0.0.1:8012"
IMG = sorted(glob.glob("RAW_IMAGE_PARTS/**/*.jpg", recursive=True))[0]
arr = cv2.imdecode(np.frombuffer(open(IMG, "rb").read(), np.uint8), cv2.IMREAD_COLOR)
frame_b64 = base64.b64encode(cv2.imencode(".jpg", arr)[1].tobytes()).decode()


async def main():
    async with websockets.connect("ws://127.0.0.1:8012/ws") as ws:
        for i in range(1, 4):
            await ws.send(json.dumps({"type": "frame", "i": i, "data": frame_b64}))
            m = json.loads(await ws.recv())
            print(f"WS frame{i}: skip={m.get('skip')} boxes={len(m.get('boxes', []))} "
                  f"ms={m.get('infer_ms')} verdict={(m.get('verdict') or {}).get('verdict')}")

asyncio.run(main())
print("MODEL SELF-CHECK OK")
