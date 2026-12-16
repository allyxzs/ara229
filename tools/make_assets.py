"""Gera print.png e demo.gif com PIL, refletindo a UI grafite azul real."""
from PIL import Image, ImageDraw, ImageFont

BG, AZUL, VERDE, TEXTO, MUT, CARTAO = "#0b1220", "#4da3ff", "#37d99a", "#e8eefc", "#93a7cf", "#12244a"


def fonte(tamanho, negrito=False):
    nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for nome in nomes:
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            pass
    return ImageFont.load_default()


def cena(viabilidade=74, clausulas=9):
    img = Image.new("RGB", (1280, 800), BG)
    d = ImageDraw.Draw(img)
    d.ellipse((900, -260, 1500, 340), fill="#173a75")
    d.rounded_rectangle((36, 30, 92, 86), 16, fill=AZUL)
    d.text((48, 44), "229", font=fonte(24, True), fill="#06121f")
    d.text((112, 32), "Mediação de Conflitos", font=fonte(30, True), fill=TEXTO)
    d.text((112, 68), "Acordos e reparação em disputas cotidianas", font=fonte(17), fill=MUT)
    for i, rotulo in enumerate(["Mesa", "Temas", "Cláusulas", "Riscos"]):
        x = 760 + i * 128
        d.rounded_rectangle((x, 36, x + 116, 72), 18, fill=AZUL if i == 0 else CARTAO, outline="#2c4a7d")
        d.text((x + 16, 45), rotulo, font=fonte(16, i == 0), fill="#06121f" if i == 0 else TEXTO)
    # mesa redonda
    d.rounded_rectangle((36, 120, 470, 560), 24, fill=CARTAO, outline="#2c4a7d")
    d.text((62, 142), "A mesa redonda", font=fonte(21, True), fill=TEXTO)
    d.ellipse((113, 205, 393, 485), outline=AZUL, width=4, fill="#0e2c52")
    d.text((205, 300), str(viabilidade), font=fonte(64, True), fill=TEXTO)
    d.text((196, 374), "viabilidade / 100", font=fonte(16), fill=MUT)
    for (x, y, nome) in [(180, 178, "Moradora do 302"), (300, 500, "Morador do 401")]:
        d.rounded_rectangle((x, y, x + 190, y + 38), 19, fill="#173a75", outline=AZUL)
        d.text((x + 16, y + 9), nome, font=fonte(16), fill=TEXTO)
    d.text((62, 512), "Barulho e uso da área comum — acordo provável", font=fonte(16), fill=MUT)
    # temas
    d.rounded_rectangle((500, 120, 1244, 380), 24, fill=CARTAO, outline="#2c4a7d")
    d.text((528, 142), "Temas e tensão", font=fonte(21, True), fill=TEXTO)
    temas = [("horário de silêncio", 12.0), ("reparação do dano", 8.8), ("reserva do salão", 2.0)]
    for i, (nome, tensao) in enumerate(temas):
        y = 196 + i * 58
        d.text((528, y), nome, font=fonte(18), fill=TEXTO)
        d.text((1160, y), str(tensao), font=fonte(18, True), fill=AZUL)
        d.rounded_rectangle((528, y + 28, 1216, y + 40), 6, fill="#1b2947")
        d.rounded_rectangle((528, y + 28, 528 + int(tensao / 25 * 688), y + 40), 6, fill=VERDE if tensao < 10 else AZUL)
    # cláusulas
    d.rounded_rectangle((500, 404, 1244, 764), 24, fill=CARTAO, outline="#2c4a7d")
    d.text((528, 426), "Acordo em cláusulas", font=fonte(21, True), fill=TEXTO)
    textos = [
        "1. Reconhecem a disputa e resolvem sem retaliação.",
        "2. Fatos aceitos: festa até 1h40; cadeira quebrada.",
        "3. Silêncio: meio-termo testável por 30 dias.",
        "4. Reparação: orçamento em 7 dias, custo combinado.",
        "5. Canal único, horário comercial, sem madrugada.",
        "6. Revisão em 30 dias antes de qualquer sanção.",
    ]
    for i, texto in enumerate(textos[: max(1, min(clausulas - 3, 6))]):
        d.text((528, 472 + i * 46), texto, font=fonte(18), fill=TEXTO)
    d.rounded_rectangle((36, 584, 470, 764), 24, fill=CARTAO, outline="#2c4a7d")
    d.text((62, 606), "Riscos da conversa", font=fonte(21, True), fill=TEXTO)
    d.text((62, 652), "Sem impasse: registre o combinado.", font=fonte(17), fill="#ffb3bc")
    d.text((62, 696), "Local e privado · 127.0.0.1:2290", font=fonte(16), fill=MUT)
    return img


def main():
    cena().save("assets/print.png")
    quadros = []
    for passo in range(15):
        img = cena(viabilidade=min(74, 10 + passo * 5), clausulas=4 + passo // 3)
        quadros.append(img.resize((640, 400)))
    quadros[0].save("assets/demo.gif", save_all=True, append_images=quadros[1:],
                    duration=180, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
