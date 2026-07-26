import json
import os
import re
import time
from typing import Any, Dict, List

import openai

import config
from audio import speak_tts
from semantic_memory import SemanticMemoryStore
from vision_control import (
    capture_screen_base64,
    click,
    click_text,
    launch_app,
    hotkey,
    move_mouse,
    press_key,
    scroll,
    type_text,
    open_url,
    open_web_search,
    wait_for_window_focus,
)
from web_tools import access_other_ai, web_search

# Initialize LM Studio client
client = openai.OpenAI(
    base_url=config.LM_STUDIO_URL,
    api_key="lm-studio"
)


def _preferred_model(purpose: str, with_vision: bool = False) -> str:
    if with_vision:
        return config.PRIMARY_MODEL

    if purpose in ["summary", "rewrite", "router"]:
        return config.FAST_MODEL

    return config.PRIMARY_MODEL


def _create_chat_completion(
    *,
    messages: List[Dict[str, Any]],
    temperature: float,
    max_tokens: int,
    purpose: str,
    with_vision: bool,
    tools: List[Dict[str, Any]] = None,
):
    preferred = _preferred_model(purpose=purpose, with_vision=with_vision)
    models_to_try = [preferred]
    if "local-model" not in models_to_try:
        models_to_try.append("local-model")

    last_error = None
    for model_name in models_to_try:
        try:
            payload = {
                "model": model_name,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if tools:
                payload["tools"] = tools
            return client.chat.completions.create(**payload)
        except Exception as e:
            last_error = e

    raise last_error


def _extract_reasoning(response_message: Any) -> str:
    reasoning_text = getattr(response_message, "reasoning_content", "") or ""
    if not reasoning_text and hasattr(response_message, "model_extra") and response_message.model_extra:
        reasoning_text = response_message.model_extra.get("reasoning_content", "") or response_message.model_extra.get("reasoning", "")
    return (reasoning_text or "").strip()


def _safe_json_loads(text: str) -> Dict[str, Any]:
    try:
        return json.loads(text)
    except Exception:
        return {}


def _extract_json_object(text: str) -> Dict[str, Any]:
    cleaned = (text or "").strip()
    direct = _safe_json_loads(cleaned)
    if direct:
        return direct

    match = re.search(r"\{[\s\S]*\}", cleaned)
    if match:
        return _safe_json_loads(match.group(0))

    return {}


def _clean_assistant_text(text: str) -> str:
    """Normalize assistant output to plain text for UI and TTS (no markdown/bullets)."""
    cleaned = (text or "").strip()
    if not cleaned:
        return ""

    # Remove common markdown emphasis markers.
    cleaned = cleaned.replace("**", "")
    cleaned = cleaned.replace("__", "")
    cleaned = cleaned.replace("*", "")
    cleaned = cleaned.replace("`", "")

    # Convert markdown list lines into simple sentences.
    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    normalized_lines = []
    for line in lines:
        if line.startswith("- ") or line.startswith("• "):
            normalized_lines.append(line[2:].strip())
        elif re.match(r"^\d+\.\s+", line):
            normalized_lines.append(re.sub(r"^\d+\.\s+", "", line).strip())
        else:
            normalized_lines.append(line)

    cleaned = " ".join(normalized_lines)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _compute_screen_fingerprint(image_b64: str) -> str:
    try:
        import hashlib

        return hashlib.sha256((image_b64 or "").encode("utf-8")).hexdigest()[:16]
    except Exception:
        return ""


def _extract_steps_from_plan(plan_text: str) -> List[Dict[str, Any]]:
    data = _extract_json_object(plan_text)
    steps = data.get("steps", []) if isinstance(data, dict) else []
    if not isinstance(steps, list):
        return []

    sanitized = []
    for step in steps[:8]:
        if not isinstance(step, dict):
            continue
        action = str(step.get("action", "")).strip()
        if not action:
            continue
        sanitized.append(
            {
                "action": action,
                "args": step.get("args", {}) if isinstance(step.get("args", {}), dict) else {},
                "goal": str(step.get("goal", "")).strip(),
                "verify": str(step.get("verify", "")).strip(),
                "stop_when": str(step.get("stop_when", "")).strip(),
            }
        )
    return sanitized


def describe_current_screen(goal: str, memory: "Memory") -> str:
    screen_b64 = capture_screen_base64()
    prompt = (
        "Describe the current desktop state for a task planner. "
        "Return one short paragraph with visible app/window name, likely focused input area, and any relevant actionable elements. "
        "Do not mention internal reasoning."
    )

    response = _create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "You are describing a desktop screen for a local agent. "
                    "Be concise and factual."
                ),
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Goal: {goal}\nConversation summary: {memory.summary}\n{prompt}"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{screen_b64}"}},
                ],
            },
        ],
        temperature=0.1,
        max_tokens=180,
        purpose="main",
        with_vision=True,
    )
    return _clean_assistant_text(response.choices[0].message.content or "")


