<div align="center">

# 🤖 EmoBot — Multimodal Emotion-Aware Conversational Digital Twin

**Real-time affective computing system bridging facial expressions, vocal prosody, persistent vector memory, Grad-CAM explainability, and ROS2-driven Unreal Engine 5 MetaHumans.**

[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-6.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-2.0-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-CNN%20%2B%20Grad--CAM-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Google Gemini](https://img.shields.io/badge/LLM-Gemini%20%7C%20Grok-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![ChromaDB](https://img.shields.io/badge/Memory-ChromaDB%20Vector%20Store-FF6F00?style=for-the-badge)](https://www.trychroma.com/)
[![ROS2 Humble](https://img.shields.io/badge/ROS2-Humble-22314E?style=for-the-badge&logo=ros&logoColor=white)](https://docs.ros.org/en/humble/)
[![Unreal Engine 5](https://img.shields.io/badge/Unreal%20Engine-5%20MetaHuman-0E1128?style=for-the-badge&logo=unrealengine&logoColor=white)](https://www.unrealengine.com/)

[Architecture](#-system-architecture) •
[Key Capabilities](#-key-capabilities) •
[Tech Stack](#-tech-stack) •
[API Reference](#-api-reference) •
[Quick Start](#-installation--setup) •
[Running EmoBot](#-running-the-system) •
[Unreal Engine 5](#-unreal-engine-5-digital-twin)

</div>

---

## 🎯 Overview

Standard conversational agents process text in isolation—blind to **how** a user looks, **how** their voice trembles, or **what** they shared days ago. **EmoBot** closes the affective loop by fusing computer vision, speech acoustics, semantic vector memory, and robotics middleware into a living 3D digital twin.

When you smile, frown, or speak with emotion in front of your webcam, EmoBot:
1. **Perceives** facial expressions (FER + MTCNN + custom PyTorch CNN) and vocal tone (RAVDESS 1D-CNN on 40 MFCCs).
2. **Fuses** both modalities using confidence-weighted vision-prioritized fusion (~70:30 face-to-voice ratio).
3. **Remembers & Reasons** using ChromaDB long-term vector memory, K-Means topic clustering, and Google Gemini (with xAI Grok fallback) tailored to your current emotional state.
4. **Explains** its visual predictions on demand with **Grad-CAM** spatial activation heatmaps.
5. **Embodies** the interaction over **ROS2 Humble** (`WSL2`) into **Unreal Engine 5 (`BP_Natalia`)**—driving MetaHuman facial morph targets, 10 lip-sync visemes, procedural breathing/head poses, mood lighting, and **ConvAI** voice responses.

---

## 🏗 System Architecture

```mermaid
flowchart LR
    subgraph Browser["🌐 Web Client (React 19 + Vite · :5173)"]
        CAM["Webcam + Mic<br/>(FER Frames & WebM Audio)"]
        UI["Premium Dashboard & Studio<br/>(Chat, Analytics, 3D Scene, TTS)"]
    end

    subgraph Backend["⚡ Orchestration Backend (FastAPI · Windows · :8001)"]
        VISION["Vision Pipeline<br/>FER + MTCNN + FERCustomCNN<br/>+ Grad-CAM"]
        VOICE["Voice Pipeline<br/>Librosa 40-MFCC +<br/>RAVDESS 1D-CNN"]
        FUSION["Multimodal Fusion<br/>(2.333x Face Weight Bias)"]
        LLM["ChatEngine<br/>(Gemini / xAI Grok + Prosody)"]
        MEM["ChromaDB + SQLite<br/>(all-MiniLM-L6-v2 + K-Means)"]
        ROSPUB["ROS2 Dispatcher<br/>(Neutral Filter + 20s Cooldown)"]
    end

    subgraph WSL["🐧 ROS2 Bridge (WSL2 Ubuntu 22.04 · :8000)"]
        ROS2["ROS2 Humble Node<br/>/emotion · /speech · /viseme · /joint_states"]
        STATE["Bridge State Engine (v3.1)<br/>Morphs · Body Pose · Lighting · Visemes"]
        JSON["Shared JSON Writer<br/>/mnt/d/Unreal_Projects/Final_V2/input.json"]
    end

    subgraph UE5["🎮 Unreal Engine 5 (Windows)"]
        METAHUMAN["BP_Natalia (MetaHuman)<br/>0.5s VaRest Poller → ConvAI Lip-Sync & Anim"]
    end

    CAM -->|Base64 JPEG / Audio| VISION & VOICE
    VISION & VOICE --> FUSION
    FUSION --> UI
    UI <-->|JWT Auth + Chat| LLM
    LLM <--> MEM
    VISION -->|Non-neutral emotion| ROSPUB
    LLM -->|Background sync| STATE
    ROSPUB -->|wsl ros2 topic pub /speech| ROS2
    ROS2 --> STATE --> JSON -->|Polled every 0.5s| METAHUMAN
```

### 🔄 Real-Time Affective Loop

1. **Capture & Analyze** — The React UI streams webcam frames to `/api/detect/face` and browser audio (`webm`/`wav`/`ogg`) to `/api/detect/voice`.
2. **Smooth & Fuse** — `FaceEmotionDetector` applies sensitivity multipliers (`angry` `1.5×`, `surprise` `1.5×`, `disgust` `1.3×`, `fear` `1.2×`) with a 2-frame rolling smoother. `fuse_emotions()` combines face and voice predictions with a `2.333×` face-confidence multiplier.
3. **Cooldown & ROS2 Dispatch** — Non-neutral detections trigger `publish_emotion_to_ros()` in a background task, enforcing a **20-second cooldown** to prevent topic flooding before invoking ROS2 inside WSL2.
4. **Digital Twin Synchronization** — `bridge.py` consumes `/speech`, `/emotion`, `/viseme`, and `/joint_states`, updates live MetaHuman facial blend shapes, body rotations, environment lighting, and writes `input.json` for Unreal Engine's **VaRest + ConvAI** pipeline.

---

## ✨ Key Capabilities

| Pillar | Implementation Highlights |
|---|---|
| 👁 **Facial Emotion Recognition** | Hybrid detector combining **MTCNN** face localization, **FER**, **DeepFace** (with 10s timeout guard), and a custom 3-block PyTorch CNN (`FERCustomCNN`, `48×48` grayscale, 7 classes). |
| 🎙 **Voice Emotion Recognition** | PyTorch 1D-CNN (`AudioEmotionCNN`) trained on **RAVDESS** (`74.72%` train accuracy across 50 epochs) extracting 40 MFCCs at `22,050 Hz` with real softmax confidences and top-3 predictions. |
| 🔀 **Multimodal Emotion Fusion** | Adaptive weighted fusion (`2.333×` vision multiplier) mapping fused states to coordinated animation, speed, and hex color profiles. |
| 🔍 **Grad-CAM Explainability** | `POST /api/explain_emotion` hooks gradients on the final conv block of `FERCustomCNN` to generate a base64 JPEG heatmap overlay highlighting salient facial regions. |
| 🧠 **Empathetic LLM & Prosody** | **Google Gemini** (`gemini-1.5-flash` default) with **xAI Grok** (`grok-beta`) fallback, markdown sanitization for clean speech synthesis, and emotion-modulated `rate`/`pitch` voice settings. |
| 🕸 **Vector Memory & 3D Context Graph** | **ChromaDB** + `all-MiniLM-L6-v2` embeddings (up to 100 memories/user) clustered with **K-Means (`K=4`)** and cosine similarity (`≥ 0.30`) into a typed 3D graph (`user`, `memory`, `emotion`, `topic`). |
| 🤖 **MetaHuman & ROS2 Bridge** | Controls `25+` MetaHuman `CTRL_expressions_*` blend shapes, `10` lip-sync visemes, `5` skeletal pitch/yaw/roll pose targets, procedural `30 Hz` breathing/head-bob motion, and dynamic scene lighting. |
| 🎨 **Multi-View React Workspace** | JWT-authenticated **Premium Dashboard** (live webcam feed, chat, analytics, memory timeline, 3D robot preview, dual-speaker subtitles) plus a **Studio** HUD route (`/studio`). |

---

## 📊 Deep Dive: Emotion Mappings & Model Specs

<details>
<summary><b>🎭 Emotion-to-Behavior, Pose, and Lighting Matrix</b> (click to expand)</summary>

| Emotion | ROS Behavior (`fusion.py`) | MetaHuman Body Pose (`bridge.py`) | Environment Lighting (`R, G, B · Intensity · Fog`) | Voice Prosody (`ChatEngine`) |
|---|---|---|---|---|
| `happy` | `dance` (`1.2×`, `#ffd700`) | Upright confident (`head_pitch: -8°`, `roll: 4°`) | Warm gold (`1.00, 0.85, 0.20 · 2.5 · 0.0`) | `rate: 1.1`, `pitch: 1.2` |
| `sad` | `head_down` (`0.7×`, `#4169e1`) | Slumped (`head_pitch: 18°`, `spine: 10°`) | Cool blue (`0.20, 0.35, 0.90 · 0.7 · 0.3`) | `rate: 0.8`, `pitch: 0.9` |
| `angry` | `stomp` (`1.5×`, `#ff4444`) | Forward lean (`head_pitch: 8°`, `spine: -6°`) | Crimson (`0.95, 0.10, 0.05 · 3.0 · 0.0`) | `rate: 1.2`, `pitch: 0.8` |
| `fear` / `fearful` | `cower` (`0.9×`, `#9400d3`) | Cowering (`head_yaw: -15°`, `roll: -8°`) | Deep violet (`0.35, 0.15, 0.55 · 0.8 · 0.4`) | `rate: 0.8`, `pitch: 0.9` |
| `surprise` / `surprised` | `jump_back` (`1.3×`, `#ff8c00`) | Recoiled (`head_pitch: -12°`, `neck: -6°`) | Electric purple (`0.80, 0.30, 0.95 · 2.2 · 0.0`) | `rate: 1.0`, `pitch: 1.0` |
| `calm` | `idle_breath` (`1.0×`, `#00ced1`) | Relaxed (`head_yaw: 2°`, `roll: 2°`) | Teal (`0.40, 0.80, 0.70 · 1.2 · 0.1`) | `rate: 1.0`, `pitch: 1.0` |
| `disgust` | `turn_away` (`0.8×`, `#556b2f`) | — | — | `rate: 1.0`, `pitch: 1.0` |
| `neutral` | `idle_breath` (`1.0×`, `#ffffff`) | Default upright (`0°` across axes) | Soft white (`0.90, 0.90, 0.90 · 1.5 · 0.0`) | `rate: 1.0`, `pitch: 1.0` |

</details>

<details>
<summary><b>🧠 Neural Architectures & Training Details</b> (click to expand)</summary>

- **Vision CNN (`backend/emotion_detection/fer_cnn.py`)**:
  - Input: `(B, 1, 48, 48)` normalized grayscale face crops.
  - Backbone: 3 `FERBlock` stages (`32 → 64 → 128` channels), each containing `2 × (Conv2d(3×3) + BatchNorm2d + ReLU)` followed by `MaxPool2d(2)` and `Dropout2d(0.25)`.
  - Classifier: `Flatten → Linear(1024) → BatchNorm1d → ReLU → Dropout(0.5) → Linear(7)`.
- **Voice 1D-CNN (`backend/emotion_detection/voice_emotion.py` & `backend/training/train_ravdess.py`)**:
  - Input: `40` MFCC coefficients extracted from mono audio resampled to `22,050 Hz`.
  - Architecture: `Conv1d(1 → 64, k=3) → ReLU → MaxPool1d(2) → Linear(1280 → 128) → ReLU → Linear(128 → 8)`.
  - Trained on **RAVDESS** (`Audio_Speech_Actors_01-24`) for 50 epochs reaching `74.72%` training accuracy (`backend/voice_model.pth`).

</details>

---

## 🛠 Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript 6, Vite 8, Zustand, React Router v7, Framer Motion, `react-webcam`, Lucide Icons, Web Speech API |
| **Backend API** | FastAPI, Uvicorn, Pydantic, SQLAlchemy (SQLite), JWT (`python-jose`, `passlib[bcrypt]`) |
| **AI / ML** | PyTorch, `fer`, `deepface`, `mediapipe`, OpenCV, Librosa, SoundFile, Scikit-Learn (`KMeans`), SentenceTransformers (`all-MiniLM-L6-v2`) |
| **LLM & Memory** | Google Gemini (`google-genai`), xAI Grok (`openai` SDK), LangChain, ChromaDB |
| **Robotics & 3D** | ROS2 Humble (`rclpy`, `std_msgs`, `sensor_msgs`), WSL2 (Ubuntu 22.04), Unreal Engine 5, MetaHuman, ConvAI, VaRest |

---

## 📡 API Reference

Interactive Swagger documentation is automatically served at `http://localhost:8001/docs` (Backend) and `http://localhost:8000/docs` (Bridge).

<details>
<summary><b>⚡ Backend Endpoints (<code>:8001</code>) & ROS2 Bridge Endpoints (<code>:8000</code>)</b> (click to expand)</summary>

### Backend Server (`http://localhost:8001`)

| Domain | Method & Route | Description |
|---|---|---|
| **Health** | `GET /` · `GET /api/health` | Service status and version (`2.0.0`) |
| **Auth** | `POST /api/auth/signup` · `POST /api/auth/login` · `GET /api/auth/profile` | User registration, JWT bearer token issuance & profile lookup |
| **Vision** | `POST /api/detect/face` | Classify facial emotion from base64 image + trigger ROS2 speech on non-neutral emotions |
| **Voice** | `POST /api/detect/voice` | Classify vocal emotion from base64 `webm`/`wav`/`ogg` audio (returns top-3 predictions) |
| **Fusion** | `POST /api/fuse` · `GET /api/m2/fuse` | Combine face & voice emotions with `2.333×` face weighting + ROS behavior metadata |
| **Explainability** | `POST /api/explain_emotion` | Generate Grad-CAM heatmap overlay (`heatmap_base64`) from `FERCustomCNN` |
| **Chat** | `POST /api/chat` · `GET /api/chat/welcome` | Emotion-aware Gemini/Grok reply + background ChromaDB & Bridge sync |
| **ConvAI** | `POST /api/convai/chat` | Unauthenticated endpoint dedicated to Unreal Engine / ConvAI simulation |
| **Memory** | `GET /api/memory/recent` · `POST /api/memory/store` · `GET /api/memory/count` | Query, persist, and count ChromaDB semantic memories |
| **Context Graph** | `GET /api/context/graph` | Return K-Means clustered 3D node/edge graph (`user`, `memory`, `emotion`, `topic`) |
| **Analytics & TTS** | `GET /api/user/stats` · `GET /api/m2/tts` | User emotion breakdown stats and Web Speech API prosody configs |
| **Bridge Relay** | `POST /api/bridge/speech_state` | Notify the WSL bridge of speaking state |

### ROS2 Bridge (`http://localhost:8000`)

| Method & Route | Description |
|---|---|
| `GET /state` | Full synchronized state (`emotion`, `face_morphs`, `body_pose`, `movement`, `environment`, `speech`) |
| `GET /face` | Active MetaHuman `CTRL_expressions_*` morph targets merged with speech visemes |
| `GET /body` · `GET /movement` | Base emotional pose combined with live procedural breathing/bob/sway offsets |
| `GET /environment` · `GET /speech` | Current mood lighting (`r, g, b, intensity, fog`) and speech/viseme state |
| `POST /emotion/{type}?intensity=1.0` | Manual emotion override for testing morphs, poses, and lighting |
| `POST /speech/start?text=...` · `POST /speech/stop` | Trigger Unreal `input.json` speech write or reset visemes to `rest` |

</details>

---

## 📂 Project Structure

```text
Emotion-Aware-bot/
├── backend/                          # FastAPI backend server (:8001)
│   ├── api/
│   │   ├── routes_emotion.py         # Face, voice & multimodal fusion endpoints
│   │   ├── routes_chat.py            # Conversational AI + background memory/bridge sync
│   │   ├── routes_convai.py          # Standalone Unreal Engine / ConvAI chat endpoint
│   │   ├── routes_bridge.py          # Speech-state relay to WSL bridge
│   │   ├── context_graph.py          # K-Means 3D semantic memory graph builder
│   │   ├── explainability.py         # Grad-CAM heatmap generator for FERCustomCNN
│   │   ├── memory.py                 # ChromaDB memory CRUD routes
│   │   ├── m2_tasks.py               # TTS prosody config & user analytics
│   │   └── ros_publisher.py          # WSL ROS2 /speech publisher (20s cooldown)
│   ├── auth/                         # JWT handler, bcrypt hashing, auth routes
│   ├── database/                     # SQLAlchemy engine & User/Session/Interaction/Memory models
│   ├── emotion_detection/
│   │   ├── face_emotion.py           # FER + MTCNN + FERCustomCNN + DeepFace detector
│   │   ├── voice_emotion.py          # RAVDESS 1D-CNN MFCC audio emotion classifier
│   │   ├── fer_cnn.py                # 3-block PyTorch CNN architecture
│   │   └── fusion.py                 # Vision-biased multimodal emotion fusion
│   ├── llm/                          # ChatEngine (Gemini / xAI Grok) & prompt templates
│   ├── memory/                       # ChromaDB MemoryStore & ConversationManager
│   ├── training/                     # RAVDESS training script & 50-epoch training log
│   ├── voice_model.pth               # Pretrained RAVDESS 1D-CNN weights
│   ├── main.py                       # FastAPI entrypoint
│   └── requirements.txt              # Python dependencies
│
├── frontend/                         # React 19 + TypeScript + Vite UI (:5173)
│   ├── src/
│   │   ├── components/               # EmotionCamera, ChatPanel, AnalyticsDashboard,
│   │   │                             # MemoryTimeline, RobotScene3D, SubtitleOverlay
│   │   ├── pages/                    # Login, Signup, PremiumDashboard, Studio, Profile
│   │   ├── hooks/                    # useSpeech (Web Speech API + voice recording)
│   │   ├── store/                    # Zustand auth store
│   │   └── config.ts                 # API base URL configuration (http://localhost:8001)
│   └── package.json
│
├── unreal/                           # Unreal Engine 5 digital twin setup & Blueprints
│   ├── blueprints/
│   │   └── json_watcher_nodes.txt    # Copy-pasteable Event Graph for BP_Natalia
│   └── README.md                     # Plugin list, MetaHuman setup & VaRest polling guide
│
├── bridge.py                         # WSL2 ROS2 subscriber + FastAPI bridge (:8000) -> input.json
└── README.md
```

---

## 🔌 Port Configuration

| Service | Runtime Environment | Port | Role |
|---|---|---|---|
| **Frontend UI** | Windows (Vite / React) | `5173` | Webcam capture, voice recording, chat, analytics & Studio HUD |
| **Backend API** | Windows (FastAPI / Uvicorn) | `8001` | ML inference, Grad-CAM, ChromaDB, Gemini/Grok LLM, ROS2 dispatch |
| **ROS2 Bridge** | WSL2 Ubuntu 22.04 (`bridge.py`) | `8000` | ROS2 subscriber (`/speech`, `/emotion`, `/viseme`, `/joint_states`) & `input.json` writer |

---

## 🛠️ Installation & Setup

### Prerequisites

- **OS**: Windows 10 / 11 with **WSL2 (`Ubuntu-22.04`)**
- **ROS2**: **ROS2 Humble** installed inside the `Ubuntu-22.04` WSL distribution
- **Python**: Python 3.10–3.13 (Windows host + Python 3 inside WSL)
- **Node.js**: v18+ (for React 19 + Vite 8 frontend)
- **FFmpeg**: Installed on Windows `PATH` (`winget install ffmpeg`) — required by `librosa` to decode browser `audio/webm` recordings
- **Unreal Engine 5** (v5.3+ recommended) with **ConvAI**, **VaRest / JSON Blueprint Utilities**, and **Live Link** plugins

### 1. Backend Setup (Windows)

```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install tf-keras
```

Create `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
LLM_MODEL=gemini-1.5-flash
XAI_API_KEY=optional_xai_grok_key
BRIDGE_URL=http://172.21.205.94:8000/state
```

> **Note:** Update `BRIDGE_URL` with your WSL2 IP (`wsl hostname -I`) if it changes across reboots. `ChatEngine` uses Gemini by default, falls back to xAI Grok if configured, and gracefully degrades to empathetic static responses if no API key is present.

### 2. Frontend Setup (Windows)

```cmd
cd frontend
npm install
```

### 3. ROS2 Bridge Setup (WSL2 Ubuntu 22.04)

```bash
wsl -d Ubuntu-22.04
pip3 install fastapi uvicorn
```

Verify the shared Unreal JSON output path inside [bridge.py](bridge.py) (`UNREAL_JSON_PATH = "/mnt/d/Unreal_Projects/Final_V2/input.json"`) matches your Windows Unreal project directory.

---

## 🚀 Running the System

Launch the services **in order** for full end-to-end execution:

### 1. Start the ROS2 Bridge (WSL2 Terminal)

```bash
wsl -d Ubuntu-22.04
source /opt/ros/humble/setup.bash
python3 bridge.py
```

### 2. Start the FastAPI Backend (Windows Terminal)

```cmd
cd backend
.venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### 3. Start the React Frontend (Windows Terminal)

```cmd
cd frontend
npm run dev
```

Open **`http://localhost:5173`** in your browser, sign up or log in, and grant **camera & microphone permissions**.

### 4. Launch Unreal Engine 5 (`BP_Natalia`)

1. Open your Unreal Engine 5 project containing MetaHuman **`BP_Natalia`**.
2. Confirm the Event Graph polls `D:/Unreal_Projects/Final_V2/input.json` every `0.5s` via **VaRest** and routes changes to **`BP_ConvaiChatbotComponent`**.
3. Press **Play** in the Unreal Editor.

---

## 🎮 Unreal Engine 5 Digital Twin

Because MetaHuman binary assets exceed 1.5 GB, this repository versions the **Blueprint logic and integration guide** rather than heavy uasset binaries:

- 📖 Detailed plugin & Event Graph walkthrough: [unreal/README.md](unreal/README.md)
- 📋 Copy-pasteable `BP_Natalia` JSON watcher nodes: [unreal/blueprints/json_watcher_nodes.txt](unreal/blueprints/json_watcher_nodes.txt)
- 📖 Backend module notes: [backend/README.md](backend/README.md)

---

## 🧪 Smoke Testing & Verification

Once the services are running, you can verify each stage independently:

```bash
# 1. Check Backend health & Swagger UI
curl http://localhost:8001/api/health

# 2. Check ROS2 Bridge state
curl http://localhost:8000/state

# 3. Manually trigger an emotion & speech event on the Bridge
curl -X POST "http://localhost:8000/emotion/happy?intensity=0.9"
curl -X POST "http://localhost:8000/speech/start?text=speaking:Hello!%20I%20am%20so%20happy%20to%20see%20you!"
```

In live operation, smiling or frowning into the React webcam triggers a background `ros2 topic pub -1 /speech` command inside WSL2 (throttled by a 20s cooldown), which `bridge.py` writes to `input.json`, causing **Natalia** in Unreal Engine 5 to speak and animate in real time.
