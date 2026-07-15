let currentSessionId = null;
let sessionIds = [];
let isSending = false;
let autoPollTimer = null;
let lastAutoIteration = -1;
let liveWatchEnabled = true;
let lastSeenInteractionFingerprint = "";
let lastThinkingText = "";

const elements = {
    sessionList: document.getElementById("session-list"),
    chatWindow: document.getElementById("chat-window"),
    promptInput: document.getElementById("prompt-input"),
    typingIndicator: document.getElementById("typing-indicator"),
    loadingStatus: document.getElementById("loading-status"),
    chatTitle: document.getElementById("chat-title"),
    chatSubtitle: document.getElementById("chat-subtitle"),
    modeChip: document.getElementById("mode-chip"),
    connectionChip: document.getElementById("connection-chip"),
    liveScreen: document.getElementById("live-screen"),
    actionTarget: document.getElementById("action-target"),
    thinkingWindow: document.getElementById("thinking-window"),
    watchStatus: document.getElementById("watch-status"),
    lastAction: document.getElementById("last-action"),
    toggleWatchBtn: document.getElementById("toggle-watch-btn"),
};

async function api(path, options = {}) {
    const response = await fetch(path, options);
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
        throw new Error(payload.error || `Request failed: ${response.status}`);
    }
    return payload;
}

function showTyping(text) {
    elements.loadingStatus.textContent = text;
    elements.typingIndicator.classList.remove("hidden");
}

function hideTyping() {
    elements.typingIndicator.classList.add("hidden");
}

function setThinking(text) {
    const clean = (text || "").trim();
    const nextValue = clean || "No reasoning captured yet.";
    if (nextValue === lastThinkingText) {
        return;
    }

    lastThinkingText = nextValue;
    elements.thinkingWindow.textContent = nextValue;
}

function buildActionPills(actions) {
    if (!actions || !actions.length) {
        return null;
    }

    const row = document.createElement("div");
    row.className = "actions-row";

    actions.forEach((action) => {
        const pill = document.createElement("span");
        pill.className = "action-pill";
        pill.textContent = action;
        row.appendChild(pill);
    });

    return row;
}

function appendMessage(role, text, actions = [], reasoning = "") {
    if (!text && (!actions || actions.length === 0)) {
        return;
    }

    const wrapper = document.createElement("article");
    wrapper.className = `message ${role}`;

    const head = document.createElement("div");
    head.className = "message-head";

    const author = document.createElement("span");
    author.textContent = role === "user" ? "You" : "AURA";

    const time = document.createElement("span");
    time.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

    head.appendChild(author);
    head.appendChild(time);
    wrapper.appendChild(head);

    const body = document.createElement("div");
    body.textContent = text || "Action completed.";
    wrapper.appendChild(body);

    const pills = buildActionPills(actions);
    if (pills) {
        wrapper.appendChild(pills);
    }

    elements.chatWindow.appendChild(wrapper);
    elements.chatWindow.scrollTop = elements.chatWindow.scrollHeight;

    if (reasoning) {
        setThinking(reasoning);
    }
}

function isActionRequest(text) {
    const value = (text || "").toLowerCase();
    return [
        "open ",
        "launch ",
        "start ",
        "click ",
        "type ",
        "press ",
        "search ",
        "find ",
        "write ",
        "go to ",
        "navigate ",
        "make ",
        "create ",
        "save ",
    ].some((prefix) => value.startsWith(prefix)) || value.includes(" and ");
}

function renderSessionButtons() {
    elements.sessionList.innerHTML = "";

    sessionIds.forEach((sid) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `session-item ${sid === currentSessionId ? "active" : ""}`;
        btn.textContent = `Session ${sid}`;
        btn.addEventListener("click", () => selectSession(sid));
        elements.sessionList.appendChild(btn);
    });
}

async function loadSessions() {
    const data = await api("/api/sessions");
    sessionIds = data.sessions || [];

    if (!sessionIds.length) {
        await createSession();
        return;
    }

    if (!currentSessionId || !sessionIds.includes(currentSessionId)) {
        currentSessionId = sessionIds[0];
    }

    renderSessionButtons();
    await loadHistory();
}

