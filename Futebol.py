# -*- coding: utf-8 -*-
"""
==============================================================
 QUIZ DOS ESCUDOS - ADIVINHE O CLUBE DE FUTEBOL (versão Pygame)
==============================================================
Disciplina : Programação em Python
Atividade  : Projeto Prático - Desenvolvimento de Jogos em Python
Integrantes: ______________________, ______________________,
             ______________________

OBJETIVO
  O jogo mostra o ESCUDO de um clube de futebol e o jogador precisa
  descobrir qual é o clube, digitando o nome dentro da janela. A cada
  resposta errada o jogo libera uma dica nova (continente, país,
  campeonato, cidade, apelido, cores e ano de fundação).

REGRAS
  - Cada partida tem 10 rodadas (um clube por rodada).
  - Existem 3 níveis: Fácil, Médio e Difícil (mais pontos, menos dicas
    e menos tentativas à medida que o nível sobe).
  - Acertou: ganha os pontos do nível.
  - Errou: perde 3 pontos (nunca fica abaixo de zero), gasta uma
    tentativa e libera uma nova dica.
  - Botão de dica (lâmpada ou tecla TAB): revela uma dica extra e tira
    4 pontos (nunca fica abaixo de zero), sem gastar tentativa.
  - Acabaram as tentativas: o clube é revelado e a próxima rodada começa.
  - Ao final, o resultado é salvo no arquivo historico.txt e pode ser
    consultado no menu (Ranking e histórico).

COMO RODAR
  1) pip install pygame
  2) python quiz_escudos_pygame.py

IMAGENS DOS ESCUDOS
  Coloque as imagens na pasta "escudos" (ao lado deste arquivo). O nome
  do arquivo é o nome do clube em minúsculas, sem acento e com "_" no
  lugar de espaços e hífens (ex.: sao_paulo.png, paris_saint_germain.png).
  Se alguma imagem não existir, o jogo mostra um escudo genérico com as
  cores do clube e continua funcionando.

CONTEÚDOS OBRIGATÓRIOS E ONDE APARECEM
  if / elif / else .... tratamento de eventos, conferência da resposta
  while ............... laço principal de cada tela e validação de entradas
  for ................. rodadas da partida, desenho das dicas, leitura do arquivo
  listas .............. "aceitos" de cada clube, clubes sorteados, histórico
  tuplas .............. cores dos clubes, ordem das dicas, EXTENSOES,
                        retorno (valido, nome) de validar_nome()
  dicionários ......... CLUBES, NIVEIS, ROTULOS_DICAS, "partida"
  funções ............. todas as funções definidas com def
  arquivos (.txt) ..... salvar_historico() e carregar_historico()
"""

import math
import os
import random
import sys
import unicodedata
from datetime import datetime

import pygame

# --------------------------------------------------------------
# CONFIGURAÇÕES
# --------------------------------------------------------------
LARGURA, ALTURA = 960, 680
FPS = 60

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
PASTA_ESCUDOS = os.path.join(PASTA_BASE, "escudos")
ARQUIVO_HISTORICO = os.path.join(PASTA_BASE, "historico.txt")

EXTENSOES = (".png", ".jpg", ".jpeg", ".webp")   # TUPLA de formatos aceitos
TECLAS_ENTER = (pygame.K_RETURN, pygame.K_KP_ENTER)

RODADAS_POR_PARTIDA = 10
PONTOS_POR_ERRO = 3
PONTOS_POR_DICA = 4     # desconto ao pedir uma dica extra
LIMITE_NOME = 15        # máximo de caracteres do nome do jogador
LIMITE_RESPOSTA = 30    # máximo de caracteres da resposta digitada

TAMANHO_ESCUDO = 270

# Cores da interface (R, G, B)
FUNDO = (16, 48, 36)
PAINEL = (10, 30, 22)
BORDA = (60, 120, 90)
TEXTO = (240, 240, 240)
CINZA = (150, 170, 160)
AMARELO = (255, 210, 60)
VERDE = (80, 210, 120)
VERMELHO = (240, 90, 90)
BOTAO = (30, 90, 65)
BOTAO_SOBRE = (45, 125, 90)

# Dicionário: nome da cor (usado nos clubes) -> cor RGB do escudo genérico
COR_RGB = {
    "vermelho": (200, 30, 40),
    "preto": (25, 25, 25),
    "branco": (240, 240, 240),
    "verde": (20, 130, 60),
    "azul": (30, 80, 190),
    "grená": (120, 20, 45),
    "amarelo": (245, 200, 30),
    "dourado": (200, 160, 40),
    "rosa": (240, 120, 170),
    "azul-marinho": (20, 35, 90),
    "bordô": (120, 20, 45),
    "azul claro": (100, 160, 230),
}

# Dicionário: tradução da chave da dica para o texto mostrado ao jogador
ROTULOS_DICAS = {
    "continente": "Continente",
    "pais": "País",
    "campeonato": "Campeonato",
    "cidade": "Cidade",
    "apelido": "Apelido",
    "cores": "Cores do escudo",
    "fundacao": "Ano de fundação",
}

# Dicionário com a configuração de cada nível.
# "ordem_dicas" é uma TUPLA (a ordem em que as dicas aparecem não muda).
NIVEIS = {
    1: {
        "nome": "Fácil",
        "dicas_iniciais": 3,
        "tentativas": 3,
        "pontos_base": 10,
        "ordem_dicas": ("continente", "pais", "campeonato", "cidade",
                        "apelido", "cores", "fundacao"),
    },
    2: {
        "nome": "Médio",
        "dicas_iniciais": 3,
        "tentativas": 3,
        "pontos_base": 15,
        "ordem_dicas": ("continente", "pais", "campeonato", "cidade",
                        "apelido", "cores", "fundacao"),
    },
    3: {
        "nome": "Difícil",
        "dicas_iniciais": 3,
        "tentativas": 2,
        "pontos_base": 20,
        "ordem_dicas": ("continente", "pais", "campeonato", "fundacao",
                        "cores", "cidade", "apelido"),
    },
}

# Textos que se repetem muito (deixa o dicionário de clubes mais curto)
AM_SUL = "América do Sul"
EUROPA = "Europa"
AFRICA = "África"
ASIA = "Ásia"
AM_NORTE = "América do Norte, Central e Caribe"
OCEANIA = "Oceania"

BRASILEIRAO = "Campeonato Brasileiro (Brasileirão)"
INGLES = "Campeonato Inglês (Premier League)"
ESPANHOL = "Campeonato Espanhol (La Liga)"
ITALIANO = "Campeonato Italiano (Serie A)"
ALEMAO = "Campeonato Alemão (Bundesliga)"
FRANCES = "Campeonato Francês (Ligue 1)"

