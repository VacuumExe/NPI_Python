from pathlib import Path
from io import BytesIO
import tarfile
from PIL import Image


def extract_images(archive_path, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    saved_files = []

    with tarfile.open(archive_path, "r:*") as archive:
        for member in archive:
            if not member.isfile():
                continue

            filename = Path(member.name).name
            if not filename or filename in (".", ".."):
                continue

            with archive.extractfile(member) as file:
                data = file.read()

            try:
                with Image.open(BytesIO(data)) as image:
                    image.verify()
            except (OSError, ValueError):
                continue

            # Сохраняем только имя файла, без пути из архива.
            target = destination / filename
            number = 1
            while target.exists():
                name = f"{Path(filename).stem}_{number}"
                target = destination / (name + Path(filename).suffix)
                number += 1

            target.write_bytes(data)
            saved_files.append(target)

    return saved_files


if __name__ == "__main__":
    try:
        archive = input("Путь к TAR-архиву: ").strip().strip('"')
        folder = input("Папка для изображений: ").strip().strip('"')
        results = extract_images(archive, folder)
        print("Извлечено изображений:", len(results))
        for path in results:
            print(path)
    except (OSError, tarfile.TarError) as error:
        print("Ошибка:", error)