def build_task_planner(goal: str, memory: "Memory", screen_hint: str, recent_actions: List[str]) -> List[Dict[str, Any]]:
    planner_prompt = (
        "You are a task planner for a local desktop assistant. "
        "Break the user goal into a short ordered list of concrete steps. "
        "Prefer direct local actions like launch_app, type_text, click_text, click, press_key, or open_web_search. "
        "Use search only when the goal needs external information or when the assistant lacks knowledge. "
        "Return JSON only with keys: objective and steps. "
        "Each step must have action, args, goal, verify. "
        "Keep it small: 1 to 4 steps. "
        f"User goal: {goal}\n"
        f"Conversation summary: {memory.summary}\n"
        f"Recent actions: {recent_actions}\n"
        f"Screen hint: {screen_hint}\n"
        "If the goal is already accomplished, return an empty steps list."
    )

    response = _create_chat_completion(
        messages=[{"role": "user", "content": planner_prompt}],
        temperature=0.1,
        max_tokens=900,
        purpose="router",
        with_vision=False,
    )
    plan_text = response.choices[0].message.content or "{}"
    return _extract_steps_from_plan(plan_text)


def _execute_step_sequence(steps: List[Dict[str, Any]]) -> List[str]:
    results = []
    for step in steps:
        result = execute_planned_step(step)
        results.append(result)

        action = (step or {}).get("action", "")
        args = (step or {}).get("args", {}) or {}
        if action == "launch_app":
            app_name = str(args.get("app_name", "")).lower()
            if "notepad" in app_name:
                results.append(wait_for_window_focus(["notepad"], timeout_seconds=4))
            else:
                results.append(wait_for_window_focus([app_name], timeout_seconds=3))
            time.sleep(0.5)
        elif action in {"open_url", "open_web_search", "web_search", "access_other_ai"}:
            time.sleep(0.8)
        else:
            time.sleep(0.2)

    return results


def _maybe_execute_planned_text(response_text: str) -> List[str]:
    steps = _extract_steps_from_plan(response_text)
    if not steps:
        return []
    return _execute_step_sequence(steps)


