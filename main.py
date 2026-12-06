"""Block Game: run with `python3 main.py`."""

import os
import sys


def game_directory():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def main():
    import pygame

    from blockgame.app import App
    from blockgame.audio import Audio
    from blockgame.render import WINDOW_SIZE, Renderer

    key_names = {
        pygame.K_LEFT: "left",
        pygame.K_RIGHT: "right",
        pygame.K_UP: "up",
        pygame.K_DOWN: "down",
        pygame.K_RETURN: "enter",
        pygame.K_KP_ENTER: "enter",
        pygame.K_ESCAPE: "esc",
        pygame.K_SPACE: "space",
        pygame.K_BACKSPACE: "backspace",
    }

    def key_name(key):
        if key in key_names:
            return key_names[key]
        if pygame.K_a <= key <= pygame.K_z:
            return chr(key)
        return None

    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Block Game")
    renderer = Renderer(screen)
    app = App(os.path.join(game_directory(), "scores.txt"))
    renderer.draw(app)
    pygame.display.flip()
    audio = Audio()  # synthesizing the music takes a moment

    clock = pygame.time.Clock()
    clock.tick()
    while app.running:
        dt = min(clock.tick(60), 100)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                app.running = False
            elif event.type == pygame.KEYDOWN:
                name = key_name(event.key)
                if name:
                    app.key_down(name)
            elif event.type == pygame.KEYUP:
                name = key_name(event.key)
                if name:
                    app.key_up(name)
        app.update(dt)
        for sound in app.drain_sounds():
            audio.play_effect(sound)
        audio.sync_music(app.music_track, app.music_paused, app.options.music_volume)
        renderer.draw(app)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
