"""Importa sprites generados en Flow (fondo verde #00FF00) al formato del juego.

Uso:  python importar_sprites.py <nombre> <carpeta_con_pngs> [altura_quieto=64]
Ejemplo: python importar_sprites.py huaca C:\\Users\\DANIEL\\Downloads\\huaca 64

Busca archivos que contengan el nombre de la pose (quieto, preparar, atacar, herido,
arrodillada, sana, caminar1, ...), quita el verde, recorta, escala todas las poses con
el MISMO factor (la que se llame 'quieto' mide <altura_quieto> px) y escribe
imagenes/sprites/<nombre>_<pose>.png + imagenes/sprites/<nombre>.json (ax = centro de los
pies, ay = alto, como los demás personajes)."""
import json
import os
import sys
from PIL import Image

POSES = ['quieto', 'caminar1', 'caminar2', 'preparar', 'atacar', 'herido', 'muerte', 'arrodillada', 'sana']
SPRITES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imagenes', 'sprites')


def quitar_verde(img):
    img = img.convert('RGBA')
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if g > 120 and g > r * 1.35 and g > b * 1.35:      # verde croma
                px[x, y] = (0, 0, 0, 0)
            elif g > r and g > b and g - max(r, b) > 25:         # borde con derrame verde: se neutraliza
                px[x, y] = (r, min(g, max(r, b) + 8), b, a)
    return img


def recortar(img):
    box = img.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    return img.crop(box)


ALIAS = {'atacar': ('atacar', 'ataque'), 'caminar1': ('caminar1',), 'caminar2': ('caminar2',)}


def buscar(carpeta, pose):
    nombres = ALIAS.get(pose, (pose,))
    cand = [f for f in os.listdir(carpeta) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
            and any(n in f.lower() for n in nombres)]
    return os.path.join(carpeta, sorted(cand)[0]) if cand else None


def main(nombre, carpeta, alto_quieto=64):
    OUT = os.path.join(SPRITES, nombre)        # una carpeta por personaje
    os.makedirs(OUT, exist_ok=True)
    imgs = {}
    for p in POSES:
        ruta = buscar(carpeta, p)
        if ruta:
            imgs[p] = recortar(quitar_verde(Image.open(ruta)))
    if 'quieto' not in imgs:
        sys.exit('Falta la pose "quieto": no puedo calcular la escala.')
    k = alto_quieto / imgs['quieto'].height
    meta = {}
    for p, im in imgs.items():
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        a = im.getchannel('A').point(lambda v: 255 if v > 110 else 0)     # bordes duros, estilo pixel art
        im.putalpha(a)
        # centro de los pies: promedio de x en las últimas filas opacas
        fila = a.crop((0, max(0, im.height - 4), im.width, im.height))
        xs = [x for x in range(fila.width) for y in range(fila.height) if fila.getpixel((x, y))]
        ax = round(sum(xs) / len(xs)) if xs else im.width // 2
        fn = f'{nombre}_{p}.png'
        im.save(os.path.join(OUT, fn))
        meta[p] = {'file': fn, 'ax': ax, 'ay': im.height, 'w': im.width, 'h': im.height}
        print(f'{p:12s} {im.width}x{im.height}')
    with open(os.path.join(OUT, nombre + '.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)
    print('Listo:', nombre, '->', OUT)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 64)
