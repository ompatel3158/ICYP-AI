import mss
import mss.tools
import pyautogui
import base64
import io
import os
import time
import subprocess
import webbrowser
from PIL import Image
import config

try:
    import pygetwindow as pygetwindow
except Exception:
    pygetwindow = None

try:
    import pytesseract
except Exception:
    pytesseract = None

# Setup safety
pyautogui.FAILSAFE = config.PYAUTOGUI_FAILSAFE
pyautogui.PAUSE = 0.5  # Add a small pause between operations


def capture_screen_base64():
    """Captures the primary monitor and returns as a base64 encoded string after resizing within limits."""
    # Optimization: Eliminate disk I/O by converting mss raw bytes directly to a PIL Image in memory.
    # This reduces screenshot capture latency significantly (~3x faster in local benchmarks).
    with mss.mss() as sct:
        # Grab first monitor
        # Fallback to monitors[0] if monitors[1] is unavailable (e.g. headless setups without secondary monitor)
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)

        # Convert directly to PIL Image using BGRA raw bytes
        img = Image.frombytes('RGB', sct_img.size, sct_img.bgra, 'raw', 'BGRX')

    # Compress and resize directly in memory
    img.thumbnail((config.MAX_IMAGE_WIDTH, config.MAX_IMAGE_HEIGHT))

    # Save to an in-memory bytes buffer instead of disk
    buffer = io.BytesIO()
    img.convert("RGB").save(buffer, format="JPEG", quality=80)

    # Read resized into base64 from buffer
    encoded_string = base64.b64encode(buffer.getvalue()).decode('utf-8')

    return encoded_string


def capture_screen_file(file_name="current_screen.png"):
    """Capture a raw full-size screen PNG inside workspace temp and return the path."""
    capture_path = os.path.join(config.TEMP_DIR, file_name)
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=capture_path)
    return capture_path

# Basic PyAutoGUI Expositions


def move_mouse(x, y):
    pyautogui.moveTo(x, y, duration=0.25)
    return f"Moved mouse to {x}, {y}"


def click(x=None, y=None, button='left'):
    if x is not None and y is not None:
        pyautogui.click(x=x, y=y, button=button)
        return f"Clicked {button} button at {x}, {y}"
    else:
        pyautogui.click(button=button)
        return f"Clicked {button} button at current location"


def click_text(target_text, button='left'):
    """Find visible text with OCR and click its center. Requires local tesseract installation."""
    if not target_text or not target_text.strip():
        return "No target text was provided for OCR click."

    if pytesseract is None:
        return "OCR dependency is missing. Install pytesseract and local Tesseract binaries in workspace dependencies."

    if os.path.exists(config.TESSERACT_CMD):
        pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD
    elif hasattr(config, "TESSERACT_CMD_WORKSPACE") and os.path.exists(config.TESSERACT_CMD_WORKSPACE):
        pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD_WORKSPACE

    image_path = capture_screen_file("ocr_capture.png")
    try:
        data = pytesseract.image_to_data(Image.open(image_path), output_type=pytesseract.Output.DICT)
        best_match = None

        for i, text in enumerate(data.get("text", [])):
            if text and target_text.lower() in text.lower():
                x = data["left"][i]
                y = data["top"][i]
                w = data["width"][i]
                h = data["height"][i]
                best_match = (x + w // 2, y + h // 2, text)
                break

        if not best_match:
            return f"OCR could not find text containing '{target_text}'."

        cx, cy, found_text = best_match
        pyautogui.click(x=cx, y=cy, button=button)
        return f"OCR click success on '{found_text}' at {cx}, {cy}"
    except Exception as e:
        return f"OCR click failed: {e}"
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)


def type_text(text):
    pyautogui.write(text, interval=0.01)
    return f"Typed text: {text}"


def press_key(key):
    pyautogui.press(key)
    return f"Pressed key: {key}"


def hotkey(*keys):
    pyautogui.hotkey(*keys)
    return f"Executed hotkey: {', '.join(keys)}"


def scroll(amount):
    pyautogui.scroll(int(amount))
    return f"Scrolled by {int(amount)}"


def launch_app(app_name):
    """Launch a local Windows app by name or path."""
    name = (app_name or "").strip().lower()
    if not name:
        return "No app name was provided."

    try:
        if name in {"notepad", "notepad.exe"}:
            subprocess.Popen(["notepad.exe"], shell=False)
            return "Launched Notepad"

        if name in {"calculator", "calc", "calc.exe"}:
            subprocess.Popen(["calc.exe"], shell=False)
            return "Launched Calculator"

        if name in {"chrome", "google chrome"}:
            try:
                # Try to use start command which uses Windows app paths
                subprocess.Popen("start chrome", shell=True)
                return "Launched Google Chrome"
            except Exception:
                pass

        if name in {"edge", "microsoft edge"}:
            try:
                subprocess.Popen("start msedge", shell=True)
                return "Launched Microsoft Edge"
            except Exception:
                pass

        if name in {"browser"}:
            # Use the default browser if the exact app is unknown.
            webbrowser.open_new("about:blank")
            return "Opened default browser"

        if name in {"chatgpt", "chat gpt"}:
            webbrowser.open_new("https://chatgpt.com")
            return "Opened ChatGPT in browser"

        if os.path.exists(app_name):
            subprocess.Popen([app_name], shell=False)
            return f"Launched application at {app_name}"

        # Fallback to shell open which lets Windows resolve the app name.
        os.startfile(app_name)
        return f"Launched {app_name}"
    except Exception as e:
        return f"Failed to launch {app_name}: {e}"


def open_url(url):
    """Open a URL in the default browser as a new page/tab."""
    if not url:
        return "No URL was provided."

    try:
        webbrowser.open_new(url)
        return f"Opened URL in browser: {url}"
    except Exception as e:
        return f"Failed to open URL {url}: {e}"


def open_web_search(query):
    """Open a Google search in the default browser."""
    safe_query = (query or "").strip()
    if not safe_query:
        return "No search query was provided."

    from urllib.parse import quote_plus

    search_url = f"https://www.google.com/search?q={quote_plus(safe_query)}"
    return open_url(search_url)


def wait_for_window_focus(expected_titles, timeout_seconds=5):
    """Wait until the active window title contains one of the expected titles."""
    titles = [str(title).lower() for title in (expected_titles or []) if str(title).strip()]
    if not titles or pygetwindow is None:
        time.sleep(min(max(timeout_seconds, 0), 5))
        return "Waited for the app to open."

    deadline = time.time() + max(timeout_seconds, 0)
    last_title = ""

    while time.time() < deadline:
        try:
            active_window = pygetwindow.getActiveWindow()
            last_title = (active_window.title or "") if active_window else ""
            lowered = last_title.lower()
            if any(expected in lowered for expected in titles):
                return f"Focused window: {last_title}"

            for window in pygetwindow.getAllWindows():
                window_title = (window.title or "").lower()
                if any(expected in window_title for expected in titles):
                    try:
                        window.activate()
                    except Exception:
                        pass
                    try:
                        window.restore()
                    except Exception:
                        pass
                    time.sleep(0.2)
                    active_window = pygetwindow.getActiveWindow()
                    last_title = (active_window.title or "") if active_window else window.title or ""
                    if any(expected in last_title.lower() for expected in titles):
                        return f"Focused window: {last_title}"
        except Exception:
            pass

        time.sleep(0.2)

    return f"Timed out waiting for focus: {last_title or 'unknown window'}"
