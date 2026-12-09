"""Cámara quieta: pinta el fondo de un nivel detrás de un diálogo."""


class StillCamera:
    """Cámara mínima para pintar el fondo de un nivel detrás de un diálogo."""
    def __init__(self, x):
        self.x = x
        self.offset = (0, 0)
