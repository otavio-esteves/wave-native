"""Empacota a cena glTF e as texturas do Gol em um GLB autocontido."""
import argparse
import json
from pathlib import Path
import struct
import tempfile
from urllib.parse import unquote, urlsplit


DEFAULT_SOURCE = Path(__file__).resolve().parents[2] / "assets/gol/source/gol.gltf"


def external_file(directory, uri):
    if not isinstance(uri, str) or not uri:
        raise ValueError(f"URI local esperada em {directory}: {uri!r}")
    parts = urlsplit(uri)
    local = unquote(parts.path)
    if (parts.scheme or parts.netloc or parts.query or parts.fragment or
            local.startswith("/") or "\\" in local or ":" in local or "\x00" in local):
        raise ValueError(f"URI externa ou inválida em {directory}: {uri!r}")
    path = (directory / local).resolve()
    if not path.is_relative_to(directory):
        raise ValueError(f"Recurso fora do diretório da cena: {uri!r}")
    return path


def pack(source):
    doc = json.loads(source.read_text(encoding="utf-8"))
    if doc["asset"]["version"] != "2.0" or len(doc["buffers"]) != 1:
        raise ValueError("O Gol requer uma cena glTF 2.0 com um buffer de geometria")
    doc["asset"]["generator"] = "Wave Native glTF packer 1.0"
    buffer = doc["buffers"][0]
    geometry = external_file(source.parent, buffer.pop("uri"))
    payload = bytearray(geometry.read_bytes())
    if buffer["byteLength"] != len(payload):
        raise ValueError(f"Tamanho da geometria diverge de buffers[0].byteLength: {geometry}")
    views = doc["bufferViews"]
    for i, view in enumerate(views):
        if not isinstance(view, dict):
            raise ValueError(f"bufferViews[{i}] precisa ser um objeto")
        offset = view.get("byteOffset", 0)
        size = view["byteLength"]
        if (view["buffer"] != 0 or not isinstance(offset, int) or not isinstance(size, int)
                or offset < 0 or size < 1 or offset + size > len(payload)):
            raise ValueError(f"bufferViews[{i}] fora da geometria: {geometry}")

    inputs = {source, geometry}
    for i, image in enumerate(doc.get("images", [])):
        if not isinstance(image, dict) or "uri" not in image or "bufferView" in image:
            raise ValueError(f"images[{i}] requer uma URI de arquivo externo")
        path = external_file(source.parent, image.pop("uri"))
        inputs.add(path)
        data = path.read_bytes()
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            mime = "image/png"
        elif data.startswith(b"\xff\xd8\xff"):
            mime = "image/jpeg"
        else:
            raise ValueError(f"Imagem PNG ou JPEG esperada: {path}")
        if image.get("mimeType", mime) != mime:
            raise ValueError(f"mimeType da imagem diverge do arquivo: {path}")
        payload.extend(b"\0" * (-len(payload) % 4))
        image["mimeType"] = mime
        image["bufferView"] = len(views)
        views.append({"buffer": 0, "byteOffset": len(payload), "byteLength": len(data)})
        payload.extend(data)

    buffer["byteLength"] = len(payload)
    payload.extend(b"\0" * (-len(payload) % 4))
    metadata = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    metadata += b" " * (-len(metadata) % 4)
    total = 12 + 8 + len(metadata) + 8 + len(payload)
    return b"".join((
        struct.pack("<4sII", b"glTF", 2, total),
        struct.pack("<I4s", len(metadata), b"JSON"), metadata,
        struct.pack("<I4s", len(payload), b"BIN\0"), payload,
    )), inputs


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        pending = Path(temp.name)
    try:
        pending.write_bytes(data)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def depfile_path(path):
    return path.as_posix().replace("$", "$$").replace("#", "\\#").replace(" ", "\\ ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="Cena de autoria .gltf")
    parser.add_argument("--output", type=Path, required=True, help="GLB para o jogo")
    parser.add_argument("--depfile", type=Path, help="Inventário de dependências para o build")
    args = parser.parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    try:
        data, inputs = pack(source)
        if output in inputs:
            raise ValueError(f"A saída sobrescreveria uma fonte: {output}")
        if args.depfile:
            depfile = args.depfile.resolve()
            if depfile == output or depfile in inputs:
                raise ValueError(f"O depfile sobrescreveria o modelo ou uma fonte: {depfile}")
            paths = " ".join(depfile_path(path) for path in sorted(inputs))
            atomic_write(depfile, f"{depfile_path(output)}: {paths}\n".encode("utf-8"))
        atomic_write(output, data)
    except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error) as error:
        parser.exit(1, f"{source}: {error}\n")


if __name__ == "__main__":
    main()
