import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

# Configuración de todas tus hojas de stickers
TRABAJOS = [
    {
        "archivo": "animals.png",
        "carpeta": "animal stickers",
        "filas": 4,
        "limite": 20,
        "nombres": [
            "cow", "pig", "sheep", "chicken", "horse",
            "duck", "rabbit", "goat", "dog", "cat",
            "monkey", "elephant", "crocodile", "lion", "bear",
            "bee", "butterfly", "whale", "shark", "octopus"
        ]
    },
    {
        "archivo": "vehicles.png",
        "carpeta": "transportation icon",
        "filas": 4,
        "limite": 20,
        "nombres": [
            "car", "bus", "truck", "taxi", "police_car",
            "ambulance", "fire_truck", "garbage_truck", "excavator", "tractor",
            "train", "airplane", "helicopter", "hot_air_balloon", "rocket",
            "sailboat", "ship", "submarine", "bicycle", "motorcycle"
        ]
    },
    {
        "archivo": "nature.png",
        "carpeta": "nature icon",
        "filas": 4,
        "limite": 20,
        "nombres": [
            "tree", "pine_tree", "palm_tree", "bush", "rock",
            "sunflower", "flower", "tulip", "mushroom", "clover",
            "sun", "cloud", "rainbow", "moon", "star",
            "seashell", "starfish", "coral", "seaweed", "leaf"
        ]
    },
    {
        "archivo": "fun.png",
        "carpeta": "fun icon",
        "filas": 4,
        "limite": 20,
        "nombres": [
            "ghost", "monster", "alien", "ufo", "pumpkin",
            "robot", "dinosaur", "teddy_bear", "rubber_duck", "soccer_ball",
            "balloon", "kite", "drum", "crown", "magic_wand",
            "ice_cream", "cupcake", "gift", "cake", "treasure_chest"
        ]
    },
    {
        "archivo": "icons.png",
        "carpeta": "category icons",
        "filas": 2,
        "limite": 4, # Solo guardará los 4 iconos de la fila de arriba
        "nombres": ["icon_animals", "icon_vehicles", "icon_nature", "icon_fun"]
    }
]

for trabajo in TRABAJOS:
    archivo = trabajo["archivo"]
    if not os.path.exists(archivo):
        print(f"⚠️ Saltando '{archivo}' (no está en la carpeta).")
        continue

    print(f"\n⚡ Procesando {archivo}...")
    img = Image.open(archivo).convert("RGBA")
    w, h = img.size

    # 1. Rellenar fondo blanco de transparente desde los bordes
    for x in range(0, w, 10):
        for y in [0, h - 1]:
            r, g, b, a = img.getpixel((x, y))
            if r > 235 and g > 235 and b > 235 and a > 0:
                ImageDraw.floodfill(img, (x, y), (0, 0, 0, 0), thresh=40)

    # 2. Detectar siluetas individuales
    datos = np.array(img)
    alpha = datos[:, :, 3] > 20
    etiquetas, _ = ndimage.label(alpha)
    objetos = ndimage.find_objects(etiquetas)

    cajas = []
    for slice_y, slice_x in objetos:
        alto = slice_y.stop - slice_y.start
        ancho = slice_x.stop - slice_x.start
        if alto > 40 and ancho > 40:
            cajas.append((slice_x.start, slice_y.start, slice_x.stop, slice_y.stop))

    # Ordenar por filas y columnas
    cajas.sort(key=lambda b: (b[1] // (h // trabajo["filas"]), b[0]))
    cajas = cajas[:trabajo["limite"]]

    carpeta = trabajo["carpeta"]
    os.makedirs(carpeta, exist_ok=True)

    for i, caja in enumerate(cajas):
        sticker = img.crop(caja)
        nombre = trabajo["nombres"][i] if i < len(trabajo["nombres"]) else f"item_{i+1}"
        sticker.save(f"{carpeta}/{nombre}.png", "PNG")

    print(f"   ✅ ¡Listo! {len(cajas)} imágenes guardadas en '{carpeta}'.")

print("\n🎉 ¡PROCESO COMPLETO! Ya tienes todas tus carpetas listas para el juego.")
