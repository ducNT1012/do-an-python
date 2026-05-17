import pygame as pg


def load_tank_strip(path, frame_size=(36, 36), frames=4):
    sheet = pg.image.load(path).convert_alpha()
    fw, fh = frame_size
    images = []
    for i in range(frames):
        frame = pg.Surface((fw, fh), pg.SRCALPHA)
        frame.blit(sheet, (0, 0), pg.Rect(i * fw, 0, fw, fh))
        images.append(frame)
    return images


def rotate_frames(frames):
    # returns dict: up, right, down, left
    return {
        "up": frames,
        "right": [pg.transform.rotate(f, -90) for f in frames],
        "down": [pg.transform.rotate(f, 180) for f in frames],
        "left": [pg.transform.rotate(f, 90) for f in frames],
    }


def dir_key(vec):
    if vec.y < 0:
        return "up"
    if vec.y > 0:
        return "down"
    if vec.x < 0:
        return "left"
    return "right"
