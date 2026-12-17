"""Keep the existing 720p artwork; let SDL scale it on the display device."""
import os
import pygame as pg


def create_display(size, fullscreen=False):
    # Dummy CI and an explicit compatibility switch retain the surface path.
    if pg.display.get_driver()!='dummy' and os.environ.get('NEON_NIBBLERS_SOFTWARE')!='1':
        os.environ.setdefault('SDL_RENDER_SCALE_QUALITY','linear')
        try:
            return pg.display.set_mode(size,pg.SCALED|(pg.FULLSCREEN if fullscreen else pg.RESIZABLE))
        except pg.error:
            # Drivers without a suitable renderer can still run the game.
            pass
    if fullscreen and pg.display.get_driver()!='dummy':
        return pg.display.set_mode((0,0),pg.FULLSCREEN)
    return pg.display.set_mode(size,pg.RESIZABLE)
