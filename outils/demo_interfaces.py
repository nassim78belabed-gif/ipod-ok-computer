# usage : demo_interfaces.py [secondes par ecran, defaut 3] : fait defiler tous les ecrans sur la vraie carte, par le port serie
# Depart : menu principal, selection sur "Artistes" (apres un redemarrage). Le script finit au menu principal.
import serial, sys, time

ATTENTE = float(sys.argv[1]) if len(sys.argv) > 1 else 3
s = serial.Serial()
s.port = 'COM3'; s.baudrate = 115200; s.timeout = 0.2
s.dtr = False; s.rts = False
s.open()

def envoyer(cmd, nom=None):
    s.write((cmd + '\n').encode())
    if nom: print(nom)
    time.sleep(ATTENTE if nom else 0.4)

def menu(rang, nom):   # ouvre la ligne "rang" du menu principal
    for _ in range(rang): envoyer('>')
    envoyer('p', nom)

for n, nom in [(0, 'Chargement'), (1, 'Carte SD absente'), (3, 'Transfert : demarrage du WiFi'),
               (4, 'Transfert : point d\'acces'), (5, 'Liste vide'), (6, 'Rien en lecture')]:
    envoyer('S%d' % n, nom)
envoyer('S9', 'Menu principal')

menu(0, 'Artistes');    envoyer('m')
menu(1, 'Albums');      envoyer('m'); envoyer('<')
menu(2, 'Cover Flow');  envoyer('>', 'Cover Flow : album suivant'); envoyer('p', 'Morceaux de l\'album')
envoyer('p', 'Lecture en cours')      # premier morceau de l'album
envoyer('P', 'Pause'); envoyer('P')
envoyer('m'); envoyer('m'); envoyer('m', 'Menu principal')
for _ in range(2): envoyer('<')
menu(3, 'Morceaux');    envoyer('m')
for _ in range(3): envoyer('<')
menu(4, 'Playlists');   envoyer('m')
for _ in range(4): envoyer('<')
menu(7, 'Reglages');    envoyer('m')
for _ in range(7): envoyer('<')
menu(8, 'A propos');    envoyer('m')
for _ in range(8): envoyer('<')
s.close()
