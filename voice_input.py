import speech_recognition as sr
import time
import os
import sys
from ctypes import *
from contextlib import contextmanager

ERROR_HANDLER_FUNC = CFUNCTYPE(None, c_char_p, c_int, c_char_p, c_int, c_char_p)

def py_error_handler(filename, line, function, err, fmt):
    pass

c_error_handler = ERROR_HANDLER_FUNC(py_error_handler)

@contextmanager
def noalsaerr():
    asound = cdll.LoadLibrary('libasound.so.2')
    asound.snd_lib_error_set_handler(c_error_handler)
    yield
    asound.snd_lib_error_set_handler(None)

def listen_and_transcribe(wake_word="casper"):
    """
    Listens for audio using the specific microphone and transcribes it using Google Speech Recognition.
    Returns the text if the wake word is detected.
    """
    recognizer = sr.Recognizer()
    wake_word = wake_word.lower()
    
    # Suppress ALSA spam
    try:
        with noalsaerr(): 
            mic = sr.Microphone()
            with mic as source:
                print("\n[....] Calibrando ruido de fondo (silencio por favor)...", end="", flush=True)
                recognizer.adjust_for_ambient_noise(source, duration=1)
                print(f"\r[ OK ] Listo. Di '{wake_word.capitalize()}' seguido de tu orden.      ")
                
                try:
                    # Listen indefinitely until phrase is complete
                    audio = recognizer.listen(source, timeout=None, phrase_time_limit=5)
                    
                    print("Procesando audio...")
                    # Using Google Web Speech API (default key)
                    text = recognizer.recognize_google(audio, language="es-ES")
                    print(f"Escuchado: {text}")
                    
                    # Wake word detection (simple string matching)
                    text_lower = text.lower()
                    
                    if wake_word in text_lower:
                        # Extract part after wake word
                        parts = text_lower.split(wake_word, 1)
                        if len(parts) > 1 and parts[1].strip():
                            return parts[1].strip()
                        else:
                            print(f"Se escuchó '{wake_word}' pero no hubo comando después.")
                            return None
                    else:
                        # print(f"No se detectó la palabra clave '{wake_word}'.")
                        return None
                        
                except sr.WaitTimeoutError:
                    pass
                except sr.UnknownValueError:
                    print("No pude entender el audio. ¿Estás hablando cerca del micrófono?")
                except sr.RequestError as e:
                    print(f"Error de conexión con servicio de reconocimiento: {e}")
    except OSError:
        # Fallback if libasound not found or other OS issue
        print("\nAdvertencia: No se pudo suprimir errores ALSA o abrir micrófono.")
        return None
            
    return None

if __name__ == "__main__":
    while True:
        command = listen_and_transcribe()
        if command:
            print(f"Comando detectado: {command}")
