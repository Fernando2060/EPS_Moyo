import logging
import time
import asyncio
import threading
import io
import os
import sys

import pyautogui
import pyperclip
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from dotenv import load_dotenv

import config

# Load environment variables
load_dotenv()

# Configure Logging
logging.basicConfig(
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("siinco_bot.log")
    ]
)
logger = logging.getLogger(__name__)

# Validate Token
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == "your_telegram_bot_token_here":
    logger.error("TELEGRAM_TOKEN is not set in .env file.")
    sys.exit("Error: TELEGRAM_TOKEN not found. Please check your .env file.")


def select_and_copy() -> str:
    """
    Selects all text in the focused control (Ctrl+A) and copies it to clipboard.
    Returns the copied text stripped of whitespace.
    """
    pyperclip.copy('')  # Clear clipboard
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.1)
    pyautogui.hotkey('ctrl', 'c')
    time.sleep(0.25)
    return pyperclip.paste().strip()


def execute_automation(text_to_type: str, chat_id: int, loop: asyncio.AbstractEventLoop, bot):
    """
    Executes the GUI automation sequence to query the SIINCO system.
    
    Args:
        text_to_type: The meter number to query.
        chat_id: The Telegram chat ID to send results to.
        loop: The asyncio loop to schedule coroutines.
        bot: The Telegram bot instance.
    """
    try:
        logger.info(f"Starting automation for: {text_to_type}")
        time.sleep(config.TIME_WAIT_START)

        # 1. Input the search term
        pyautogui.click()
        time.sleep(config.TIME_WAIT_AFTER_CLICK)
        pyautogui.typewrite(text_to_type, interval=config.TIME_TYPE_INTERVAL)
        pyautogui.press('enter')
        logger.info(f"Input '{text_to_type}' and pressed Enter.")

        time.sleep(config.TIME_WAIT_SEARCH)

        # 2. Verify if search was successful by checking the first field
        first_field_text = select_and_copy()

        if not first_field_text or not first_field_text.isdigit():
            logger.warning("First field is not numeric. Assuming 'Not Found' popup.")
            # Handle potential error popup
            pyautogui.press('enter')
            time.sleep(1)
            pyautogui.click()
            time.sleep(0.5)

            error_msg = f"❌ El medidor '{text_to_type}' no fue encontrado en el sistema."
            asyncio.run_coroutine_threadsafe(
                bot.send_message(chat_id, text=error_msg), loop
            )
            return

        logger.info("Search successful. Extracting data...")
        extracted_data = {"Codigo": first_field_text}
        logger.info(f"  > Extracted Codigo: {extracted_data['Codigo']}")

        # 3. Navigate tabs and extract data
        for key, num_tabs in config.TABS_MAP.items():
            pyautogui.press('tab', presses=num_tabs, interval=0.15)
            extracted_data[key] = select_and_copy()
            logger.info(f"  > Extracted {key}: {extracted_data[key]}")

        # 4. Enter details view and capture screenshot
        logger.info("Pressing Enter to view details...")
        pyautogui.press('enter')

        logger.info(f"Waiting {config.TIME_WAIT_DETAILS_LOAD}s for details window...")
        time.sleep(config.TIME_WAIT_DETAILS_LOAD)

        logger.info("Capturing screenshot...")
        screenshot = pyautogui.screenshot()
        
        # Save to in-memory buffer
        image_buffer = io.BytesIO()
        screenshot.save(image_buffer, format='PNG')
        image_buffer.seek(0)

        # 5. Send results to Telegram
        asyncio.run_coroutine_threadsafe(
            send_results_with_screenshot(
                chat_id, text_to_type, extracted_data, image_buffer, bot),
            loop
        )

        # 6. Reset UI for next query
        logger.info(f"Resetting UI: Clicking Back button at {config.COORD_BOTON_VOLVER}...")
        pyautogui.click(x=config.COORD_BOTON_VOLVER[0], y=config.COORD_BOTON_VOLVER[1])
        time.sleep(3)

        logger.info(f"Resetting UI: Clicking Search field at {config.COORD_CAMPO_CONSULTA}...")
        pyautogui.click(x=config.COORD_CAMPO_CONSULTA[0], y=config.COORD_CAMPO_CONSULTA[1])

        logger.info("Automation cycle complete. Ready for next query.")

    except Exception as e:
        logger.error(f"Critical error during automation: {e}", exc_info=True)
        error_message = f"⚠️ Ocurrió un error en la automatización: {e}"
        asyncio.run_coroutine_threadsafe(
            bot.send_message(chat_id=chat_id, text=error_message), loop
        )


async def send_results_with_screenshot(chat_id, meter_number, data, image_buffer, bot):
    """Sends formatted text results and screenshot to Telegram."""
    try:
        # Format text report
        formatted_response = f"📊 <b>Resultados para {meter_number}:</b>\n\n"
        for key in config.KEY_COLUMNS_TO_REPORT:
            value = data.get(key, "-")
            # Sanitize HTML
            safe_value = str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') if value else '-'
            formatted_response += f"<b>{key}</b>: {safe_value}\n"

        await bot.send_message(chat_id, formatted_response, parse_mode='HTML')

        # Send screenshot
        await bot.send_photo(
            chat_id=chat_id,
            photo=image_buffer,
            caption=f"📷 Captura de pantalla: {meter_number}"
        )

        await bot.send_message(chat_id, "✅ Consulta finalizada. Listo para la siguiente.")
    
    except Exception as e:
        logger.error(f"Error sending results to Telegram: {e}", exc_info=True)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles incoming text messages."""
    user_text = update.message.text
    chat_id = update.message.chat_id
    
    if not user_text or user_text.startswith('/'):
        return

    logger.info(f"Received request for: {user_text}")
    
    await update.message.reply_text(
        f"🔍 Recibido: {user_text}\n"
        f"⏳ Iniciando en {config.TIME_WAIT_START} segundos...\n"
        f"⚠️ <b>NO toques el teclado ni el mouse.</b>",
        parse_mode='HTML'
    )

    loop = asyncio.get_running_loop()
    automation_thread = threading.Thread(
        target=execute_automation,
        args=(user_text, chat_id, loop, context.bot),
        daemon=True
    )
    automation_thread.start()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the /start command."""
    await update.message.reply_text(
        "👋 <b>Bienvenido al Bot de Automatización SIINCO</b>\n\n"
        "Este bot consulta automáticamente el sistema SIINCO simulando un operador humano.\n\n"
        "<b>Instrucciones:</b>\n"
        "1. Abre SIINCO en 'Búsqueda Personalizada'.\n"
        "2. Haz clic en el campo 'Nro.Medidor'.\n"
        "3. Envíame el número de medidor por aquí.\n"
        "4. Espera a que termine la magia. ✨",
        parse_mode='HTML'
    )


def main():
    """Main entry point."""
    logger.info("Starting SIINCO Automation Bot...")
    
    try:
        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
        
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        logger.info("Bot is polling...")
        application.run_polling()
    except Exception as e:
        logger.critical(f"Failed to start bot: {e}", exc_info=True)


if __name__ == "__main__":
    main()
