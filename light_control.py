import os
import yaml
from pywizlight import wizlight, PilotBuilder, discovery

def load_config():
    """Load configuration from config.yaml."""
    config_path = "config.yaml"
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    return {}

async def get_controlled_lights():
    """
    Returns a dictionary of {name: wizlight_object}.
    Reads from config.yaml 'wiz_lights' section.
    If no config found, can fall back to discovery (giving generic names).
    """
    config = load_config()
    lights_config = config.get("wiz_lights", {})
    
    if lights_config:
        print(f"Cargando luces desde config.yaml: {list(lights_config.keys())}")
        return {name: wizlight(ip) for name, ip in lights_config.items()}

    # Fallback to discovery
    # Note: Discovery returns a list, we need to convert to dict for consistency
    discovered = await discover_bulbs()
    return {f"light_{i}": bulb for i, bulb in enumerate(discovered)}

async def discover_bulbs():
    """Discover lights on the local network."""
    print("Buscando luces WIZ en la red (esto puede tardar unos segundos)...")
    bulbs = await discovery.discover_lights(broadcast_space="255.255.255.255")
    print(f"Encontradas {len(bulbs)} luces.")
    return bulbs

async def control_light(light, command, name="Unknown"):
    """
    Sends a command to a specific bulb object.
    command example: {"action": "on", "brightness": 255, "r": 255, "g": 0, "b": 0}
    """
    # light is already a wizlight object
    
    action = command.get("action")
    
    if action == "off":
        await light.turn_off()
        print(f"Luz '{name}' ({light.ip}) apagada.")
        return

    # Base parameters
    brightness = command.get("brightness")
    
    # Color handling
    r = command.get("r")
    g = command.get("g")
    b = command.get("b")
    
    # Warm/Cold white handling
    warm_white = command.get("warm_white")
    cold_white = command.get("cold_white")
    
    pilot_params = {}
    if brightness is not None:
        pilot_params["brightness"] = brightness
    
    if r is not None and g is not None and b is not None:
        pilot_params["rgb"] = (r, g, b)
    elif warm_white is not None:
        pilot_params["warm_white"] = warm_white
    elif cold_white is not None:
        pilot_params["cold_white"] = cold_white
    
    if not pilot_params and action == "on":
         # Just turn on with last state or default? 
         # pywizlight .turn_on() without params restores state usually.
         pass
        
    await light.turn_on(PilotBuilder(**pilot_params))
    print(f"Luz '{name}' ({light.ip}) encendida con parámetros: {pilot_params}")

if __name__ == "__main__":
    # Test discovery or loading
    loop = asyncio.get_event_loop()
    lights_dict = loop.run_until_complete(get_controlled_lights())
    for name, light in lights_dict.items():
        print(f"Luz: {name}, IP: {light.ip}")
