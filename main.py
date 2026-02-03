import asyncio
import sys
import voice_input
import interpreter
import light_control

async def main_async():
    # 1. Discover lights
    # 1. Discover/Load lights
    lights_dict = await light_control.get_controlled_lights()
    if not lights_dict:
        print("No se encontraron luces WIZ. Revisa tu archivo config.yaml o asegúrate de que están encendidas.")
    
    light_names = list(lights_dict.keys())
    print(f"Controlando {len(lights_dict)} luces: {light_names}")

    # Load config for settings
    config = light_control.load_config()
    settings = config.get("settings", {})
    model_name = settings.get("model_name", "llama3.2")
    wake_word = settings.get("wake_word", "casper")
    print(f"Usando modelo Ollama: {model_name}")
    print(f"Palabra de activación: '{wake_word}'")

    # 2. Main Loop
    print(f"\n--- INICIANDO {wake_word.upper()} ---")
    
    while True:
        try:
            # Blocking call to listen
            transcribed_text = voice_input.listen_and_transcribe(wake_word=wake_word)
            
            if transcribed_text:
                print(f"--> Pedido recibido: '{transcribed_text}'")
                
                # Interpret
                # Interpret
                clean_command = interpreter.interpret_command(transcribed_text, available_lights=light_names, model=model_name)
                
                if clean_command:
                    targets = clean_command.get("targets", ["all"])
                    # If model returns string instead of list, fix it
                    if isinstance(targets, str):
                        targets = [targets]
                        
                    # Execute
                    tasks = []
                    
                    if "all" in targets:
                        target_lights = lights_dict.items()
                    else:
                        target_lights = [(name, l) for name, l in lights_dict.items() if name in targets]
                        
                    for name, light in target_lights:
                        tasks.append(light_control.control_light(light, clean_command, name=name))
                    
                    if tasks:
                        await asyncio.gather(*tasks)
                    elif not tasks and targets != ["all"]:
                         print(f"AVISO: No se encontraron luces para los objetivos: {targets}")
                else:
                    print("No se pudo interpretar el comando.")
            
            # Small sleep to prevent CPU hogging in case of rapid failures
            await asyncio.sleep(0.1)
            
        except KeyboardInterrupt:
            print("\nSaliendo...")
            break
        except Exception as e:
            print(f"Error en el bucle principal: {e}")
            await asyncio.sleep(1)

def main():
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\nSaliendo...")

if __name__ == "__main__":
    main()