async function createSession() {
    const data = await api("/api/sessions", { method: "POST" });
    currentSessionId = data.session_id;
    await loadSessions();
}

async function selectSession(sessionId) {
    currentSessionId = sessionId;
    renderSessionButtons();
    await loadHistory();
    await refreshScreen();
}

async function loadHistory() {
    if (!currentSessionId) {
        return;
    }

    const data = await api(`/api/chat/history?session_id=${encodeURIComponent(currentSessionId)}`);
    const history = data.history || [];

    elements.chatTitle.textContent = `Session ${currentSessionId}`;
    elements.chatSubtitle.textContent = history.length ? `${history.length} saved turns` : "Fresh session ready";

    elements.chatWindow.innerHTML = "";
    history.forEach((item) => {
        appendMessage("user", item.user || "");
        appendMessage("agent", item.agent || "", item.action || [], item.reasoning || "");
    });
}

async function refreshScreen() {
    try {
        const data = await api("/api/screenshot");
        if (data.image) {
            elements.liveScreen.src = data.image;
        }
    } catch (_) {
        // Ignore intermittent screenshot refresh errors.
    }
}

function parseActionCoordinates(actions = []) {
    const regex = /at\s+(\d+)\s*,\s*(\d+)/i;
    for (const action of actions) {
        const match = String(action || "").match(regex);
        if (match) {
            return { x: Number(match[1]), y: Number(match[2]), text: String(action) };
        }
    }
    return null;
}

function placeActionMarker(screenPoint) {
    if (!screenPoint || !elements.liveScreen.naturalWidth || !elements.liveScreen.naturalHeight) {
        elements.actionTarget.classList.add("hidden");
        return;
    }

    const displayWidth = elements.liveScreen.clientWidth;
    const displayHeight = elements.liveScreen.clientHeight;
    const scaleX = displayWidth / elements.liveScreen.naturalWidth;
    const scaleY = displayHeight / elements.liveScreen.naturalHeight;

    const left = screenPoint.x * scaleX;
    const top = screenPoint.y * scaleY;

    elements.actionTarget.style.left = `${left}px`;
    elements.actionTarget.style.top = `${top}px`;
    elements.actionTarget.classList.remove("hidden");
}

async function pollLiveWatch() {
    if (!currentSessionId || !liveWatchEnabled) {
        return;
    }

    try {
        const watch = await api(`/api/watch?session_id=${encodeURIComponent(currentSessionId)}&include_image=1`);
        if (watch.image) {
            elements.liveScreen.src = watch.image;
        }

        const auto = watch.auto || {};
        elements.autoStatus.textContent = `Status: ${auto.running ? "Running" : "Idle"}`;
        elements.autoIterations.textContent = `Iterations: ${auto.iterations || 0}`;
        elements.watchStatus.textContent = `Watch: Live (${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })})`;

        if (auto.running) {
            elements.modeChip.textContent = "Auto";
            elements.modeChip.className = "chip auto";
        } else {
            elements.modeChip.textContent = "Manual";
            elements.modeChip.className = "chip idle";
        }

        if (auto.last_error) {
            elements.connectionChip.textContent = "Issue";
            elements.connectionChip.className = "chip idle";
        } else {
            elements.connectionChip.textContent = "Connected";
            elements.connectionChip.className = "chip ok";
        }

        const latest = watch.latest_interaction || null;
        if (latest) {
            const fingerprint = `${latest.user || ""}|${latest.agent || ""}|${(latest.action || []).join("|")}`;
            if (fingerprint !== lastSeenInteractionFingerprint) {
                lastSeenInteractionFingerprint = fingerprint;
                await loadHistory();
            }

            const coords = parseActionCoordinates(latest.action || []);
            placeActionMarker(coords);
            elements.lastAction.textContent = `Last action: ${coords ? coords.text : ((latest.action || [])[0] || "none")}`;

        }
    } catch (_) {
        elements.watchStatus.textContent = "Watch: paused due to temporary API issue";
    }
}

