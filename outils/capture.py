# usage : capture.py <fichier.png> : recupere l'image en memoire de l'iPod (commande serie C) et l'enregistre
# (barre du haut, listes et Cover Flow ; l'ecran Lecture en cours se dessine directement, il n'est pas dans cette image)
import serial, sys, time
from PIL import Image

def capturer(s, chemin):
    s.reset_input_buffer()
    s.write(b'C\n')
    tampon = b''
    fin = time.time() + 15
    while time.time() < fin and b'CAPTURE\n' not in tampon:
        tampon += s.read(4096)
    if b'CAPTURE\n' not in tampon:
        raise SystemExit('pas de reponse de la carte')
    donnees = tampon.split(b'CAPTURE\n', 1)[1]
    taille = 240 * 320 * 2
    while time.time() < fin and len(donnees) < taille:
        donnees += s.read(65536)
    if len(donnees) < taille:
        raise SystemExit('capture incomplete : %d octets' % len(donnees))
    img = Image.new('RGB', (240, 320))
    px = img.load()
    for y in range(320):
        for x in range(240):
            c = donnees[(y * 240 + x) * 2] | (donnees[(y * 240 + x) * 2 + 1] << 8)
            px[x, y] = ((c >> 11) << 3, ((c >> 5) & 63) << 2, (c & 31) << 3)
    img.save(chemin)

if __name__ == '__main__':
    s = serial.Serial()
    s.port = 'COM3'; s.baudrate = 115200; s.timeout = 0.2
    s.dtr = False; s.rts = False
    s.open()
    capturer(s, sys.argv[1])
    s.close()
