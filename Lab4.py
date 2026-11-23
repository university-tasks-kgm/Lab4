
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw

WIDTH = 960
HEIGHT = 540

FOLDER = Path(__file__).resolve().parent
INPUT_FILE = FOLDER / "DS4.txt"
CENTERS_FILE = FOLDER / "DS4_centers.txt"
CENTERS_IMAGE = FOLDER / "DS4_centers.png"
VORONOI_IMAGE = FOLDER / "DS4_voronoi.png"

POINT_COLOR = (230, 230, 230)
CENTER_COLOR = "red"
VORONOI_COLOR = "blue"
CENTER_RADIUS = 2.5

NEIGHBORS = [
    (dx, dy)
    for dx in (-1, 0, 1)
    for dy in (-1, 0, 1)
    if (dx, dy) != (0, 0)
]


def read_points(filename):
    points = set()

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            parts = line.split()

            if len(parts) >= 2:
                x, y = map(int, parts[:2])
                points.add((x, y))

    return points


def connected_components(points):
    remaining = set(points)
    components = []

    while remaining:
        start = remaining.pop()
        queue = deque([start])
        component = [start]

        while queue:
            x, y = queue.popleft()

            for dx, dy in NEIGHBORS:
                neighbor = (x + dx, y + dy)

                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.append(neighbor)
                    queue.append(neighbor)

        components.append(component)

    return sorted(components, key=min)


def center_of_mass(component):
    n = len(component)

    x = sum(point[0] for point in component) / n
    y = sum(point[1] for point in component) / n

    return x, y


def to_pixel(x, y):
    return x, HEIGHT - 1 - y


def draw_source_points(image, points):
    for x, y in points:
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            image.putpixel(to_pixel(x, y), POINT_COLOR)


def draw_centers(image, centers):
    draw = ImageDraw.Draw(image)

    for x, y in centers:
        px, py = to_pixel(x, y)

        draw.ellipse(
            (
                px - CENTER_RADIUS,
                py - CENTER_RADIUS,
                px + CENTER_RADIUS,
                py + CENTER_RADIUS
            ),
            fill=CENTER_COLOR
        )


def nearest_center_labels(centers):
    pixel_centers = [to_pixel(*center) for center in centers]
    labels = bytearray(WIDTH * HEIGHT)

    for py in range(HEIGHT):
        distances_y = [
            (py - cy) ** 2 for _, cy in pixel_centers
        ]

        for px in range(WIDTH):
            best_index = 0
            best_distance = float("inf")

            for index, (cx, _) in enumerate(pixel_centers):
                distance = (px - cx) ** 2 + distances_y[index]

                if distance < best_distance:
                    best_distance = distance
                    best_index = index

            labels[py * WIDTH + px] = best_index

    return labels


def draw_voronoi(image, centers):
    labels = nearest_center_labels(centers)
    draw = ImageDraw.Draw(image)

    for py in range(HEIGHT):
        for px in range(WIDTH):
            index = py * WIDTH + px
            current = labels[index]

            right = (
                px + 1 < WIDTH
                and current != labels[index + 1]
            )

            below = (
                py + 1 < HEIGHT
                and current != labels[index + WIDTH]
            )

            if right or below:
                draw.point((px, py), fill=VORONOI_COLOR)


def main():
    points = read_points(INPUT_FILE)

    if not points:
        print("Помилка: датасет порожній.")
        return

    components = connected_components(points)
    centers = [center_of_mass(c) for c in components]

    with open(CENTERS_FILE, "w", encoding="utf-8") as file:
        for x, y in centers:
            file.write(f"{x:.4f} {y:.4f}\n")

    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    draw_source_points(image, points)
    draw_centers(image, centers)
    image.save(CENTERS_IMAGE)

    voronoi = Image.new("RGB", (WIDTH, HEIGHT), "white")
    draw_source_points(voronoi, points)
    draw_voronoi(voronoi, centers)
    draw_centers(voronoi, centers)
    voronoi.save(VORONOI_IMAGE)

    image.show()
    voronoi.show()

    print(f"Зчитано точок: {len(points)}")
    print(f"Знайдено зв'язаних областей: {len(components)}")
    print(f"Знайдено центрів ваги: {len(centers)}")
    print(f"Координати центрів: {CENTERS_FILE.name}")
    print(f"Зображення центрів: {CENTERS_IMAGE.name}")
    print(f"Діаграма Вороного: {VORONOI_IMAGE.name}")


if __name__ == "__main__":
    main()