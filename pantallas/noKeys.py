"""Teclado vacío: se usa cuando el juego está en pausa o en un diálogo."""


class NoKeys:
    def __getitem__(self, k):
        return False
