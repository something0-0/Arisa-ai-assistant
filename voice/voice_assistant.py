"""Voice assistant mode using speech recognition and TTS."""

import logging
import os
import tempfile
import threading
import time
from typing import Optional

import config
from core.assistant import AIAssistant

logger = logging.getLogger("voice")


class VoiceAssistant:
    """Voice-enabled assistant with wake word detection."""

    def __init__(self, assistant: AIAssistant) -> None:
        self.ai = assistant
        self.wake_word = config.WAKE_WORD.lower()
        self.listening = False
        self._stop_event = threading.Event()

    def run(self) -> None:
        logger.info(f"Voice assistant started. Say "{self.wake_word}" to wake me.")
        print(f"🎙️  Voice mode active. Say "{self.wake_word}" to start...")
        print("Press Ctrl+C to exit")

        try:
            while not self._stop_event.is_set():
                if self._listen_for_wake_word():
                    self._conversation_loop()
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
        finally:
            self.ai.close()

    def _listen_for_wake_word(self) -> bool:
        """Listen for wake word. Returns True when detected."""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)
            try:
                text = recognizer.recognize_whisper(audio, model=config.WHISPER_MODEL).lower()
                logger.debug(f"Heard: {text}")
                if self.wake_word in text:
                    print(f"✅ Wake word detected!")
                    return True
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Wake word listening error: {e}")
            time.sleep(1)
        return False

    def _conversation_loop(self) -> None:
        """Handle one conversation turn after wake word."""
        try:
            import speech_recognition as sr
            import pyttsx3

            recognizer = sr.Recognizer()
            tts = pyttsx3.init()
            tts.setProperty("rate", config.TTS_RATE)

            print("🎤 Listening...")
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)

            user_text = recognizer.recognize_whisper(audio, model=config.WHISPER_MODEL)
            print(f"You: {user_text}")

            reply = self.ai.ask(user_text)
            print(f"{self.ai.personality.name}: {reply}")

            tts.say(reply)
            tts.runAndWait()

        except Exception as e:
            logger.error(f"Voice conversation error: {e}")
            print("❌ Sorry, I didn't catch that.")

    def stop(self) -> None:
        self._stop_event.set()
