#!/usr/bin/env python3
"""Генерирует бесшовные фактуры сайта: песочную бумагу и винный бархат.

Нужны numpy и Pillow. Запускать только если хочется изменить фактуры:
    python3 tools/textures.py
Цвета и контраст подобраны по референсу texture.JPG.
"""
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 900
OUT = Path(__file__).resolve().parents[1] / "assets" / "textures"
rng = np.random.default_rng(7)


def noise(beta, lo=1.0, hi=None, sx=1.0, sy=1.0):
    """Шум с единичным разбросом. Строится через Фурье, поэтому стыкуется без швов.

    beta — чем больше, тем крупнее пятна; lo/hi — диапазон частот;
    sx/sy — растяжение: sy > 1 даёт вертикальные мазки, sx > 1 — горизонтальные.
    """
    fx = np.fft.fftfreq(SIZE) * SIZE
    kx, ky = np.meshgrid(fx * sx, fx * sy)
    k = np.hypot(kx, ky)
    amp = np.zeros_like(k)
    keep = (k >= lo) & ((k <= hi) if hi else True)
    amp[keep] = k[keep] ** -beta
    field = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((SIZE, SIZE))) * amp))
    return (field - field.mean()) / field.std()


def specks(count, radius, strength):
    """Редкие крапинки минерального наполнителя."""
    layer = np.zeros((SIZE, SIZE))
    yy, xx = np.mgrid[-3:4, -3:4]
    for _ in range(count):
        x, y = rng.integers(0, SIZE, 2)
        r = rng.uniform(*radius)
        dot = np.clip(r + .5 - np.hypot(xx, yy), 0, 1) * rng.uniform(*strength)
        layer[np.ix_((y + yy[:, 0]) % SIZE, (x + xx[0]) % SIZE)] += dot
    return layer


def hairlines(count):
    """Тонкие прерывистые трещинки штукатурки."""
    layer = np.zeros((SIZE, SIZE))
    for _ in range(count):
        x, y = rng.uniform(0, SIZE, 2)
        angle = rng.uniform(-.35, .35) + (np.pi / 2 if rng.random() < .3 else 0)
        length = int(rng.uniform(30, 150))
        depth = rng.uniform(7, 17)
        for i in range(length):
            angle += rng.normal(0, .09)
            x, y = x + np.cos(angle), y + np.sin(angle)
            fade = np.sin(np.pi * i / length) * rng.uniform(.4, 1)
            layer[int(y) % SIZE, int(x) % SIZE] += depth * fade
    return layer


def relief(field):
    """Освещает поле сбоку, как неровности на стене."""
    return (field - np.roll(field, (1, 1), (0, 1)))


def save(name, rgb, quality):
    OUT.mkdir(parents=True, exist_ok=True)
    image = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    image.save(OUT / name, quality=quality, optimize=True, progressive=True)
    print(name, (OUT / name).stat().st_size // 1024, "КБ")


def paper():
    clouds = noise(1.9, lo=2, hi=60) * 3.9
    patches = noise(1.3, lo=7, hi=140) * 2.2
    # шероховатость штукатурки: мелкий рельеф, местами гуще
    density = np.clip(1 + .45 * noise(1.6, lo=2, hi=20), .35, 2)
    bumps = relief(noise(1.2, lo=40, hi=260))
    tooth = (noise(.35, lo=90) * 1.2 + bumps / bumps.std() * 1.5) * density
    light = clouds * .85 + patches * .8 + tooth
    light -= hairlines(38)
    light -= specks(800, (.3, 1.0), (7, 22))
    light -= specks(18, (1.1, 1.9), (14, 28))
    light += specks(500, (.3, 1.2), (6, 16))
    warm = noise(1.7, lo=2, hi=40) * 1.1           # лёгкая разнотонность: теплее и холоднее
    base = np.array([210, 198, 178.5])
    rgb = base + light[..., None] * np.array([1.0, 1.0, 1.02])
    rgb[..., 0] += warm * .6
    rgb[..., 2] -= warm * .6
    save("paper.jpg", rgb, 72)


def velvet():
    clouds = noise(1.8, lo=2, hi=50) * 2.6
    patches = noise(1.2, lo=9, hi=120) * 1.7
    vertical = noise(1.0, lo=5, hi=55, sx=1, sy=9) * 2.1      # широкие полосы примятого ворса
    horizontal = noise(.9, lo=7, hi=65, sx=9, sy=1) * 1.4
    pile = noise(.1, lo=140) * 3.0
    shade = clouds * 1.4 + patches * 1.15 + vertical + horizontal
    shade += np.clip(noise(1.5, lo=5, hi=70) - 1.35, 0, None) * 9   # блики на потёртостях
    base = np.array([68, 25.5, 26.5])
    rgb = base + shade[..., None] * np.array([1.55, .62, .74]) + pile[..., None] * np.array([1.0, .65, .65])
    save("velvet.jpg", rgb, 76)


if __name__ == "__main__":
    paper()
    velvet()
