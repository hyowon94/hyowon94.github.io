"""
Prepare site photos from the originals in camera/.
Which photo goes where is set in content/profile.md, section "## Photos":

    hero:   <file in camera/> | focus: x,y
    footer: <file in camera/> | focus: x,y
    - <file> | 2024.09 | en: caption | ko: caption | focus: x,y

focus = the point (0–1 of width, 0–1 of height) that must stay inside the crop,
e.g. the face. Default 0.5,0.45.

Output (EXIF, including GPS, is stripped):
    assets/photos/hero.jpg, footer.jpg          2400x1200
    assets/photos/album/NN.jpg                  gallery thumbnails (wide 1200x750, normal 900x675)
    assets/photos/album/full/NN.jpg             lightbox image, longest side 1600 px

Run:  python make_photos.py        (then python build.py)
"""
import pathlib, shutil, sys
from PIL import Image, ImageOps
from build import parse_profile, album_layout

ROOT = pathlib.Path(__file__).parent
CAMERA, OUT = ROOT / "camera", ROOT / "assets" / "photos"
QUALITY = 85


def load(name: str) -> Image.Image:
    p = CAMERA / name
    if not p.exists():
        sys.exit(f"missing: {p}")
    return ImageOps.exif_transpose(Image.open(p)).convert("RGB")


def crop_to(im: Image.Image, w: int, h: int, focus, anchor=(0.5, 0.5)) -> Image.Image:
    """Cover-crop to w x h so that the focus point of the source lands at `anchor`
    (fractions of the crop; default centre). The hero uses a high anchor because the
    page content overlaps the lower part of the hero photo."""
    W, H = im.size
    scale = max(w / W, h / H)
    im = im.resize((round(W * scale), round(H * scale)), Image.LANCZOS)
    W, H = im.size
    fx, fy = focus[0] * W, focus[1] * H
    left = min(max(round(fx - anchor[0] * w), 0), W - w)
    top = min(max(round(fy - anchor[1] * h), 0), H - h)
    return im.crop((left, top, left + w, top + h))


def fit(im: Image.Image, longest: int) -> Image.Image:
    im = im.copy(); im.thumbnail((longest, longest), Image.LANCZOS); return im


def save(im: Image.Image, path: pathlib.Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    print(f"{path.relative_to(ROOT)}  {im.size[0]}x{im.size[1]}  {path.stat().st_size // 1024} KB")


def main():
    photos = parse_profile((ROOT / "content" / "profile.md").read_text(encoding="utf-8"))["photos"]
    for key, anchor in (("hero", (0.5, 0.4)), ("footer", (0.5, 0.55))):
        if photos[key]:
            save(crop_to(load(photos[key]["file"]), 2400, 1200, photos[key]["focus"], anchor), OUT / f"{key}.jpg")
    album = photos["album"]
    if (OUT / "album").exists():
        shutil.rmtree(OUT / "album")
    for i, (ph, wide) in enumerate(zip(album, album_layout(len(album))), 1):
        im = load(ph["file"])
        w, h = (1200, 750) if wide else (900, 675)
        save(crop_to(im, w, h, ph["focus"]), OUT / "album" / f"{i:02d}.jpg")
        save(fit(im, 1600), OUT / "album" / "full" / f"{i:02d}.jpg")


if __name__ == "__main__":
    main()
