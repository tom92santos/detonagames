#!/usr/bin/env python3
"""Publica/atualiza um detonado no repositório DETONAGAMES (GitHub Pages).

Uso (a partir da raiz do repositório):
  # Novo detonado a partir de uma pasta de guia (index.html + img/ + cover.jpg):
  python3 publicar.py ~/guias/meu-jogo --id meu-jogo --titulo "Meu Jogo" \
      --descricao "New Game normal" --paginas 80 --fotos 50

  # Ou a partir de um .zip já pronto (index.html na raiz do zip):
  python3 publicar.py meu-jogo.zip --id meu-jogo --titulo "Meu Jogo"

  # Atualizar um detonado existente: rode de novo com o mesmo --id;
  # a versão sobe automaticamente (+1) e o app baixa a atualização.

  # Remover do catálogo:
  python3 publicar.py --remover meu-jogo

Depois é só commitar e dar push:
  git add -A && git commit -m "Novo detonado: Meu Jogo" && git push

O script copia/gera packages/<id>.zip e packages/<id>-cover.jpg, calcula
tamanho e SHA-256 e atualiza api/catalog (o arquivo que o app lê).
"""
import argparse, datetime, hashlib, json, os, re, shutil, sys, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(ROOT, "api", "catalog")
PACKAGES = os.path.join(ROOT, "packages")


def load_catalog():
    if os.path.exists(CATALOG):
        with open(CATALOG, encoding="utf-8") as f:
            return json.load(f)
    return {"app": "DETONAGAMES", "catalog_version": 1, "guides": []}


def save_catalog(cat):
    os.makedirs(os.path.dirname(CATALOG), exist_ok=True)
    with open(CATALOG, "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=2)
        f.write("\n")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def zip_folder(folder, dest):
    """Zippa a pasta do guia com index.html na raiz do pacote."""
    if not os.path.isfile(os.path.join(folder, "index.html")):
        sys.exit(f"ERRO: {folder} não tem index.html na raiz.")
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base, _dirs, files in os.walk(folder):
            for name in sorted(files):
                full = os.path.join(base, name)
                z.write(full, os.path.relpath(full, folder))


def main():
    ap = argparse.ArgumentParser(description="Publica um detonado no DETONAGAMES (GitHub Pages).")
    ap.add_argument("origem", nargs="?", help="pasta do guia (index.html + img/) ou arquivo .zip pronto")
    ap.add_argument("--id", help="identificador curto, sem espaços (ex.: elden-ring)")
    ap.add_argument("--titulo", help="título exibido no app")
    ap.add_argument("--descricao", default="", help="descrição curta")
    ap.add_argument("--paginas", type=int, default=0)
    ap.add_argument("--fotos", type=int, default=0)
    ap.add_argument("--capa", help="imagem de capa (padrão: cover.jpg da pasta/zip)")
    ap.add_argument("--remover", metavar="ID", help="remove o detonado do catálogo e apaga o pacote")
    args = ap.parse_args()

    cat = load_catalog()
    guides = cat["guides"]

    if args.remover:
        antes = len(guides)
        cat["guides"] = [g for g in guides if g["id"] != args.remover]
        for suffix in (".zip", "-cover.jpg"):
            p = os.path.join(PACKAGES, args.remover + suffix)
            if os.path.exists(p):
                os.remove(p)
        save_catalog(cat)
        print(f"Removido: {args.remover}" if len(cat["guides"]) < antes else f"Não achei: {args.remover}")
        return

    if not args.origem or not args.id or not args.titulo:
        ap.error("informe origem, --id e --titulo (ou use --remover ID)")
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", args.id):
        sys.exit("ERRO: --id deve ter só letras minúsculas, números e hífen.")

    os.makedirs(PACKAGES, exist_ok=True)
    dest_zip = os.path.join(PACKAGES, args.id + ".zip")
    dest_cover = os.path.join(PACKAGES, args.id + "-cover.jpg")
    origem = os.path.expanduser(args.origem)

    if os.path.isdir(origem):
        zip_folder(origem, dest_zip)
        cover_src = args.capa or os.path.join(origem, "cover.jpg")
        if os.path.isfile(cover_src):
            shutil.copy2(cover_src, dest_cover)
    elif origem.lower().endswith(".zip") and os.path.isfile(origem):
        with zipfile.ZipFile(origem) as z:
            if "index.html" not in z.namelist():
                sys.exit("ERRO: o .zip precisa ter index.html na raiz.")
            if not args.capa and "cover.jpg" in z.namelist():
                with z.open("cover.jpg") as src, open(dest_cover, "wb") as out:
                    shutil.copyfileobj(src, out)
        shutil.copy2(origem, dest_zip)
        if args.capa:
            shutil.copy2(os.path.expanduser(args.capa), dest_cover)
    else:
        sys.exit(f"ERRO: origem não encontrada ou inválida: {origem}")

    if not os.path.isfile(dest_cover):
        print("AVISO: sem capa (cover.jpg). O app usa o ícone padrão; a página inicial fica sem imagem.")

    existing = next((g for g in guides if g["id"] == args.id), None)
    entry = {
        "id": args.id,
        "title": args.titulo,
        "description": args.descricao or (existing or {}).get("description", ""),
        "pages": args.paginas or (existing or {}).get("pages", 0),
        "photos": args.fotos or (existing or {}).get("photos", 0),
        "version": (existing["version"] + 1) if existing else 1,
        "size": os.path.getsize(dest_zip),
        "sha256": sha256(dest_zip),
        "package_url": f"packages/{args.id}.zip",
        "cover_url": f"packages/{args.id}-cover.jpg",
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if entry["size"] > 100 * 1024 * 1024:
        sys.exit("ERRO: pacote acima de 100 MB — o GitHub recusa arquivos desse tamanho.")
    if existing:
        guides[guides.index(existing)] = entry
        acao = f"Atualizado para a versão {entry['version']}"
    else:
        guides.append(entry)
        acao = "Publicado (versão 1)"
    save_catalog(cat)
    print(f"{acao}: {entry['title']} ({entry['size']/1e6:.1f} MB, sha256 {entry['sha256'][:12]}…)")
    print("Agora suba para o GitHub:  git add -A && git commit -m \"Detonado: "
          f"{entry['title']}\" && git push")


if __name__ == "__main__":
    main()