def _extract_write_text(prompt: str) -> str:
    text = (prompt or "").strip()
    if not text:
        return ""

    for keyword in ("write", "type"):
        match = re.search(rf"\b{keyword}\b\s+(.+)$", text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip(" .")

    return ""


def execute_planned_step(step: Dict[str, Any]) -> str:
    action = (step or {}).get("action", "")
    args = (step or {}).get("args", {}) or {}

    if action == "launch_app":
        return launch_app(args.get("app_name", ""))
    if action == "open_url":
        return open_url(args.get("url", ""))
    if action == "open_web_search":
        return open_web_search(args.get("query", ""))
    if action == "web_search":
        return web_search(args.get("query", ""))
    if action == "access_other_ai":
        return access_other_ai(args.get("url", ""), args.get("prompt", ""))
    if action == "hotkey":
        keys = args.get("keys") or []
        return hotkey(*keys) if keys else "No hotkey keys were provided."
    if action == "press_key":
        return press_key(args.get("key", "enter"))
    if action == "type_text":
        return type_text(args.get("text", ""))
    if action == "click_text":
        return click_text(args.get("target_text", ""), args.get("button", "left"))
    if action == "click":
        return click(args.get("x"), args.get("y"), args.get("button", "left"))
    if action == "move_mouse":
        return move_mouse(args.get("x"), args.get("y"))
    if action == "scroll":
        return scroll(args.get("amount", -500))

    return f"Unknown planned action: {action}"


def evaluate_autonomous_progress(goal: str, memory: "Memory", latest_message: str, latest_actions: List[str], screen_fingerprint: str, state: Dict[str, Any]) -> Dict[str, Any]:
    completed_markers = [
        "completed",
        "done",
        "opened",
        "launched",
        "written",
        "success",
        "task completed",
        "goal appears completed",
    ]
    lower_message = (latest_message or "").lower()
    if any(marker in lower_message for marker in completed_markers):
        state["goal_complete_count"] = state.get("goal_complete_count", 0) + 1
    else:
        state["goal_complete_count"] = 0

    if screen_fingerprint and screen_fingerprint == state.get("last_screen_fingerprint"):
        state["no_progress_count"] = state.get("no_progress_count", 0) + 1
    else:
        state["no_progress_count"] = 0

    state["last_screen_fingerprint"] = screen_fingerprint
    state["last_action_signature"] = "|".join(latest_actions or [])

    stop_now = state["goal_complete_count"] >= 2 or state["no_progress_count"] >= 4
    if stop_now:
        state["running"] = False
        state["last_message"] = latest_message or "Autonomous task completed."

    return state

# For self-optimization, we'll keep a running summarized history
class Memory:
    def __init__(self, session_id="default"):
        # We store up to max_history_turns interactions
        self.session_id = session_id
        self.history = []
        self.max_history_turns = 10
        self.summary_chunk_size = 5
        self.summary = ""
        self.last_summarized_index = 0

        # 🛡️ Sentinel: Sanitize session_id to prevent path traversal and injection in file/db paths.
        # We keep self.session_id untouched to avoid breaking other parts of the app.
        safe_session_id = re.sub(r"[^\w\-]", "_", str(self.session_id))

        self.semantic_store = SemanticMemoryStore(safe_session_id)
        
        # Load any existing memory from workspace
        self.memory_file = os.path.join(config.SESSIONS_DIR, f"{safe_session_id}.json")
        self._load_memory()

    def add_interaction(self, user_text, agent_response, action_taken, reasoning=""):
        self.history.append({
            "user": user_text,
            "agent": agent_response,
            "action": action_taken,
            "reasoning": reasoning
        })

        # Semantic memory starts future-plan #1 using local vector-like retrieval.
        self.semantic_store.add("user", user_text)
        if agent_response:
            self.semantic_store.add("assistant", agent_response)
        if reasoning:
            self.semantic_store.add("reasoning", reasoning[:1000])
        
        if len(self.history) - self.last_summarized_index >= self.max_history_turns:
            self._summarize_and_prune()
            
        self._save_memory()

    def _summarize_and_prune(self):
        """Summarize old chunks without deleting full chat history."""
        start = self.last_summarized_index
        end = min(start + self.summary_chunk_size, len(self.history))
        old_history = self.history[start:end]
        if not old_history:
            return
        
        # Ask LLM to summarize
        prompt = f"Summarize these past interactions briefly:\n{json.dumps(old_history)}\nPrevious Summary: {self.summary}"
        try:
            response = _create_chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=280,
                purpose="summary",
                with_vision=False,
            )
            self.summary = response.choices[0].message.content
            self.last_summarized_index = end
        except Exception:
            pass # fallback to simple truncate on failure
            
    def _save_memory(self):
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            json.dump(
                {
                    "summary": self.summary,
                    "history": self.history,
                    "last_summarized_index": self.last_summarized_index,
                },
                f,
                ensure_ascii=False,
            )
            
    def _load_memory(self):
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.summary = data.get("summary", "")
                    self.history = data.get("history", [])
                    self.last_summarized_index = int(data.get("last_summarized_index", 0))
            except:
                pass

    def get_relevant_context(self, query: str, limit: int = 3) -> List[str]:
        return self.semantic_store.search(query=query, limit=limit)


