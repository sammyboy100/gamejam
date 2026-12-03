"""Barra superior: título del acto, estrellas y reloj (como Status/Score del Galaga)."""
import fonts
from config import WIDTH, PAPER, RED, GOLD


class Status:
    def draw(self, screen, title, seconds, stars_text='', subtitle=''):
        screen.blit(fonts.brush(44).render('三人成虎', True, RED), (22, 18))
        screen.blit(fonts.ui(24, True).render(title, True, PAPER), (200, 22))
        if subtitle:
            screen.blit(fonts.ui(15).render(subtitle, True, (190, 180, 160)), (200, 54))
        if seconds is None:
            return
        m, s = int(seconds) // 60, int(seconds) % 60
        clock = fonts.ui(34, True).render(f'{m}:{s:02d}', True, (255, 122, 107) if seconds < 60 else PAPER)
        screen.blit(clock, clock.get_rect(topright=(WIDTH - 22, 16)))
        if stars_text:
            st = fonts.ui(20, True).render(stars_text, True, GOLD)
            screen.blit(st, st.get_rect(topright=(WIDTH - 130, 26)))
