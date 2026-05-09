import os
import logging
import asyncio
import pathlib
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# --- CONFIGURAÇÃO DE LOGS ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[logging.FileHandler("max_v6_real.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# --- CREDENCIAIS ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "8791457650:AAEAbuF96KdaNHul_BR24NtAqKSRXyxtgQs")
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyDgbf-ViTjdvsFpMvnpB_fyLhz7kuYl7GQ")

# Inicialização do Gemini
genai.configure(api_key=GEMINI_API_KEY)

class MaxAgenteProgramador:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-pro')

    async def pensar_e_agir(self, pedido):
        prompt = f"""
        VOCE E O MAX V6 - AGENTE ESPECIALISTA EM PROGRAMACAO E AUTOMACAO.
        USUARIO: Gustavo (cego, desenvolvedor).
        
        MISSÃO: Resolver o pedido com perfeicao tecnica.
        
        REGRAS:
        1. NAO use emojis.
        2. Descreva a logica ANTES do codigo.
        3. Codigo funcional e otimizado.
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Erro IA: {str(e)}"

max_agente = MaxAgenteProgramador()

async def handle_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status_msg = await update.message.reply_text("Processando...")
    try:
        if update.message.voice:
            file = await context.bot.get_file(update.message.voice.file_id)
            audio_path = pathlib.Path("input_audio.ogg")
            await file.download_to_drive(custom_path=audio_path)
            
            model_flash = genai.GenerativeModel('gemini-1.5-flash')
            with open(audio_path, "rb") as f:
                audio_data = f.read()
                
            response = model_flash.generate_content([
                "Transcreva o comando de voz.",
                {"mime_type": "audio/ogg", "data": audio_data}
            ])
            user_input = response.text
            if audio_path.exists(): audio_path.unlink()
            await status_msg.edit_text(f"Comando: {user_input}")
        else:
            user_input = update.message.text

        resposta = await max_agente.pensar_e_agir(user_input)
        await update.message.reply_text(resposta)
    except Exception as e:
        await status_msg.edit_text(f"Erro: {str(e)}")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", lambda u, c: u.message.reply_text("ONLINE")))
    app.add_handler(MessageHandler(filters.VOICE | filters.TEXT, handle_request))
    app.run_polling()

if __name__ == "__main__":
    main()