def build_tools():
    """Defines the array of tools strictly to our PyAutoGUI/System bindings"""
    return [
        {
            "type": "function",
            "function": {
                "name": "move_mouse",
                "description": "Move the mouse cursor to specific x, y coordinates",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "x": {"type": "integer"},
                        "y": {"type": "integer"}
                    },
                    "required": ["x", "y"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "click",
                "description": "Click the mouse button at current location or specified x,y",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "x": {"type": "integer"},
                        "y": {"type": "integer"},
                        "button": {"type": "string", "enum": ["left", "right", "middle"]}
                    }
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "type_text",
                "description": "Type a string of text on the keyboard",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"}
                    },
                    "required": ["text"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "press_key",
                "description": "Press a single keyboard key (e.g. 'enter', 'tab', 'shift')",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "key": {"type": "string"}
                    },
                    "required": ["key"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "hotkey",
                "description": "Execute a keyboard combination (e.g. 'ctrl', 'c' or 'win', 'r')",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keys": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["keys"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "scroll",
                "description": "Scroll vertically. Positive values scroll up, negative values scroll down.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "amount": {"type": "integer"}
                    },
                    "required": ["amount"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "click_text",
                "description": "Use OCR to find visible text on screen and click it.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "target_text": {"type": "string"},
                        "button": {"type": "string", "enum": ["left", "right", "middle"]}
                    },
                    "required": ["target_text"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "web_search",
                "description": "Run a quick web search to gather external information.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"}
                    },
                    "required": ["query"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "access_other_ai",
                "description": "Access another AI web app with a URL and prompt using persistent browser profile.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string"},
                        "prompt": {"type": "string"}
                    },
                    "required": ["url", "prompt"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "launch_app",
                "description": "Launch a local Windows application like Notepad or Calculator.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "app_name": {"type": "string"}
                    },
                    "required": ["app_name"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "open_url",
                "description": "Open a URL in the default browser as a new page or tab.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string"}
                    },
                    "required": ["url"]
                }
            }
        }
    ]


def _execute_tool_call(function_name: str, function_args: Dict[str, Any]) -> str:
    try:
        if function_name == "move_mouse":
            return move_mouse(function_args.get("x"), function_args.get("y"))
        if function_name == "click":
            return click(function_args.get("x"), function_args.get("y"), function_args.get("button", "left"))
        if function_name == "type_text":
            return type_text(function_args.get("text", ""))
        if function_name == "press_key":
            return press_key(function_args.get("key", "enter"))
        if function_name == "hotkey":
            keys = function_args.get("keys") or []
            return hotkey(*keys) if keys else "No hotkey keys were provided."
        if function_name == "scroll":
            return scroll(function_args.get("amount", -500))
        if function_name == "click_text":
            target_text = function_args.get("target_text", "")
            button = function_args.get("button", "left")
            result = click_text(target_text, button)
            if result.startswith("OCR dependency is missing") or result.startswith("OCR click failed"):
                fallback = _click_text_with_vision(target_text=target_text, button=button)
                return f"{result} | {fallback}"
            return result
        if function_name == "web_search":
            return web_search(function_args.get("query", ""))
        if function_name == "access_other_ai":
            return access_other_ai(function_args.get("url", ""), function_args.get("prompt", ""))
        if function_name == "launch_app":
            return launch_app(function_args.get("app_name", ""))
        if function_name == "open_url":
            return open_url(function_args.get("url", ""))
        return f"Unknown function: {function_name}"
    except Exception as e:
        return f"Tool {function_name} failed: {e}"


def _click_text_with_vision(target_text: str, button: str = "left") -> str:
    if not target_text:
        return "Vision fallback did not run because target text was empty."

    b64_image = capture_screen_base64()
    messages = [
        {
            "role": "system",
            "content": (
                "Locate text on screen and return only JSON with keys: "
                "x (int|null), y (int|null), found_text (string), confidence (0-1), reason (string)."
            ),
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        f"Find and click text similar to: '{target_text}'. "
                        "If not found, return x and y as null with reason. JSON only."
                    ),
                },
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_image}"}},
            ],
        },
    ]

    try:
        response = _create_chat_completion(
            messages=messages,
            temperature=0.0,
            max_tokens=240,
            purpose="main",
            with_vision=True,
        )
        raw = (response.choices[0].message.content or "").strip()
        data = _extract_json_object(raw)

        x = data.get("x")
        y = data.get("y")
        if isinstance(x, int) and isinstance(y, int):
            return click(x=x, y=y, button=button) + " (vision fallback)"

        reason = data.get("reason") or "Text not found by vision fallback"
        return f"Vision fallback could not locate '{target_text}': {reason}"
    except Exception as e:
        return f"Vision fallback failed: {e}"


