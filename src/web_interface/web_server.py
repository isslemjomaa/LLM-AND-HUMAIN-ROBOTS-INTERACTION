#!/usr/bin/env python3
import asyncio
import json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
import uvicorn
import os

app = FastAPI()

# --- ROS2 NODE ---
class WebBridge(Node):
    def __init__(self):
        super().__init__('web_bridge')

        self.voice_pub = self.create_publisher(String, 'voice_input', 10)
        self.response_sub = self.create_subscription(
            String, 'llm_responses', self.callback_response, 10)

        self.ws = None

    def callback_response(self, msg):
        if self.ws:
            asyncio.create_task(
                self.ws.send_text(json.dumps({
                    "type": "robot_response",
                    "data": msg.data
                }))
            )

bridge = None

@app.get("/")
async def index():
    html_path = os.path.join(os.path.dirname(__file__), "static/index.html")
    return FileResponse(html_path)

@app.on_event("startup")
async def startup_event():
    global bridge
    rclpy.init()
    bridge = WebBridge()
    asyncio.create_task(ros_spin())

async def ros_spin():
    while rclpy.ok():
        rclpy.spin_once(bridge, timeout_sec=0.01)
        await asyncio.sleep(0.01)

# --- WEBSOCKET ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    bridge.ws = websocket

    while True:
        data = await websocket.receive_text()
        msg = String()
        msg.data = data
        bridge.voice_pub.publish(msg)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
