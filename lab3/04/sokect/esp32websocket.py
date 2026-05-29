import json
from aiohttp import web

dev_ws = None
web_clients = set()


async def index(request):
    return web.FileResponse("./index.html")


async def dhtchart(request):
    return web.FileResponse("./dhtchart.html")


async def websocket_handler(request):
    global dev_ws

    ws = web.WebSocketResponse()
    await ws.prepare(request)

    role = None
    print("WebSocket client connected")

    async for msg in ws:
        if msg.type == web.WSMsgType.TEXT:
            try:
                data = json.loads(msg.data)
            except Exception:
                print("Invalid message:", msg.data)
                continue

            msg_type = data.get("type")

            if msg_type == "join_dev":
                role = "DEV"
                dev_ws = ws
                print("on_join_dev")

            elif msg_type == "join_web":
                role = "WEB"
                web_clients.add(ws)
                print("on_join_web")

            elif msg_type == "led":
                print("received led:", data)

                if dev_ws is not None:
                    await dev_ws.send_str(json.dumps({
                        "type": "led_control",
                        "data": data.get("data")
                    }))

            elif msg_type == "events":
                print("received events:", data)

                for client in list(web_clients):
                    if not client.closed:
                        await client.send_str(json.dumps({
                            "type": "dht_chart",
                            "temperature": data.get("temperature"),
                            "humidity": data.get("humidity")
                        }))

    if role == "WEB":
        web_clients.discard(ws)

    if role == "DEV" and dev_ws == ws:
        dev_ws = None

    print("WebSocket client disconnected")
    return ws


app = web.Application()
app.router.add_get("/", index)
app.router.add_get("/dhtchart", dhtchart)
app.router.add_get("/ws", websocket_handler)

web.run_app(app, host="0.0.0.0", port=8080)