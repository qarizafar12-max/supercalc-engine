<p align="center">
  <img src="assets/banner.png" alt="SuperCalc Banner" width="100%">
</p>

<h1 align="center">
  🧮 SuperCalc — The Ultimate Engineering Calculator
</h1>

<p align="center">
  <strong>A high-performance, feature-rich calculator system built with Python and PyQt6.</strong><br>
  Designed for engineers, programmers, and students who need more than just a grid of buttons.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/PyQt6-6.x-green?style=for-the-badge&logo=qt" />
  <img src="https://img.shields.io/badge/SymPy-Symbolic%20Math-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/License-MIT-purple?style=for-the-badge" />
</p>

---

## 🎯 Project Vision

SuperCalc was engineered to bridge the gap between simple desktop calculators and complex mathematical environments. The project's mission is to provide a unified, high-performance system that combines:
- **Scientific Computing**: Precise symbolic math and advanced physics/engineering constants.
- **Programmer Utilities**: Bitwise logic and multi-base conversions for systems developers.
- **Visual Intelligence**: Real-time graphing and AI-assisted problem solving.
- **Modern UI/UX**: A premium, "dark neon" interface that feels responsive and professional.

## 🚀 Key Modules

SuperCalc is modular by design. Each panel is a self-contained system interacting with a specialized backend engine.

### 🔢 Scientific & Basic
- **Symbolic Computation**: Leverages **SymPy** for exact math (fractions, square roots, pi).
- **Trigonometry**: Full support for degrees/radians with precision handling.
- **History System**: Slide-out panel with persistence and click-to-restore functionality.

### 💻 Programmer Mode
- **Multi-Base Realtime Sync**: View Hex, Dec, Oct, and Bin representations simultaneously.
- **Bitwise Logic**: AND, OR, XOR, NOT, and bit-shifting operations.
- **Word Size Control**: Switch between 8, 16, 32, and 64-bit architectures.

### 📈 Graphing Engine
- **Matplotlib Integration**: Interactive plots embedded directly into the PyQt6 interface.
- **Multi-Function Support**: Plot multiple equations simultaneously with auto-scaling.
- **UI Tools**: Zoom, pan, and save plots directly from the app.

### 💱 Live Converters
- **Currency**: Live exchange rates for 30+ currencies via **ExchangeRate-API**.
- **Unit Conversion**: 10 categories (Length, Weight, Pressure, etc.) using a base-unit factor system.
- **Offline Reliability**: Automated caching system ensures functionality even without internet.

### 🔲 Matrix & AI Solver
- **Linear Algebra**: Matrix operations (Inverse, Determinant, Rank, Eigenvalues) powered by **NumPy**.
- **AI Integration**: A specialized **AI Math Solver** via OpenRouter for complex word problems and scientific explanations.

---

## ⚙️ Engineering Highlights

- **Asynchronous API Handling**: All network operations (Currency API, AI Solver) run in background threads using Python's `threading` module to ensure the UI remains 100% responsive.
- **Intelligent Caching System**: Currency exchange rates are cached locally in JSON format with a time-to-live (TTL) logic to minimize API calls and provide offline functionality.
- **Symbolic Precision Management**: Uses **SymPy** for internal calculations to prevent floating-point errors in scientific mode, only converting to decimal for display.
- **Modular Plugin-Style Architecture**: The UI is built on a `QStackedWidget` system where each panel (Basic, Sci, Matrix, etc.) is a self-contained module, making the project easily extensible.

---

## 🛠️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/SuperCalc.git
   cd SuperCalc
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   - Copy `.env.example` to `.env`.
   - Add your API keys for OpenRouter and APILayer (optional, fallback data is included).

4. **Run the Application**:
   ```bash
   python main.py
   ```

---

## 🎨 UI/UX Features

- **Modern Themes**: Choice of Dark Neon, Purple Galaxy, Ocean Blue, and Light mode.
- **Smooth Animations**: Animated splash screen and fade-in window transitions.
- **Collapsible Sidebar**: Maximize workspace with a modern, icon-based navigation system.
- **Responsive Design**: Fully scalable UI that adapts to various screen resolutions.

---

## 📁 Repository Structure

```text
SuperCalc/
├── main.py              # Application Entry Point & Lifecycle Management
├── .env                 # Secret Management (ignored by git)
├── .gitignore           # Clean Repo Management
├── requirements.txt     # Dependency Definitions
│
├── core/                # Backend Engines (The "Brain")
│   ├── ai_engine.py     # AI Integration Logic
│   ├── converter.py     # Unit & Currency Math
│   ├── math_engine.py   # Symbolic Math Evaluator
│   └── matrix_engine.py # NumPy-based Matrix Operations
│
├── ui/                  # Frontend Components (The "Body")
│   ├── main_window.py   # Shell UI & Sidebar
│   ├── styles.qss       # Global Stylesheet
│   └── panels/          # Specialized UI Modules
│
└── assets/              # Branding & Static Data
```

---

## 🧠 Future Roadmap

- [ ] **LaTeX Rendering**: High-quality math typesetting for the AI solver and scientific outputs.
- [ ] **Plugin SDK**: Allow developers to create custom calculator modules.
- [ ] **Equation OCR**: Solve math problems directly from images or camera feed.
- [ ] **GPU Acceleration**: Move graph rendering to the GPU for ultra-smooth interactive plotting.
- [ ] **Workspace Serialization**: Save and load complex calculation sessions and history.

---

## 📝 License

Distributed under the **MIT License**. See `LICENSE` for more information.

<p align="center">
  Engineered by <strong>Mr. MIZ</strong><br>
  Python Developer • Systems Engineer • AI Enthusiast
</p>
