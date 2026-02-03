import ollama
import json

def get_system_prompt(available_lights):
    lights_list = ", ".join(available_lights)
    return f"""
Eres un asistente inteligente encargado de controlar luces WIZ.
Tu trabajo es recibir una orden en lenguaje natural y convertirla estrictamente a un objeto JSON.

LISTA DE LUCES DISPONIBLES: [{lights_list}]

REGLAS OBLIGATORIAS:
1. Debes identificar a qué luz se refiere el usuario basándote ÚNICAMENTE en la LISTA DE LUCES DISPONIBLES.
2. Si el usuario dice "luz de la esquina" y en la lista está "luz_esquina", debes usar "luz_esquina".
3. Si el usuario dice "todas", usa ["all"].
4. Si el usuario no especifica luz, asume ["all"].
7. IMPLÍCITO: Si el usuario pide un color, brillo o temperatura ("Ponlo azul", "blanco", "al 50%"), la acción SIEMPRE es "on".
8. Solo usa "off" si el usuario dice explícitamente "apagar", "desactivar" o "off".

Campos del JSON:
- "action": "on" (encender) o "off" (apagar). (OBLIGATORIO)
- "targets": Lista exacta de los nombres de la LISTA DE LUCES DISPONIBLES que coincidan. (OPCIONAL, por defecto ["all"])
- "brightness": entero 0-255.
- "r", "g", "b": enteros 0-255 para color RGB.
- "warm_white", "cold_white": enteros 0-255 para blancos.

Ejemplos:
- Entrada: "Pon la luz de la cama en rojo"
  Salida: {{"action": "on", "targets": ["luz_cama"], "r": 255, "g": 0, "b": 0}}

- Entrada: "Blanco"
  Salida: {{"action": "on", "targets": ["all"], "warm_white": 255}}


- Entrada: "Apaga la luz solitaria"
  Salida: {{"action": "off", "targets": ["luz_solitaria"]}}

- Entrada: "Luces al 50%"
  Salida: {{"action": "on", "targets": ["all"], "brightness": 128}}

- Entrada: "Pon la luz esquina en azul"
  Salida: {{"action": "on", "targets": ["luz_esquina"], "r": 0, "g": 0, "b": 255}}
"""

def interpret_command(text, available_lights=None, model="llama3.2"):
    """
    Sends text to Ollama and returns the parsed JSON command.
    """
    if available_lights is None:
        available_lights = ["all"]
        
    print(f"Interpretando: '{text}' con luces disponibles: {available_lights}")
    
    prompt = get_system_prompt(available_lights)
    
    try:
        response = ollama.chat(model=model, messages=[
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': text},
        ])
        
        content = response['message']['content']
        # Clean potential markdown code blocks
        content = content.replace("```json", "").replace("```", "").strip()
        
        command_json = json.loads(content)
        print(f"Comando interpretado: {command_json}")
        return command_json
        
    except Exception as e:
        print(f"Error interpretando comando: {e}")
        return None

if __name__ == "__main__":
    # Test
    print(interpret_command("Pon la luz en rojo"))
    print(interpret_command("Apaga todo"))
