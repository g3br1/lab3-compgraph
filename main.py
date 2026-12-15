"""
Лабораторна робота №3.
Побудова опуклої оболонки множини точок, її відображення на координатній
площині та збереження результату у графічний файл.

Алгоритм: монотонний ланцюжок Ендрю (Andrew's monotone chain), O(n log n).
Бібліотека: Pillow (PIL) - Image, ImageDraw.
Запуск:  python convex_hull.py [вхідний_файл] [файл_оболонки] [зображення]
За замовчуванням: DS4.txt -> hull.txt, result.png
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

CANVAS_WIDTH = 960
CANVAS_HEIGHT = 540
BACKGROUND = "white"
POINT_COLOR = "black"
HULL_COLOR = "blue"
HULL_WIDTH = 2
DIR = Path(__file__).resolve().parent


def read_dataset(path):
    """Зчитує файл, кожен рядок якого містить два цілі числа: X та Y."""
    points = []
    with open(path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            parts = line.split()
            if not parts:
                continue  # порожні рядки пропускаємо
            if len(parts) != 2:
                raise ValueError(f"Рядок {line_no}: очікувалось 2 числа, отримано {parts}")
            points.append((int(parts[0]), int(parts[1])))
    return points


def cross(o, a, b):
    """Векторний добуток OA x OB.
    > 0 - поворот проти годинникової стрілки (лівий),
    < 0 - за годинниковою стрілкою (правий), 0 - точки колінеарні."""
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points):
    """Опукла оболонка методом монотонного ланцюжка Ендрю.
    Повертає вершини оболонки проти годинникової стрілки,
    починаючи з найлівішої (найнижчої серед найлівіших) точки.
    Колінеарні точки на ребрах до оболонки не включаються."""
    pts = sorted(set(points))           # сортування за x, потім за y
    if len(pts) <= 2:
        return pts

    lower = []                          # нижня частина оболонки
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)

    upper = []                          # верхня частина оболонки
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)

    # останні точки кожної половини збігаються з першими точками іншої
    return lower[:-1] + upper[:-1]


def save_dataset(points, path):
    """Зберігає точки у тому ж форматі, що й вихідний датасет."""
    with open(path, "w", encoding="utf-8") as f:
        for x, y in points:
            f.write(f"{x} {y}\n")


def to_canvas(x, y, height=CANVAS_HEIGHT):
    """Перехід від математичних координат (0;0 - нижній лівий кут, Y вгору)
    до координат зображення (0;0 - верхній лівий кут, Y вниз)."""
    return x, height - 1 - y


def draw(points, hull, width=CANVAS_WIDTH, height=CANVAS_HEIGHT):
    """Створює полотно, наносить точки датасету та ребра опуклої оболонки."""
    image = Image.new("RGB", (width, height), BACKGROUND)
    d = ImageDraw.Draw(image)

    d.point([to_canvas(x, y, height) for x, y in points], fill=POINT_COLOR)

    if len(hull) >= 2:
        polyline = [to_canvas(x, y, height) for x, y in hull]
        polyline.append(polyline[0])    # замикаємо багатокутник
        d.line(polyline, fill=HULL_COLOR, width=HULL_WIDTH, joint="curve")
    return image


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DIR / "DS4.txt"
    hull_dst = Path(sys.argv[2]) if len(sys.argv) > 2 else DIR / "hull.txt"
    img_dst = Path(sys.argv[3]) if len(sys.argv) > 3 else DIR / "result.png"

    points = read_dataset(src)
    hull = convex_hull(points)
    save_dataset(hull, hull_dst)

    image = draw(points, hull)
    image.save(img_dst)

    print(f"Зчитано точок: {len(points)}")
    print(f"Вершин опуклої оболонки: {len(hull)} -> {hull_dst}")
    print(f"Зображення {CANVAS_WIDTH}x{CANVAS_HEIGHT} -> {img_dst}")


if __name__ == "__main__":
    main()