def _generate_human_fallback(prompt: str, actions_taken: List[str], autonomous: bool) -> str:
    if not actions_taken:
        if autonomous:
            return "I checked the screen and did not perform an action on this cycle."
        return "I checked your request and screen context. Tell me your next step and I can continue."

    action_preview = "; ".join(actions_taken[:3])
    if autonomous:
        return f"Autonomous step complete: {action_preview}"

    rewrite_prompt = (
        "Write a short, natural, friendly assistant message. "
        "Mention what action was just done and what the user can do next. "
        f"User request: {prompt}\nActions: {action_preview}"
    )
    try:
        rewrite = _create_chat_completion(
            messages=[{"role": "user", "content": rewrite_prompt}],
            temperature=0.5,
            max_tokens=140,
            purpose="rewrite",
            with_vision=False,
        )
        text = (rewrite.choices[0].message.content or "").strip()
        if text:
            return text
    except Exception:
        pass

    return f"Done. I just completed this step: {action_preview}"


def _generate_dynamic_action_plan(prompt: str, memory: "Memory") -> List[Dict[str, Any]]:
    try:
        screen_hint = describe_current_screen(prompt, memory)
        recent_actions = [item.get("action", "") for item in memory.history[-5:]]
        return build_task_planner(prompt, memory, screen_hint, recent_actions)
    except Exception:
        return []


def _classify_request_mode(prompt: str, memory: "Memory") -> str:
    classifier_prompt = (
        "Classify the user's request as either chat or action. "
        "Use chat for questions, conversation, opinions, explanations, identity, or when no desktop action is needed. "
        "Use action only when the user wants the computer to open, type, click, search, write, save, navigate, or otherwise operate the PC. "
        "Return JSON only with keys: mode and reason. Mode must be chat or action. "
        f"User request: {prompt}\n"
        f"Conversation summary: {memory.summary}"
    )

    try:
        response = _create_chat_completion(
            messages=[{"role": "user", "content": classifier_prompt}],
            temperature=0.0,
            max_tokens=80,
            purpose="router",
            with_vision=False,
        )
        data = _extract_json_object(response.choices[0].message.content or "")
        mode = str(data.get("mode", "")).strip().lower()
        if mode in {"chat", "action"}:
            return mode
    except Exception:
        pass

    # Safe fallback: if the user seems to ask for a desktop task, treat it as action.
    lowered = (prompt or "").lower()
    if any(term in lowered for term in ["open ", "click ", "type ", "press ", "search ", "write ", "save ", "go to ", "navigate "]):
        return "action"
    return "chat"


def _chat_only_response(prompt: str, memory: "Memory") -> str:
    relevant_context = memory.get_relevant_context(prompt, limit=3)
    relevant_context_text = "\n".join(f"- {item}" for item in relevant_context) or "- No relevant semantic context yet."

    messages = [
        {
            "role": "system",
            "content": (
                "You are AURA, a warm local assistant. Answer directly and naturally. "
                "Do not plan desktop actions unless the user explicitly asks you to operate the computer. "
                "Do not mention internal thinking or step-by-step reasoning. "
                "Respond in plain text only."
            ),
        },
        {
            "role": "user",
            "content": (
                f"User request: {prompt}\n"
                f"Relevant semantic memory:\n{relevant_context_text}"
            ),
        },
    ]

    response = _create_chat_completion(
        messages=messages,
        temperature=0.4,
        max_tokens=320,
        purpose="main",
        with_vision=False,
    )

    text = _clean_assistant_text(response.choices[0].message.content or "")
    return text or "I’m here."


def _is_identity_question(prompt: str) -> bool:
    text = (prompt or "").strip().lower()
    return any(
        phrase in text
        for phrase in [
            "who am i",
            "who i am",
            "who are you",
            "what am i",
            "tell me about me",
            "do you know me",
        ]
    )


def _identity_response(prompt: str, memory: Memory) -> str:
    text = (prompt or "").strip().lower()
    if "who are you" in text:
        return (
            "I am AURA, your local PC assistant. I run locally, help with desktop tasks, and try to keep your workspace private."
        )

    if any(phrase in text for phrase in ["who am i", "who i am", "what am i", "tell me about me", "do you know me"]):
        if memory.history:
            return (
                "You are Om, the person using this assistant. You’ve been shaping AURA into your local helper and testing it for fun."
            )
        return "You are Om, the person using this local assistant."

    return "I know you as the person using AURA locally."


def _run_autonomous_shortcut(prompt: str, memory: Memory):
    """Handle common local-desktop goals deterministically to avoid random autonomous clicks."""
    p = (prompt or "").lower()
    return None