async function sendMessage() {
    if (isSending) {
        return;
    }

    const prompt = (elements.promptInput.value || "").trim();
    if (!prompt) {
        return;
    }

    if (!currentSessionId) {
        await createSession();
    }

    isSending = true;

    // Disable inputs while sending
    elements.promptInput.disabled = true;
    const sendBtn = document.getElementById("send-btn");
    if (sendBtn) sendBtn.disabled = true;
    const micBtn = document.getElementById("mic-btn");
    if (micBtn) micBtn.disabled = true;

    appendMessage("user", prompt);
    elements.promptInput.value = "";

    showTyping(isActionRequest(prompt) ? "AURA is acting on the screen..." : "AURA is answering...");

    try {
        const payload = await api("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt, session_id: currentSessionId }),
        });

        appendMessage("agent", payload.response || "", payload.actions || [], payload.reasoning || "");
        elements.connectionChip.textContent = "Connected";
        elements.connectionChip.className = "chip ok";
    } catch (error) {
        appendMessage("agent", `I hit an error: ${error.message}`);
        elements.connectionChip.textContent = "Issue";
        elements.connectionChip.className = "chip idle";
    } finally {
        hideTyping();
        isSending = false;

        // Re-enable inputs
        elements.promptInput.disabled = false;
        if (sendBtn) sendBtn.disabled = false;
        if (micBtn) micBtn.disabled = false;

        // Restore focus to input for continuous flow
        elements.promptInput.focus();

        await refreshScreen();
    }
}

async function listenFromMic() {
    const micBtn = document.getElementById("mic-btn");
    micBtn.disabled = true;
    micBtn.textContent = "Listening...";

    try {
        const data = await api("/api/listen");
        if (data.text) {
            elements.promptInput.value = data.text;
            elements.promptInput.focus();
        }
    } catch (error) {
        appendMessage("agent", `Mic error: ${error.message}`);
    } finally {
        micBtn.disabled = false;
        micBtn.textContent = "Mic";
    }
}

async function startAutoMode() {
    appendMessage("agent", "Autonomous controls were removed from the main UI. Use a direct task request in chat, and I will act on it.");
}

async function stopAutoMode() {
    appendMessage("agent", "Autonomous controls were removed from the main UI.");
}

async function triggerKillSwitch() {
    appendMessage("agent", "Autonomous controls were removed from the main UI.");
}

async function pollAutoStatus() {
    try {
        const status = await api("/api/auto/status");

        if (status.running) {
            elements.modeChip.textContent = "Auto";
            elements.modeChip.className = "chip auto";
        } else if (elements.modeChip.textContent !== "Manual") {
            elements.modeChip.textContent = "Manual";
            elements.modeChip.className = "chip idle";
        }

        if (status.last_error) {
            elements.connectionChip.textContent = "Issue";
            elements.connectionChip.className = "chip idle";
        }

        if (status.running && status.iterations !== lastAutoIteration) {
            lastAutoIteration = status.iterations;
            if (status.session_id === currentSessionId) {
                await loadHistory();
                await refreshScreen();
            }
        }
    } catch (_) {
        // Polling errors are non-fatal.
    }
}

function toggleWatch() {
    liveWatchEnabled = !liveWatchEnabled;
    elements.toggleWatchBtn.textContent = liveWatchEnabled ? "Pause Watch" : "Resume Watch";
    elements.watchStatus.textContent = liveWatchEnabled ? "Watch: Live" : "Watch: Paused";
    if (!liveWatchEnabled) {
        elements.actionTarget.classList.add("hidden");
    }
}

function bindEvents() {
    document.getElementById("send-btn").addEventListener("click", () => {
        sendMessage();
    });
    document.getElementById("mic-btn").addEventListener("click", () => {
        listenFromMic();
    });
    document.getElementById("new-session-btn").addEventListener("click", () => {
        createSession();
    });
    document.getElementById("refresh-screen-btn").addEventListener("click", () => {
        refreshScreen();
    });
    document.getElementById("toggle-watch-btn").addEventListener("click", () => {
        toggleWatch();
    });
    const clearThinkingBtn = document.getElementById("clear-thinking-btn");
    if (clearThinkingBtn) {
        clearThinkingBtn.addEventListener("click", () => {
            setThinking("");
        });
    }

    elements.promptInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });
}

async function init() {
    bindEvents();
    await loadSessions();
    await refreshScreen();

    autoPollTimer = window.setInterval(() => {
        pollAutoStatus();
        pollLiveWatch();
    }, 1200);
}

init();
