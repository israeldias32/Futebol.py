from PIL import Image
import os

for arquivo in os.listdir("."):
    if arquivo.lower().endswith((".jpeg", ".jpg")):
        nome_sem_extensao = os.path.splitext(arquivo)[0]
        novo_nome = nome_sem_extensao + ".png"

        with Image.open(arquivo) as imagem:
            imagem.convert("RGB").save(novo_nome, "PNG")

        print("Convertido:", arquivo, "->", novo_nome)

print("Conversão concluída!")