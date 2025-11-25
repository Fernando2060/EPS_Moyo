# SIINCO Automation Bot 🤖

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A Python-based RPA (Robotic Process Automation) tool that automates data retrieval from the legacy SIINCO system. It simulates human interaction (keyboard/mouse) to query meter data and delivers detailed reports + screenshots directly to Telegram.

> **Note**: This project was developed to automate field operations data retrieval, significantly reducing manual lookup time.

## 🚀 Features

- **Automated Querying**: Simulates keyboard/mouse input to query the desktop application.
- **Data Extraction**: Scrapes text fields from the UI using clipboard manipulation.
- **Visual Proof**: Captures screenshots of the system details for verification.
- **Telegram Integration**: Sends formatted text reports and images to a Telegram chat.
- **Error Handling**: Detects "Not Found" popups and system lags.

## 🛠️ Prerequisites

- Windows OS (Required for the specific desktop application).
- Python 3.8 or higher.
- Access to the SIINCO desktop application.
- A Telegram Bot Token (from @BotFather).

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/siinco-automation-bot.git
   cd siinco-automation-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configuration**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Open `.env` and paste your Telegram Bot Token.

## ⚙️ Calibration (Important!)

Since this bot uses screen coordinates (`pyautogui`), you **must** calibrate it for your screen resolution and window position.

1. Open `config.py`.
2. Update the following coordinates:
   - `COORD_BOTON_VOLVER`: (X, Y) of the "Back" button.
   - `COORD_CAMPO_CONSULTA`: (X, Y) of the "Meter Number" input field.
3. *Tip*: You can find coordinates using a simple python script:
   ```python
   import pyautogui, time
   time.sleep(3)
   print(pyautogui.position())
   ```

## ▶️ Usage

1. Open the SIINCO application and navigate to the **Custom Search** window.
2. Click inside the **Meter Number** field to ensure focus.
3. Run the bot:
   ```bash
   python siinco_bot.py
   ```
4. Open your Telegram bot and send the meter number (e.g., `123456`).
5. **HANDS OFF!** 🛑 Do not touch the mouse or keyboard while the bot is working.

## ⚠️ Disclaimer

This software is for educational and portfolio purposes. It interacts with a third-party application via GUI simulation. Use responsibly and ensure you have permission to automate interactions with the target system.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