def run_agent_loop(prompt, memory, autonomous=False):
    if _is_identity_question(prompt):
        agent_text = _identity_response(prompt, memory)
        memory.add_interaction(prompt, agent_text, [], reasoning="identity_question")
        if not autonomous:
            speak_tts(agent_text)
        return agent_text, [], "identity_question"

    request_mode = "action" if autonomous else _classify_request_mode(prompt, memory)

    if request_mode == "chat":
        agent_text = _chat_only_response(prompt, memory)
        memory.add_interaction(prompt, agent_text, [], reasoning="chat_mode")
        if not autonomous:
            speak_tts(agent_text)
        return agent_text, [], "chat_mode"

    if autonomous:
        shortcut_result = _run_autonomous_shortcut(prompt, memory)
        if shortcut_result is not None:
            agent_text, actions_taken, reasoning_text = shortcut_result
            memory.add_interaction(prompt, agent_text, actions_taken, reasoning=reasoning_text)
            return _clean_assistant_text(agent_text), actions_taken, reasoning_text

    # Base system message
    relevant_context = memory.get_relevant_context(prompt, limit=3)
    relevant_context_text = "\n".join(f"- {item}" for item in relevant_context) or "- No relevant semantic context yet."

    messages = [
        {
            "role": "system",
            "content": (
                "You are AURA, a warm, human-like local PC assistant. "
                "Be concise and natural. Perform exactly one safe step at a time unless explicitly asked for more. "
                "Never execute dangerous/destructive behavior. "
                "Respond in plain text only. Do not use markdown, bullet points, italics, or bold formatting. "
                "When asked who you are, answer as AURA, the local assistant, not as a generic model. "
                "When asked who the user is, treat them as the creator/owner if the conversation context indicates that. "
                "For desktop tasks, think like a computer-use agent: inspect the screen, choose the next action yourself, and use tools directly. "
                "Do not write a fixed plan or repeat the user's wording back as content to type. "
                "If the task is conversational, answer directly and do not call tools. "
                "Always respect workspace confinement to B:\\AgentWorkspace for generated files and caches. "
                f"Conversation summary: {memory.summary}"
            ),
        }
    ]
    
    # Encode current screen
    b64_image = capture_screen_base64()
    
    # Append user request and image
    messages.append({
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": (
                    f"User request: {prompt}\n"
                    f"Relevant semantic memory:\n{relevant_context_text}\n"
                    "Choose the next action yourself. If you need to act, call the right tool directly. If you need to write text, generate the text yourself."
                ),
            },
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_image}"}}
        ]
    })

    print(f"Sending prompt to LM Studio...")

    # For safety, strictly limit max_tokens
    try:
        response = _create_chat_completion(
            messages=messages,
            tools=build_tools(),
            temperature=0.2,
            max_tokens=2000,
            purpose="main",
            with_vision=True,
        )
    except Exception as e:
        print(f"Error connecting to LM Studio: {e}")
        return f"Error: Could not get response from local LLM. Is LM Studio running on port 1234? Details: {e}", [], ""

    response_message = response.choices[0].message
    reasoning_text = _extract_reasoning(response_message)
    
    # Check if tools are requested
    actions_taken = []
    
    if response_message.tool_calls:
        print("Model requested a tool call.")
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = _safe_json_loads(tool_call.function.arguments)
            res = _execute_tool_call(function_name, function_args)
                
            actions_taken.append(res)
            print(f"Action Executed: {res}")
    else:
        plan_results = _maybe_execute_planned_text(response_message.content or "")
        if plan_results:
            actions_taken.extend(plan_results)
            agent_text = _generate_human_fallback(prompt, actions_taken, autonomous=autonomous)
            agent_text = _clean_assistant_text(agent_text)
            if agent_text:
                print(f"Agent says: {agent_text}")
                if not autonomous:
                    speak_tts(agent_text)

            memory.add_interaction(prompt, agent_text, actions_taken, reasoning=reasoning_text or "plan_text_executed")
            return agent_text, actions_taken, reasoning_text or "plan_text_executed"
            
    # Text response
    agent_text = _clean_assistant_text((response_message.content or "").strip())
    if not agent_text:
        agent_text = _generate_human_fallback(prompt, actions_taken, autonomous=autonomous)
    agent_text = _clean_assistant_text(agent_text)

    if agent_text:
        print(f"Agent says: {agent_text}")
        if not autonomous:
            speak_tts(agent_text)
        
    memory.add_interaction(prompt, agent_text, actions_taken, reasoning=reasoning_text)
    return agent_text, actions_taken, reasoning_text