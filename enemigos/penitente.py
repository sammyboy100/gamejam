"""Penitente: un flagelante encapuchado que custodia la boca del Ukhu Pacha.
Pelea como el alabardero (estocada larga que empuja), pero es más lento y aguanta más.
En la zona del último atardecer se ve solo como una silueta negra contra el sol."""
from alabardero import Alabardero


class Penitente(Alabardero):
    max_hp = 5
    windup_time = 0.7
    sprite_name = 'penitente'
    cursed_sprite = None
    shouts_alert = ['¡Arrepiéntete!', '¡Penitencia!', '¡Al suelo, idólatra!']
