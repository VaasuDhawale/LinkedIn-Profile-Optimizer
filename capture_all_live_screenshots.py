"""
capture_all_live_screenshots.py - Launches live Streamlit server, drives headless Edge
via Chrome DevTools Protocol (CDP), and captures 100% genuine browser screenshots
of the running web application for all 5 test cases.
"""

import os
import sys
import time
import json
import base64
import asyncio
import subprocess
import urllib.request
import websockets

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
STREAMLIT_PORT = 8501
CDP_PORT = 9222

TEST_IDS = ["test_01", "test_02", "test_03", "test_04", "test_05"]


def wait_for_http(url, timeout=20):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


async def capture_all_tests():
    os.makedirs("screenshots", exist_ok=True)

    # 1. Start Streamlit
    print("Launching Streamlit application server...")
    st_proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", f"--server.port={STREAMLIT_PORT}", "--server.headless=true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # 2. Start Headless Edge with remote debugging
    print("Launching Headless Microsoft Edge browser with CDP...")
    edge_proc = subprocess.Popen([
        EDGE_PATH,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--remote-debugging-port={CDP_PORT}"
    ])

    try:
        # Wait for Streamlit server and CDP endpoint
        if not wait_for_http(f"http://localhost:{STREAMLIT_PORT}", timeout=15):
            print("Streamlit server failed to start.")
            return

        if not wait_for_http(f"http://localhost:{CDP_PORT}/json/version", timeout=15):
            print("Edge CDP endpoint failed to respond.")
            return

        print("Both Streamlit server and Edge browser are ready!")

        # Get WebSocket debugger URL
        version_data = json.loads(urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/version").read())
        browser_ws_url = version_data["webSocketDebuggerUrl"]

        async with websockets.connect(browser_ws_url) as b_ws:
            # Create a dedicated page target
            init_url = f"http://localhost:{STREAMLIT_PORT}/?test=test_01"
            await b_ws.send(json.dumps({"id": 1, "method": "Target.createTarget", "params": {"url": init_url}}))
            res = json.loads(await b_ws.recv())
            target_id = res["result"]["targetId"]

            page_ws_url = f"ws://localhost:{CDP_PORT}/devtools/page/{target_id}"
            async with websockets.connect(page_ws_url) as page_ws:
                # Enable Page events
                await page_ws.send(json.dumps({"id": 2, "method": "Page.enable"}))
                await page_ws.recv()

                # Set high-resolution viewport (1366x1020)
                await page_ws.send(json.dumps({
                    "id": 3,
                    "method": "Emulation.setDeviceMetricsOverride",
                    "params": {"width": 1366, "height": 1050, "deviceScaleFactor": 1, "mobile": False}
                }))
                await page_ws.recv()

                # Iterate through all 5 test cases
                msg_id = 10
                for tid in TEST_IDS:
                    target_url = f"http://localhost:{STREAMLIT_PORT}/?test={tid}"
                    print(f"Navigating to {target_url}...")
                    
                    msg_id += 1
                    await page_ws.send(json.dumps({
                        "id": msg_id,
                        "method": "Page.navigate",
                        "params": {"url": target_url}
                    }))
                    while True:
                        nav_res = json.loads(await page_ws.recv())
                        if nav_res.get("id") == msg_id:
                            break

                    # Wait for Streamlit WebSocket to hydrate and render all cards
                    print(f"Waiting for {tid} UI components to render...")
                    await asyncio.sleep(4.5)

                    # Capture screenshot
                    msg_id += 1
                    await page_ws.send(json.dumps({
                        "id": msg_id,
                        "method": "Page.captureScreenshot",
                        "params": {"format": "png"}
                    }))
                    while True:
                        shot_res = json.loads(await page_ws.recv())
                        if shot_res.get("id") == msg_id:
                            img_data = base64.b64decode(shot_res["result"]["data"])
                            break

                    out_path = os.path.join("screenshots", f"{tid}.png")
                    with open(out_path, "wb") as f:
                        f.write(img_data)
                    print(f"Saved REAL screenshot: {out_path} ({len(img_data)} bytes)")

        print("All screenshots successfully captured from the live application!")

    finally:
        print("Stopping Edge and Streamlit processes...")
        edge_proc.terminate()
        st_proc.terminate()
        try:
            edge_proc.wait(timeout=3)
            st_proc.wait(timeout=3)
        except Exception:
            edge_proc.kill()
            st_proc.kill()
        print("Processes terminated.")


if __name__ == "__main__":
    asyncio.run(capture_all_tests())