# --------------------------------------------------------------
# BASE DE DADOS DOS CLUBES
# Cada clube é um DICIONÁRIO. As cores ficam em uma TUPLA.
# "aceitos" é uma LISTA de formas de escrever o nome que o jogo
# aceita como resposta certa.
# --------------------------------------------------------------
CLUBES = {
    "Flamengo": {
        "nivel": 1,
        "aceitos": ["flamengo", "cr flamengo", "mengao"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Rio de Janeiro (RJ)", "apelido": "Mengão",
        "cores": ("vermelho", "preto"), "fundacao": 1895,
    },
    "Corinthians": {
        "nivel": 1,
        "aceitos": ["corinthians", "sc corinthians", "timao"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "São Paulo (SP)", "apelido": "Timão",
        "cores": ("preto", "branco"), "fundacao": 1910,
    },
    "Palmeiras": {
        "nivel": 1,
        "aceitos": ["palmeiras", "se palmeiras", "verdao"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "São Paulo (SP)", "apelido": "Verdão",
        "cores": ("verde", "branco"), "fundacao": 1914,
    },
    "São Paulo": {
        "nivel": 1,
        "aceitos": ["sao paulo", "sao paulo fc", "spfc"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "São Paulo (SP)", "apelido": "Tricolor Paulista",
        "cores": ("vermelho", "branco", "preto"), "fundacao": 1930,
    },
    "Santos": {
        "nivel": 1,
        "aceitos": ["santos", "santos fc"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Santos (SP)", "apelido": "Peixe",
        "cores": ("branco", "preto"), "fundacao": 1912,
    },
    "Grêmio": {
        "nivel": 1,
        "aceitos": ["gremio", "gremio fbpa"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Porto Alegre (RS)", "apelido": "Imortal Tricolor",
        "cores": ("azul", "preto", "branco"), "fundacao": 1903,
    },
    "Internacional": {
        "nivel": 1,
        "aceitos": ["internacional", "inter", "sc internacional"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Porto Alegre (RS)", "apelido": "Colorado",
        "cores": ("vermelho", "branco"), "fundacao": 1909,
    },
    "Cruzeiro": {
        "nivel": 1,
        "aceitos": ["cruzeiro", "cruzeiro ec"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Belo Horizonte (MG)", "apelido": "Raposa",
        "cores": ("azul", "branco"), "fundacao": 1921,
    },
    "Atlético Mineiro": {
        "nivel": 1,
        "aceitos": ["atletico mineiro", "atletico mg", "atletico", "galo",
                    "clube atletico mineiro"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Belo Horizonte (MG)", "apelido": "Galo",
        "cores": ("preto", "branco"), "fundacao": 1908,
    },
    "Vasco da Gama": {
        "nivel": 1,
        "aceitos": ["vasco da gama", "vasco", "cr vasco da gama"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Rio de Janeiro (RJ)", "apelido": "Gigante da Colina",
        "cores": ("preto", "branco"), "fundacao": 1898,
    },
    "Fluminense": {
        "nivel": 1,
        "aceitos": ["fluminense", "fluminense fc", "flu"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Rio de Janeiro (RJ)", "apelido": "Tricolor das Laranjeiras",
        "cores": ("grená", "verde", "branco"), "fundacao": 1902,
    },
    "Paris Saint-Germain": {
        "nivel": 1,
        "aceitos": ["paris saint germain", "psg", "paris saint-germain"],
        "continente": EUROPA, "pais": "França", "campeonato": FRANCES,
        "cidade": "Paris", "apelido": "PSG",
        "cores": ("azul", "vermelho", "branco"), "fundacao": 1970,
    },
    "Barcelona": {
        "nivel": 1,
        "aceitos": ["barcelona", "barca", "fc barcelona", "fcb"],
        "continente": EUROPA, "pais": "Espanha", "campeonato": ESPANHOL,
        "cidade": "Barcelona", "apelido": "Barça",
        "cores": ("azul", "grená"), "fundacao": 1899,
    },
    "Real Madrid": {
        "nivel": 1,
        "aceitos": ["real madrid", "madrid", "realmadrid", "real"],
        "continente": EUROPA, "pais": "Espanha", "campeonato": ESPANHOL,
        "cidade": "Madrid", "apelido": "Merengues",
        "cores": ("branco",), "fundacao": 1902,
    },
    "Boca Juniors": {
        "nivel": 1,
        "aceitos": ["boca juniors", "boca", "boca junior", "boca jrs"],
        "continente": AM_SUL, "pais": "Argentina",
        "campeonato": "Campeonato Argentino",
        "cidade": "Buenos Aires", "apelido": "Xeneizes",
        "cores": ("azul", "amarelo"), "fundacao": 1905,
    },
    "River Plate": {
        "nivel": 1,
        "aceitos": ["river plate", "river", "river plata", "riverplate"],
        "continente": AM_SUL, "pais": "Argentina",
        "campeonato": "Campeonato Argentino",
        "cidade": "Buenos Aires", "apelido": "Millonarios",
        "cores": ("branco", "vermelho"), "fundacao": 1901,
    },
    "Liverpool": {
        "nivel": 1,
        "aceitos": ["liverpool", "liverpool fc", "reds"],
        "continente": EUROPA, "pais": "Inglaterra", "campeonato": INGLES,
        "cidade": "Liverpool", "apelido": "Reds",
        "cores": ("vermelho",), "fundacao": 1892,
    },
    "Bayern de Munique": {
        "nivel": 1,
        "aceitos": ["bayern de munique", "bayern", "bayern munich", "fc bayern"],
        "continente": EUROPA, "pais": "Alemanha", "campeonato": ALEMAO,
        "cidade": "Munique", "apelido": "Gigante da Baviera",
        "cores": ("vermelho", "branco"), "fundacao": 1900,
    },
    "Arsenal": {
        "nivel": 1,
        "aceitos": ["arsenal", "arsenal fc", "gunners"],
        "continente": EUROPA, "pais": "Inglaterra", "campeonato": INGLES,
        "cidade": "Londres", "apelido": "Gunners",
        "cores": ("vermelho", "branco"), "fundacao": 1886,
    },
    "Manchester City": {
        "nivel": 1,
        "aceitos": ["manchester city", "man city", "city", "mancity"],
        "continente": EUROPA, "pais": "Inglaterra", "campeonato": INGLES,
        "cidade": "Manchester", "apelido": "Citizens",
        "cores": ("azul", "branco"), "fundacao": 1880,
    },
    "Borussia Dortmund": {
        "nivel": 1,
        "aceitos": ["borussia dortmund", "dortmund", "bvb", "borussia"],
        "continente": EUROPA, "pais": "Alemanha", "campeonato": ALEMAO,
        "cidade": "Dortmund", "apelido": "Aurinegros",
        "cores": ("amarelo", "preto"), "fundacao": 1909,
    },
    "Como": {
        "nivel": 2,
        "aceitos": ["como", "como 1907", "como fc", "lariani"],
        "continente": EUROPA, "pais": "Itália", "campeonato": ITALIANO,
        "cidade": "Como", "apelido": "Lariani",
        "cores": ("azul", "branco"), "fundacao": 1907,
    },
    "Real Betis": {
        "nivel": 2,
        "aceitos": ["real betis", "betis", "real betis balompie",
                    "verdiblancos"],
        "continente": EUROPA, "pais": "Espanha", "campeonato": ESPANHOL,
        "cidade": "Sevilha", "apelido": "Verdiblancos",
        "cores": ("verde", "branco"), "fundacao": 1907,
    },
    "Sporting": {
        "nivel": 2,
        "aceitos": ["sporting", "sporting cp", "sporting lisboa",
                    "sporting de lisboa", "sporting clube de portugal"],
        "continente": EUROPA, "pais": "Portugal",
        "campeonato": "Campeonato Português",
        "cidade": "Lisboa", "apelido": "Leões",
        "cores": ("verde", "branco"), "fundacao": 1906,
    },
    "Club Brugge": {
        "nivel": 2,
        "aceitos": ["club brugge", "brugge", "club bruges", "bruges",
                    "club brugge kv"],
        "continente": EUROPA, "pais": "Bélgica",
        "campeonato": "Campeonato Belga",
        "cidade": "Bruges", "apelido": "Blauw-Zwart",
        "cores": ("azul", "preto"), "fundacao": 1891,
    },
    "Athletico Paranaense": {
        "nivel": 2,
        "aceitos": ["athletico paranaense", "athletico", "athletico pr",
                    "atletico paranaense", "atletico pr", "furacao"],
        "continente": AM_SUL, "pais": "Brasil", "campeonato": BRASILEIRAO,
        "cidade": "Curitiba (PR)", "apelido": "Furacão",
        "cores": ("vermelho", "preto"), "fundacao": 1924,
    },
    "Peñarol": {
        "nivel": 2,
        "aceitos": ["penarol", "ca penarol"],
        "continente": AM_SUL, "pais": "Uruguai",
        "campeonato": "Campeonato Uruguaio",
        "cidade": "Montevidéu", "apelido": "Carboneros",
        "cores": ("amarelo", "preto"), "fundacao": 1891,
    },
    "Manchester United": {
        "nivel": 2,
        "aceitos": ["manchester united", "man united", "man utd", "united"],
        "continente": EUROPA, "pais": "Inglaterra", "campeonato": INGLES,
        "cidade": "Manchester", "apelido": "Red Devils",
        "cores": ("vermelho", "branco", "preto"), "fundacao": 1878,
    },
    "Juventus": {
        "nivel": 2,
        "aceitos": ["juventus", "juve"],
        "continente": EUROPA, "pais": "Itália", "campeonato": ITALIANO,
        "cidade": "Turim", "apelido": "Velha Senhora",
        "cores": ("preto", "branco"), "fundacao": 1897,
    },
    "Al Nassr": {
        "nivel": 2,
        "aceitos": ["al nassr", "al-nassr", "al nassr fc", "nassr"],
        "continente": ASIA, "pais": "Arábia Saudita",
        "campeonato": "Campeonato Saudita",
        "cidade": "Riad", "apelido": "Al-Alami",
        "cores": ("amarelo", "azul"), "fundacao": 1955,
    },
    "Al Hilal": {
        "nivel": 2,
        "aceitos": ["al hilal", "al-hilal", "al hilal saudi", "hilal"],
        "continente": ASIA, "pais": "Arábia Saudita",
        "campeonato": "Campeonato Saudita",
        "cidade": "Riad", "apelido": "Blue Waves",
        "cores": ("azul", "branco"), "fundacao": 1957,
    },
    "Inter Miami": {
        "nivel": 2,
        "aceitos": ["inter miami", "inter miami cf", "miami"],
        "continente": AM_NORTE, "pais": "Estados Unidos", "campeonato": "MLS",
        "cidade": "Miami", "apelido": "Herons",
        "cores": ("rosa", "preto"), "fundacao": 2018,
    },
    "Ajax": {
        "nivel": 2,
        "aceitos": ["ajax", "ajax amsterdam", "afc ajax"],
        "continente": EUROPA, "pais": "Holanda",
        "campeonato": "Campeonato Holandês",
        "cidade": "Amsterdã", "apelido": "Godenzonen",
        "cores": ("vermelho", "branco"), "fundacao": 1900,
    },
    "Milan": {
        "nivel": 2,
        "aceitos": ["milan", "ac milan", "milan ac"],
        "continente": EUROPA, "pais": "Itália", "campeonato": ITALIANO,
        "cidade": "Milão", "apelido": "Rossoneri",
        "cores": ("vermelho", "preto"), "fundacao": 1899,
    },
    "Inter de Milão": {
        "nivel": 2,
        "aceitos": ["inter de milao", "inter milao", "inter",
                    "internazionale", "inter milan"],
        "continente": EUROPA, "pais": "Itália", "campeonato": ITALIANO,
        "cidade": "Milão", "apelido": "Nerazzurri",
        "cores": ("azul", "preto"), "fundacao": 1908,
    },
    "Aston Villa": {
        "nivel": 2,
        "aceitos": ["aston villa", "aston villa fc", "villa"],
        "continente": EUROPA, "pais": "Inglaterra", "campeonato": INGLES,
        "cidade": "Birmingham", "apelido": "Villans",
        "cores": ("bordô", "azul claro"), "fundacao": 1874,
    },
    "Roma": {
        "nivel": 2,
        "aceitos": ["roma", "as roma", "roma fc"],
        "continente": EUROPA, "pais": "Itália", "campeonato": ITALIANO,
        "cidade": "Roma", "apelido": "Giallorossi",
        "cores": ("vermelho", "amarelo"), "fundacao": 1927,
    },
    "Lyon": {
        "nivel": 2,
        "aceitos": ["lyon", "olympique lyonnais", "ol"],
        "continente": EUROPA, "pais": "França", "campeonato": FRANCES,
        "cidade": "Lyon", "apelido": "Les Gones",
        "cores": ("azul", "vermelho", "branco"), "fundacao": 1950,
    },
    "Real Sociedad": {
        "nivel": 2,
        "aceitos": ["real sociedad", "real sociedad de san sebastian",
                    "real sociedad san sebastian", "la real"],
        "continente": EUROPA, "pais": "Espanha", "campeonato": ESPANHOL,
        "cidade": "San Sebastián", "apelido": "Txuri-Urdin",
        "cores": ("azul", "branco"), "fundacao": 1909,
    },
    "Al Ahly": {
        "nivel": 3,
        "aceitos": ["al ahly", "alahly", "al ahli"],
        "continente": AFRICA, "pais": "Egito",
        "campeonato": "Campeonato Egípcio",
        "cidade": "Cairo", "apelido": "Diabos Vermelhos",
        "cores": ("vermelho", "branco"), "fundacao": 1907,
    },
    "Kaizer Chiefs": {
        "nivel": 3,
        "aceitos": ["kaizer chiefs", "kaiser chiefs", "chiefs"],
        "continente": AFRICA, "pais": "África do Sul",
        "campeonato": "Premier Soccer League",
        "cidade": "Joanesburgo", "apelido": "Amakhosi",
        "cores": ("dourado", "preto"), "fundacao": 1970,
    },
    "Urawa Red Diamonds": {
        "nivel": 3,
        "aceitos": ["urawa red diamonds", "urawa reds", "urawa"],
        "continente": ASIA, "pais": "Japão",
        "campeonato": "J1 League",
        "cidade": "Saitama", "apelido": "Reds",
        "cores": ("vermelho",), "fundacao": 1950,
    },
    "Galatasaray": {
        "nivel": 3,
        "aceitos": ["galatasaray", "gala"],
        "continente": EUROPA, "pais": "Turquia",
        "campeonato": "Süper Lig",
        "cidade": "Istambul", "apelido": "Cimbom",
        "cores": ("amarelo", "vermelho"), "fundacao": 1905,
    },
    "Benfica": {
        "nivel": 3,
        "aceitos": ["benfica", "sl benfica"],
        "continente": EUROPA, "pais": "Portugal",
        "campeonato": "Campeonato Português",
        "cidade": "Lisboa", "apelido": "Águias",
        "cores": ("vermelho", "branco"), "fundacao": 1904,
    },
    "Club América": {
        "nivel": 3,
        "aceitos": ["club america", "america", "america do mexico",
                    "america mexico"],
        "continente": AM_NORTE, "pais": "México",
        "campeonato": "Liga MX",
        "cidade": "Cidade do México", "apelido": "Águias",
        "cores": ("amarelo", "azul"), "fundacao": 1916,
    },
    "Colo-Colo": {
        "nivel": 3,
        "aceitos": ["colo colo", "colocolo"],
        "continente": AM_SUL, "pais": "Chile",
        "campeonato": "Campeonato Chileno",
        "cidade": "Santiago", "apelido": "Cacique",
        "cores": ("branco", "preto"), "fundacao": 1925,
    },
    "Auckland City": {
        "nivel": 3,
        "aceitos": ["auckland city", "auckland", "auckland city fc"],
        "continente": OCEANIA, "pais": "Nova Zelândia",
        "campeonato": "Campeonato Neozelandês",
        "cidade": "Auckland", "apelido": "Navy Blues",
        "cores": ("azul-marinho",), "fundacao": 2004,
    },
    "Olimpia": {
        "nivel": 3,
        "aceitos": ["olimpia", "club olimpia"],
        "continente": AM_SUL, "pais": "Paraguai",
        "campeonato": "Campeonato Paraguaio",
        "cidade": "Assunção", "apelido": "Decano",
        "cores": ("branco", "preto"), "fundacao": 1902,
    },
    "Monaco FC": {
        "nivel": 3,
        "aceitos": ["monaco", "monaco fc", "as monaco", "asm"],
        "continente": EUROPA, "pais": "Mônaco",
        "campeonato": FRANCES,
        "cidade": "Mônaco", "apelido": "Les Monégasques",
        "cores": ("vermelho", "branco"), "fundacao": 1924,
    },
    "Lanús": {
        "nivel": 3,
        "aceitos": ["lanus", "lanús", "club lanus", "lanus fc"],
        "continente": AM_SUL, "pais": "Argentina",
        "campeonato": "Campeonato Argentino",
        "cidade": "Lanús", "apelido": "Granate",
        "cores": ("bordô", "branco"), "fundacao": 1915,
    },
}


# ==============================================================
# FUNÇÕES DE DADOS (texto, imagens, sorteio e arquivo)
# ==============================================================
def normalizar(texto):
    """Tira acentos, deixa em minúsculas, troca hífen e ponto por espaço
    e remove espaços extras. Assim 'Grêmio', 'gremio' e ' GRÊMIO ' viram
    'gremio' e 'Colo-Colo' vira 'colo colo'."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    sem_acento = "".join(c for c in texto if not unicodedata.combining(c))
    sem_acento = sem_acento.replace("-", " ").replace(".", " ")
    return " ".join(sem_acento.split())


def nome_base_escudo(nome_clube):
    """'São Paulo' -> 'sao_paulo' (nome do arquivo sem a extensão)."""
    return normalizar(nome_clube).replace(" ", "_")


def achar_arquivo_escudo(nome_clube):
    """Procura a imagem do escudo na pasta 'escudos'.
    Devolve o caminho do arquivo ou None se não encontrar."""
    base = nome_base_escudo(nome_clube)
    for extensao in EXTENSOES:
        caminho = os.path.join(PASTA_ESCUDOS, base + extensao)
        if os.path.isfile(caminho):
            return caminho
    return None


def carregar_escudo(nome_clube):
    """Carrega a imagem do escudo mantendo a proporção (sem esticar).
    Devolve None se a imagem não existir ou estiver com problema."""
    caminho = achar_arquivo_escudo(nome_clube)
    if caminho is None:
        return None
    try:
        imagem = pygame.image.load(caminho).convert_alpha()
    except pygame.error as erro:
        print(f"Erro ao carregar {caminho}: {erro}")
        return None
    largura, altura = imagem.get_size()
    escala = TAMANHO_ESCUDO / max(largura, altura)
    novo_tamanho = (max(1, int(largura * escala)),
                    max(1, int(altura * escala)))
    return pygame.transform.smoothscale(imagem, novo_tamanho)


def carregar_todos_escudos():
    """Carrega todos os escudos de uma vez.
    Devolve uma TUPLA: (dicionário de imagens, lista dos que faltam)."""
    imagens = {}
    faltando = []
    for nome in CLUBES:
        imagem = carregar_escudo(nome)
        if imagem is None:
            faltando.append(nome)
        else:
            imagens[nome] = imagem

    if len(faltando) > 0:
        print(f"Atenção: {len(faltando)} escudo(s) sem imagem na pasta:")
        print(f"  {PASTA_ESCUDOS}")
        print("O jogo usa um escudo genérico no lugar. Arquivos esperados:")
        for nome in faltando:
            print(f"  - {nome_base_escudo(nome)}.png")
    return imagens, faltando


def sortear_clubes(nivel, quantidade):
    """Devolve uma LISTA com os nomes de clubes sorteados do nível."""
    nomes = []
    for nome, dados in CLUBES.items():
        if dados["nivel"] == nivel:
            nomes.append(nome)
    return random.sample(nomes, min(quantidade, len(nomes)))


def validar_nome(texto):
    """Confere o nome digitado.
    Devolve uma TUPLA: (valido, nome_ou_mensagem_de_erro)."""
    nome = texto.strip()
    if len(nome) == 0:
        return False, "Você não digitou nada. Digite seu nome."
    if len(nome) > LIMITE_NOME:
        return False, f"Nome muito grande! Use até {LIMITE_NOME} caracteres."
    return True, nome.replace(";", ",")   # ';' separa os campos do arquivo


def salvar_historico(partida):
    """Grava uma linha no historico.txt (modo 'a' = acrescentar).
    Formato: data;jogador;nivel;pontos;acertos/rodadas
    Devolve True se salvou e False se ocorreu algum erro."""
    data = datetime.now().strftime("%d/%m/%Y %H:%M")
    nivel = NIVEIS[partida["nivel"]]["nome"]
    linha = (f"{data};{partida['jogador']};{nivel};{partida['pontos']};"
             f"{partida['acertos']}/{RODADAS_POR_PARTIDA}\n")
    try:
        with open(ARQUIVO_HISTORICO, "a", encoding="utf-8") as arquivo:
            arquivo.write(linha)
        return True
    except OSError:
        return False


def carregar_historico():
    """Lê o historico.txt e devolve uma LISTA de dicionários.
    Linhas com formato errado são ignoradas (o programa não quebra)."""
    historico = []
    try:
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                partes = linha.strip().split(";")
                if len(partes) != 5:
                    continue   # linha fora do formato
                try:
                    pontos = int(partes[3])
                except ValueError:
                    continue   # pontos inválidos
                historico.append({
                    "data": partes[0],
                    "jogador": partes[1],
                    "nivel": partes[2],
                    "pontos": pontos,
                    "acertos": partes[4],
                })
    except (FileNotFoundError, OSError):
        pass   # ainda não existe histórico: devolve lista vazia
    return historico


def pegar_pontos(partida):
    """Função usada para ordenar o ranking pela pontuação."""
    return partida["pontos"]


# ==============================================================
# PYGAME: JANELA, FONTES E ESCUDOS
# ==============================================================
pygame.init()
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Quiz dos Escudos")
relogio = pygame.time.Clock()

fontes = {}   # guarda as fontes já criadas (evita criar a cada quadro)
imagens_escudos, escudos_faltando = carregar_todos_escudos()


def encerrar_programa():
    """Fecha o Pygame e encerra o programa com segurança."""
    pygame.quit()
    sys.exit()


def atualizar_tela():
    pygame.display.flip()
    relogio.tick(FPS)


def clicou(evento, retangulo):
    """True se o evento é um clique do botão esquerdo dentro do retângulo."""
    return (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
            and retangulo.collidepoint(evento.pos))


def apertou(evento, teclas):
    """True se o evento é o aperto de uma das teclas da TUPLA 'teclas'."""
    return evento.type == pygame.KEYDOWN and evento.key in teclas


def atualizar_texto(texto, evento, limite):
    """Atualiza o texto digitado a partir de um evento do Pygame.
    Só aceita caracteres imprimíveis e respeita o limite de tamanho."""
    if evento.type == pygame.TEXTINPUT:
        for letra in evento.text:
            if letra.isprintable() and len(texto) < limite:
                texto += letra
    elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_BACKSPACE:
        texto = texto[:-1]
    return texto


# --------------------------------------------------------------
# DESENHO
# --------------------------------------------------------------
def obter_fonte(tamanho, negrito=False):
    chave = (tamanho, negrito)
    if chave not in fontes:
        fontes[chave] = pygame.font.SysFont("arial,helvetica,dejavusans",
                                            tamanho, bold=negrito)
    return fontes[chave]


def desenhar_texto(texto, tamanho, cor, x, y, negrito=False,
                   alinhar="esq", largura_max=None):
    """Escreve um texto na tela. Se 'largura_max' for informada, a letra
    diminui até o texto caber."""
    texto = str(texto)
    if texto == "":
        return
    if largura_max is not None:
        while (tamanho > 12 and
               obter_fonte(tamanho, negrito).size(texto)[0] > largura_max):
            tamanho -= 1
    imagem = obter_fonte(tamanho, negrito).render(texto, True, cor)
    ret = imagem.get_rect()
    if alinhar == "centro":
        ret.midtop = (x, y)
    elif alinhar == "dir":
        ret.topright = (x, y)
    elif alinhar == "meio":
        ret.center = (x, y)
    elif alinhar == "meio_esq":
        ret.midleft = (x, y)
    else:
        ret.topleft = (x, y)
    tela.blit(imagem, ret)


def desenhar_painel(retangulo):
    pygame.draw.rect(tela, PAINEL, retangulo, border_radius=16)
    pygame.draw.rect(tela, BORDA, retangulo, 2, border_radius=16)


def desenhar_botao(texto, retangulo, mouse, tamanho=24):
    cor = BOTAO_SOBRE if retangulo.collidepoint(mouse) else BOTAO
    pygame.draw.rect(tela, cor, retangulo, border_radius=12)
    pygame.draw.rect(tela, BORDA, retangulo, 2, border_radius=12)
    desenhar_texto(texto, tamanho, TEXTO, retangulo.centerx,
                   retangulo.centery, negrito=True, alinhar="meio",
                   largura_max=retangulo.w - 24)


def desenhar_lampada(centro, tamanho, cor):
    """Desenha um ícone de lâmpada (bulbo, raios de luz e rosca)."""
    cx, cy = centro
    r = int(tamanho * 0.30)                   # raio do bulbo
    bx, by = cx, cy - int(tamanho * 0.12)     # centro do bulbo
    escura = tuple(int(c * 0.6) for c in cor)

    # raios de luz ao redor da parte de cima do bulbo
    for graus in (-180, -135, -90, -45, 0):
        angulo = math.radians(graus)
        inicio = (int(bx + math.cos(angulo) * (r + 5)),
                  int(by + math.sin(angulo) * (r + 5)))
        fim = (int(bx + math.cos(angulo) * (r + 11)),
               int(by + math.sin(angulo) * (r + 11)))
        pygame.draw.line(tela, cor, inicio, fim, 3)

    pygame.draw.circle(tela, cor, (bx, by), r)             # bulbo
    pescoco = [(bx - int(r * 0.62), by + int(r * 0.7)),
               (bx + int(r * 0.62), by + int(r * 0.7)),
               (bx + int(r * 0.45), by + int(r * 1.55)),
               (bx - int(r * 0.45), by + int(r * 1.55))]
    pygame.draw.polygon(tela, cor, pescoco)                # pescoço
    for i, largura in enumerate((1.0, 0.7)):               # rosca da lâmpada
        metade = int(r * largura / 2 * 1.0)
        pygame.draw.rect(tela, escura,
                         (bx - metade, by + int(r * 1.65) + i * 6,
                          metade * 2, 4), border_radius=2)
    pygame.draw.circle(tela, (255, 255, 255),              # brilho do bulbo
                       (bx - int(r * 0.35), by - int(r * 0.35)),
                       max(2, r // 5))


def desenhar_botao_dica(retangulo, mouse, ativo=True):
    """Botão de dica com ícone de lâmpada. Fica cinza quando todas as
    dicas já foram reveladas."""
    if ativo:
        cor_fundo = BOTAO_SOBRE if retangulo.collidepoint(mouse) else BOTAO
        cor_texto, cor_icone = TEXTO, AMARELO
    else:
        cor_fundo, cor_texto, cor_icone = (22, 50, 40), CINZA, (110, 125, 118)
    pygame.draw.rect(tela, cor_fundo, retangulo, border_radius=12)
    pygame.draw.rect(tela, BORDA, retangulo, 2, border_radius=12)
    desenhar_lampada((retangulo.centerx, retangulo.y + 36), 44, cor_icone)
    desenhar_texto("Dica (TAB)", 22, cor_texto, retangulo.centerx,
                   retangulo.y + 60, negrito=True, alinhar="centro")
    desenhar_texto(f"-{PONTOS_POR_DICA} pontos", 18, cor_texto,
                   retangulo.centerx, retangulo.y + 87, alinhar="centro")


def desenhar_caixa_texto(retangulo, texto, tamanho=28):
    """Caixa onde o jogador digita (com cursor piscando)."""
    pygame.draw.rect(tela, (245, 245, 245), retangulo, border_radius=10)
    pygame.draw.rect(tela, AMARELO, retangulo, 3, border_radius=10)
    cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
    desenhar_texto(texto + cursor, tamanho, (20, 20, 20), retangulo.x + 14,
                   retangulo.centery, alinhar="meio_esq",
                   largura_max=retangulo.w - 28)


def desenhar_cabecalho(esquerda, direita=""):
    pygame.draw.rect(tela, PAINEL, (0, 0, LARGURA, 64))
    pygame.draw.line(tela, BORDA, (0, 64), (LARGURA, 64), 2)
    desenhar_texto(esquerda, 26, AMARELO, 30, 16, negrito=True)
    desenhar_texto(direita, 26, TEXTO, LARGURA - 30, 16, alinhar="dir")


def desenhar_escudo_generico(nome_clube, centro):
    """Escudo genérico (usado quando a imagem não existe): quadrado com
    as cores do clube e uma interrogação."""
    clube = CLUBES[nome_clube]
    cores = [COR_RGB.get(c, (100, 100, 100)) for c in clube["cores"]]
    area = pygame.Rect(0, 0, TAMANHO_ESCUDO - 20, TAMANHO_ESCUDO - 20)
    area.center = centro
    pygame.draw.rect(tela, cores[0], area, border_radius=20)
    if len(cores) > 1:
        pygame.draw.rect(tela, cores[1], area.inflate(-30, -30),
                         border_radius=15)
    # a interrogação fica escura se o fundo for claro, e clara se for escuro
    fundo = cores[1] if len(cores) > 1 else cores[0]
    brilho = 0.30 * fundo[0] + 0.59 * fundo[1] + 0.11 * fundo[2]
    if brilho > 140:
        cor_simbolo, cor_sombra = (20, 20, 20), (255, 255, 255)
    else:
        cor_simbolo, cor_sombra = (255, 255, 255), (20, 20, 20)
    desenhar_texto("?", 120, cor_sombra, centro[0] + 3, centro[1] + 3,
                   negrito=True, alinhar="meio")
    desenhar_texto("?", 120, cor_simbolo, centro[0], centro[1],
                   negrito=True, alinhar="meio")


def desenhar_escudo(nome_clube, centro):
    """Mostra a imagem do escudo (ou o genérico, se não houver imagem)."""
    imagem = imagens_escudos.get(nome_clube)
    if imagem is not None:
        tela.blit(imagem, imagem.get_rect(center=centro))
    else:
        desenhar_escudo_generico(nome_clube, centro)


# ==============================================================
# TELAS
# ==============================================================
def tela_menu():
    """Menu inicial. Devolve 'jogar', 'instrucoes', 'historico' ou 'sair'."""
    opcoes = (
        ("[1]  Iniciar jogo", "jogar"),
        ("[2]  Instruções", "instrucoes"),
        ("[3]  Ranking e histórico", "historico"),
        ("[4]  Sair", "sair"),
    )
    botoes = [pygame.Rect(270, 210 + i * 86, 420, 66)
              for i in range(len(opcoes))]
    mensagem = ""

    while True:
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()

            for posicao in range(len(opcoes)):
                if clicou(evento, botoes[posicao]):
                    return opcoes[posicao][1]

            if evento.type == pygame.KEYDOWN:
                if evento.unicode in ("1", "2", "3", "4"):
                    return opcoes[int(evento.unicode) - 1][1]
                elif evento.key == pygame.K_ESCAPE:
                    return "sair"
                elif evento.unicode != "" and evento.unicode.isprintable():
                    mensagem = "Opção inválida! Digite 1, 2, 3 ou 4."

        tela.fill(FUNDO)
        desenhar_texto("QUIZ DOS ESCUDOS", 64, AMARELO, LARGURA // 2, 50,
                       negrito=True, alinhar="centro")
        desenhar_texto("Adivinhe o clube de futebol pelo escudo", 26, TEXTO,
                       LARGURA // 2, 130, alinhar="centro")
        for posicao, (texto, acao) in enumerate(opcoes):
            desenhar_botao(texto, botoes[posicao], mouse, 28)
        desenhar_texto(mensagem, 22, VERMELHO, LARGURA // 2, 565,
                       alinhar="centro")
        if len(escudos_faltando) > 0:
            desenhar_texto(f"{len(escudos_faltando)} escudo(s) sem imagem na "
                           f"pasta 'escudos': será usado um escudo genérico.",
                           18, AMARELO, LARGURA // 2, 635, alinhar="centro",
                           largura_max=900)
        atualizar_tela()


def tela_instrucoes():
    """Mostra o objetivo e as regras do jogo."""
    botao_voltar = pygame.Rect(380, 622, 200, 46)

    linhas = [
        "OBJETIVO: descobrir de qual clube de futebol é o escudo mostrado",
        "na tela, usando as dicas (continente, país, campeonato, cidade...).",
        "",
        f"Cada partida tem {RODADAS_POR_PARTIDA} rodadas (um clube por rodada).",
        "Níveis:",
    ]
    for config in NIVEIS.values():
        linhas.append(f"    {config['nome']}: {config['dicas_iniciais']} "
                      f"dica(s) no início, {config['tentativas']} "
                      f"tentativa(s), {config['pontos_base']} pontos por acerto")
    linhas += [
        "",
        "Digite o nome do clube e aperte ENTER (sem se preocupar com",
        "acentos ou letras maiúsculas).",
        f"Cada resposta errada tira {PONTOS_POR_ERRO} pontos (nunca abaixo de "
        f"zero), gasta uma tentativa",
        "e libera uma nova dica.",
        "Botão de dica (lâmpada) ou tecla TAB: mostra uma dica extra e",
        f"tira {PONTOS_POR_DICA} pontos (sem gastar tentativa).",
        "Acabaram as tentativas? O clube é revelado e a próxima rodada começa.",
        "No fim da partida, o resultado é salvo no arquivo historico.txt.",
        "Em 'Ranking e histórico' você consulta os resultados salvos.",
    ]

    while True:
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()
            if clicou(evento, botao_voltar):
                return
            if apertou(evento, TECLAS_ENTER + (pygame.K_ESCAPE, pygame.K_SPACE)):
                return

        tela.fill(FUNDO)
        desenhar_cabecalho("INSTRUÇÕES")
        desenhar_painel(pygame.Rect(30, 80, 900, 530))
        for i, linha in enumerate(linhas):
            desenhar_texto(linha, 22, TEXTO, 56, 98 + i * 28,
                           largura_max=850)
        desenhar_botao("Voltar (ESC)", botao_voltar, mouse, 22)
        atualizar_tela()


def tela_pedir_nome(nome_anterior=""):
    """Pede o nome do jogador (1 a 15 caracteres).
    Devolve o nome ou None se o jogador voltar ao menu."""
    texto = nome_anterior
    mensagem = ""
    botao_continuar = pygame.Rect(280, 400, 400, 60)
    botao_voltar = pygame.Rect(280, 480, 400, 60)

    while True:
        mouse = pygame.mouse.get_pos()
        confirmar = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()
            texto = atualizar_texto(texto, evento, LIMITE_NOME)
            if apertou(evento, TECLAS_ENTER) or clicou(evento, botao_continuar):
                confirmar = True
            if apertou(evento, (pygame.K_ESCAPE,)) or clicou(evento, botao_voltar):
                return None

        if confirmar:
            valido, resultado = validar_nome(texto)
            if valido:
                return resultado
            mensagem = resultado

        tela.fill(FUNDO)
        desenhar_cabecalho("NOVA PARTIDA")
        desenhar_texto("Digite seu nome (máx. 15 caracteres):", 32, TEXTO,
                       LARGURA // 2, 190, alinhar="centro")
        desenhar_caixa_texto(pygame.Rect(280, 250, 400, 64), texto, 30)
        desenhar_texto(mensagem, 22, VERMELHO, LARGURA // 2, 332,
                       alinhar="centro", largura_max=800)
        desenhar_botao("Continuar (ENTER)", botao_continuar, mouse, 26)
        desenhar_botao("Voltar (ESC)", botao_voltar, mouse, 26)
        atualizar_tela()


def tela_escolher_nivel(jogador):
    """Mostra os níveis. Devolve 1, 2 ou 3 (ou None se voltar ao menu)."""
    botoes = {}   # dicionário: número do nível -> retângulo do botão
    for numero in NIVEIS:
        botoes[numero] = pygame.Rect(180, 120 + (numero - 1) * 130, 600, 104)
    botao_voltar = pygame.Rect(380, 540, 200, 50)
    mensagem = ""

    while True:
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()

            for numero, retangulo in botoes.items():
                if clicou(evento, retangulo):
                    return numero
            if clicou(evento, botao_voltar):
                return None

            if evento.type == pygame.KEYDOWN:
                if evento.unicode in ("1", "2", "3"):
                    return int(evento.unicode)
                elif evento.key == pygame.K_ESCAPE:
                    return None
                elif evento.unicode != "" and evento.unicode.isprintable():
                    mensagem = "Opção inválida! Digite 1, 2 ou 3."

        tela.fill(FUNDO)
        desenhar_cabecalho("ESCOLHA O NÍVEL", jogador)
        for numero, config in NIVEIS.items():
            retangulo = botoes[numero]
            desenhar_botao("", retangulo, mouse)
            desenhar_texto(f"[{numero}]  {config['nome']}", 32, AMARELO,
                           retangulo.centerx, retangulo.y + 14, negrito=True,
                           alinhar="centro")
            desenhar_texto(f"{config['dicas_iniciais']} dica(s) no início  |  "
                           f"{config['tentativas']} tentativa(s)  |  "
                           f"{config['pontos_base']} pontos por acerto",
                           20, TEXTO, retangulo.centerx, retangulo.y + 62,
                           alinhar="centro", largura_max=560)
        desenhar_texto(mensagem, 22, VERMELHO, LARGURA // 2, 510,
                       alinhar="centro")
        desenhar_botao("Voltar (ESC)", botao_voltar, mouse, 22)
        atualizar_tela()


def jogar_rodada(partida, nome_clube):
    """Joga UMA rodada. Atualiza o dicionário 'partida' (pontos e acertos).
    Devolve 'acertou', 'errou' ou 'abandonou' (se apertar ESC)."""
    config = NIVEIS[partida["nivel"]]
    clube = CLUBES[nome_clube]
    aceitos = [normalizar(nome_clube)]
    for apelido in clube["aceitos"]:
        aceitos.append(normalizar(apelido))

    dicas_mostradas = config["dicas_iniciais"]
    tentativas = config["tentativas"]
    resposta_digitada = ""
    mensagem = "Digite o nome do clube e aperte ENTER."
    cor_mensagem = TEXTO
    resultado = ""
    botao_enviar = pygame.Rect(710, 470, 220, 64)
    botao_dica = pygame.Rect(710, 552, 220, 112)

    while resultado == "":
        mouse = pygame.mouse.get_pos()
        enviar = False
        quer_dica = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()
            resposta_digitada = atualizar_texto(resposta_digitada, evento,
                                                LIMITE_RESPOSTA)
            if apertou(evento, TECLAS_ENTER) or clicou(evento, botao_enviar):
                enviar = True
            if apertou(evento, (pygame.K_TAB,)) or clicou(evento, botao_dica):
                quer_dica = True
            if apertou(evento, (pygame.K_ESCAPE,)):
                return "abandonou"

        if quer_dica:
            if dicas_mostradas < len(config["ordem_dicas"]):
                dicas_mostradas += 1
                partida["pontos"] = max(0, partida["pontos"] - PONTOS_POR_DICA)
                mensagem = f"Dica revelada! (-{PONTOS_POR_DICA} pontos)"
                cor_mensagem = AMARELO
            else:
                mensagem = "Todas as dicas já foram reveladas."
                cor_mensagem = CINZA

        if enviar:
            if resposta_digitada.strip() == "":
                # entrada inválida: resposta vazia não gasta tentativa
                mensagem = "Você não digitou nada. Tente novamente."
                cor_mensagem = AMARELO
            elif normalizar(resposta_digitada) in aceitos:
                partida["pontos"] += config["pontos_base"]
                partida["acertos"] += 1
                resultado = "acertou"
            else:
                tentativas -= 1
                partida["pontos"] = max(0, partida["pontos"] - PONTOS_POR_ERRO)
                resposta_digitada = ""
                if tentativas <= 0:
                    resultado = "errou"
                elif dicas_mostradas < len(config["ordem_dicas"]):
                    dicas_mostradas += 1
                    mensagem = (f"Errou! Restam {tentativas} tentativa(s). "
                                f"Nova dica liberada!")
                    cor_mensagem = VERMELHO
                else:
                    mensagem = f"Errou! Restam {tentativas} tentativa(s)."
                    cor_mensagem = VERMELHO

        # ---------------- desenho da rodada ----------------
        tela.fill(FUNDO)
        desenhar_cabecalho(
            f"Rodada {partida['rodada']} de {RODADAS_POR_PARTIDA}"
            f"  |  Nível {config['nome']}",
            f"{partida['jogador']}  |  {partida['pontos']} pts")

        painel_escudo = pygame.Rect(30, 90, 320, 350)
        desenhar_painel(painel_escudo)
        desenhar_escudo(nome_clube, (painel_escudo.centerx,
                                     painel_escudo.y + 150))
        desenhar_texto("Que clube é este?", 24, AMARELO,
                       painel_escudo.centerx, painel_escudo.bottom - 42,
                       negrito=True, alinhar="centro")

        painel_dicas = pygame.Rect(370, 90, 560, 350)
        desenhar_painel(painel_dicas)
        desenhar_texto("DICAS", 24, AMARELO, painel_dicas.x + 24,
                       painel_dicas.y + 14, negrito=True)
        y = painel_dicas.y + 56
        for dica in config["ordem_dicas"][:dicas_mostradas]:
            valor = clube[dica]
            if dica == "cores":
                valor = ", ".join(valor)   # a tupla de cores vira texto
            desenhar_texto(ROTULOS_DICAS[dica] + ":", 19, CINZA,
                           painel_dicas.x + 24, y, negrito=True)
            desenhar_texto(valor, 22, TEXTO, painel_dicas.x + 210, y,
                           largura_max=painel_dicas.w - 234)
            y += 38

        desenhar_caixa_texto(pygame.Rect(30, 470, 660, 64), resposta_digitada)
        desenhar_botao("Enviar (ENTER)", botao_enviar, mouse, 22)
        desenhar_texto("Não precisa de acento nem de letras maiúsculas.", 18,
                       CINZA, 30, 546, largura_max=520)
        desenhar_texto(mensagem, 22, cor_mensagem, 30, 578,
                       largura_max=520)
        desenhar_texto(f"Tentativas restantes: {tentativas}   |   "
                       f"Erro: -{PONTOS_POR_ERRO} pts e nova dica", 18, CINZA,
                       30, 618, largura_max=520)
        desenhar_texto(f"Dica (botão ou TAB): -{PONTOS_POR_DICA} pts   |   "
                       f"ESC = abandonar partida", 18, CINZA, 30, 644,
                       largura_max=520)
        desenhar_botao_dica(botao_dica, mouse,
                            dicas_mostradas < len(config["ordem_dicas"]))
        atualizar_tela()

    return resultado


def tela_resultado_rodada(partida, nome_clube, acertou, variacao):
    """Mostra o escudo inteiro e se o jogador acertou ou errou."""
    clube = CLUBES[nome_clube]
    ultima = partida["rodada"] == RODADAS_POR_PARTIDA
    texto_botao = "Ver resultado (ENTER)" if ultima else "Próxima rodada (ENTER)"
    botao = pygame.Rect(600, 500, 330, 64)

    while True:
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()
            if clicou(evento, botao):
                return
            if apertou(evento, TECLAS_ENTER + (pygame.K_SPACE,)):
                return

        tela.fill(FUNDO)
        desenhar_cabecalho(
            f"Rodada {partida['rodada']} de {RODADAS_POR_PARTIDA}"
            f"  |  Nível {NIVEIS[partida['nivel']]['nome']}",
            f"{partida['jogador']}  |  {partida['pontos']} pts")

        painel_escudo = pygame.Rect(30, 90, 320, 350)
        desenhar_painel(painel_escudo)
        desenhar_escudo(nome_clube, painel_escudo.center)

        caixa = pygame.Rect(370, 90, 560, 350)
        desenhar_painel(caixa)
        if acertou:
            desenhar_texto("ACERTOU!", 48, VERDE, caixa.x + 28, caixa.y + 24,
                           negrito=True)
        else:
            desenhar_texto("ERROU!", 48, VERMELHO, caixa.x + 28,
                           caixa.y + 24, negrito=True)
            desenhar_texto("Acabaram as tentativas", 22, TEXTO,
                           caixa.right - 28, caixa.y + 62, alinhar="dir")
        desenhar_texto(f"{variacao:+d} ponto(s)", 30, AMARELO,
                       caixa.right - 28, caixa.y + 28, negrito=True,
                       alinhar="dir")
        desenhar_texto(f"O clube é o {nome_clube}", 34, TEXTO,
                       caixa.x + 28, caixa.y + 110, negrito=True,
                       largura_max=caixa.w - 56)
        desenhar_texto(f"{clube['pais']}  -  {clube['campeonato']}", 22,
                       CINZA, caixa.x + 28, caixa.y + 165,
                       largura_max=caixa.w - 56)
        desenhar_texto(f"Fundado em {clube['fundacao']}  |  "
                       f"Apelido: {clube['apelido']}", 22, TEXTO,
                       caixa.x + 28, caixa.y + 202,
                       largura_max=caixa.w - 56)
        desenhar_texto(f"PLACAR: {partida['pontos']} ponto(s)  |  "
                       f"{partida['acertos']} acerto(s) em "
                       f"{partida['rodada']} rodada(s)", 22, AMARELO,
                       caixa.x + 28, caixa.y + 290, negrito=True,
                       largura_max=caixa.w - 56)
        desenhar_botao(texto_botao, botao, mouse, 24)
        atualizar_tela()


def tela_fim_de_jogo(partida, salvou):
    """Mostra a pontuação final da partida."""
    config = NIVEIS[partida["nivel"]]
    maximo = config["pontos_base"] * RODADAS_POR_PARTIDA
    acertos = partida["acertos"]
    botao = pygame.Rect(350, 560, 260, 60)

    if acertos == RODADAS_POR_PARTIDA:
        frase = "PERFEITO! Você é um craque dos escudos!"
    elif acertos / RODADAS_POR_PARTIDA >= 0.6:
        frase = "Muito bem! Você conhece bastante de futebol!"
    elif acertos >= 1:
        frase = "Bom esforço! Tente de novo para melhorar."
    else:
        frase = "Não foi dessa vez... mas o treino leva à perfeição!"

    if salvou:
        aviso = "Resultado salvo no arquivo historico.txt."
    else:
        aviso = "Não foi possível salvar o resultado no arquivo."

    while True:
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()
            if clicou(evento, botao):
                return
            if apertou(evento, TECLAS_ENTER + (pygame.K_ESCAPE, pygame.K_SPACE)):
                return

        tela.fill(FUNDO)
        desenhar_cabecalho("FIM DE JOGO")
        desenhar_painel(pygame.Rect(130, 90, 700, 440))
        desenhar_texto(f"FIM DE JOGO, {partida['jogador']}!", 40, AMARELO,
                       LARGURA // 2, 120, negrito=True, alinhar="centro",
                       largura_max=640)
        desenhar_texto(f"Nível {config['nome']}", 24, CINZA, LARGURA // 2,
                       180, alinhar="centro")
        desenhar_texto(f"Pontuação: {partida['pontos']} de {maximo} possíveis",
                       32, TEXTO, LARGURA // 2, 235, alinhar="centro")
        desenhar_texto(f"Acertos: {acertos} de {RODADAS_POR_PARTIDA}", 32,
                       TEXTO, LARGURA // 2, 285, alinhar="centro")
        desenhar_texto(frase, 26, VERDE, LARGURA // 2, 355, negrito=True,
                       alinhar="centro", largura_max=640)
        desenhar_texto(aviso, 20, CINZA, LARGURA // 2, 405, alinhar="centro")
        desenhar_botao("Voltar ao menu", botao, mouse, 24)
        atualizar_tela()


def tela_historico():
    """Lê o historico.txt e mostra o TOP 5 e as últimas partidas."""
    historico = carregar_historico()
    ranking = sorted(historico, key=pegar_pontos, reverse=True)
    botao_voltar = pygame.Rect(380, 590, 200, 52)

    while True:
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_programa()
            if clicou(evento, botao_voltar):
                return
            if apertou(evento, TECLAS_ENTER + (pygame.K_ESCAPE, pygame.K_SPACE)):
                return

        tela.fill(FUNDO)
        desenhar_cabecalho("RANKING E HISTÓRICO")

        if len(historico) == 0:
            desenhar_texto("Nenhuma partida registrada ainda. Jogue primeiro!",
                           30, TEXTO, LARGURA // 2, 250, alinhar="centro")
        else:
            # ---- TOP 5 (maiores pontuações) ----
            esquerda = pygame.Rect(30, 90, 450, 440)
            desenhar_painel(esquerda)
            desenhar_texto("TOP 5 MELHORES PONTUAÇÕES", 22, AMARELO,
                           esquerda.x + 24, esquerda.y + 16, negrito=True)
            for posicao, partida in enumerate(ranking[:5], start=1):
                y = esquerda.y + 64 + (posicao - 1) * 72
                desenhar_texto(f"{posicao}º  {partida['jogador']}", 26, TEXTO,
                               esquerda.x + 24, y, negrito=True,
                               largura_max=270)
                desenhar_texto(f"{partida['pontos']} pts", 26, AMARELO,
                               esquerda.right - 24, y, negrito=True,
                               alinhar="dir")
                desenhar_texto(f"{partida['nivel']}  |  "
                               f"{partida['acertos']} acertos", 18, CINZA,
                               esquerda.x + 24, y + 32)

            # ---- últimas 5 partidas (da mais recente para a mais antiga) ----
            direita = pygame.Rect(500, 90, 430, 440)
            desenhar_painel(direita)
            desenhar_texto("ÚLTIMAS PARTIDAS", 22, AMARELO, direita.x + 24,
                           direita.y + 16, negrito=True)
            for i, partida in enumerate(reversed(historico[-5:])):
                y = direita.y + 64 + i * 72
                desenhar_texto(partida["jogador"], 26, TEXTO, direita.x + 24,
                               y, negrito=True, largura_max=250)
                desenhar_texto(f"{partida['pontos']} pts", 26, AMARELO,
                               direita.right - 24, y, negrito=True,
                               alinhar="dir")
                desenhar_texto(f"{partida['data']}  |  {partida['nivel']}", 18,
                               CINZA, direita.x + 24, y + 32)

            desenhar_texto(f"Total de partidas jogadas: {len(historico)}", 22,
                           TEXTO, LARGURA // 2, 545, alinhar="centro")

        desenhar_botao("Voltar (ESC)", botao_voltar, mouse, 22)
        atualizar_tela()


# ==============================================================
# PARTIDA E PROGRAMA PRINCIPAL
# ==============================================================
def jogar_partida(jogador, nivel):
    """Controla uma partida completa (10 rodadas) e salva o resultado."""
    # Dicionário com as informações da partida em andamento
    partida = {
        "jogador": jogador,
        "nivel": nivel,
        "pontos": 0,
        "acertos": 0,
        "rodada": 0,
    }
    sorteados = sortear_clubes(nivel, RODADAS_POR_PARTIDA)

    for numero, nome_clube in enumerate(sorteados, start=1):
        partida["rodada"] = numero
        pontos_antes = partida["pontos"]

        resultado = jogar_rodada(partida, nome_clube)
        if resultado == "abandonou":
            return   # volta ao menu sem salvar a partida

        variacao = partida["pontos"] - pontos_antes
        tela_resultado_rodada(partida, nome_clube, resultado == "acertou",
                              variacao)

    salvou = salvar_historico(partida)
    tela_fim_de_jogo(partida, salvou)


def main():
    jogador = ""   # guarda o último nome usado (já vem preenchido na próxima)

    while True:
        opcao = tela_menu()

        if opcao == "jogar":
            nome = tela_pedir_nome(jogador)
            if nome is not None:
                jogador = nome
                nivel = tela_escolher_nivel(jogador)
                if nivel is not None:
                    jogar_partida(jogador, nivel)
        elif opcao == "instrucoes":
            tela_instrucoes()
        elif opcao == "historico":
            tela_historico()
        else:
            break   # "sair"

    pygame.quit()


if __name__ == "__main__":
    main()