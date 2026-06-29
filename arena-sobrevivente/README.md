# Arena Sobrevivente

Jogo demo 2D feito em **Python + Pygame** para a disciplina *Linguagem de
Programação Aplicada* (UNINTER).

Você controla uma nave em uma arena vista de cima e precisa **sobreviver a 6
ondas** de inimigos que perseguem e atiram em você.

![menu](docs/menu.png)

---

## Como atende aos requisitos do trabalho

| Requisito | Como foi atendido |
|-----------|-------------------|
| Jogo 2D (não pode ser console) | Janela gráfica 1000×720 com Pygame |
| Controle do jogador | Movimento (WASD/setas) + mira no mouse + tiro |
| Desafio | Ondas crescentes com 4 tipos de inimigos |
| Condição de vitória | Sobreviver à 6ª onda |
| Condição de derrota | Vida chegar a zero |
| Menu com os controles escritos | Tela inicial lista todos os comandos |

---

## Controles

| Tecla | Ação |
|-------|------|
| `W A S D` / Setas | Mover a nave |
| Mouse | Mirar |
| Botão esquerdo do mouse / `ESPAÇO` | Atirar |
| `P` / `ESC` | Pausar |
| `ENTER` | Começar a jogar (no menu) |
| `R` | Jogar de novo (após vitória/derrota) |
| `M` | Voltar ao menu |

---

## Tipos de inimigo

- **Perseguidor** (laranja): básico, vem reto até você.
- **Veloz** (verde): pequeno e rápido, pouca vida.
- **Tanque** (roxo): grande, lento e resistente.
- **Atirador** (rosa): mantém distância e dispara projéteis.

Itens que podem cair: **vida** (cura) e **tiro rápido** (cadência turbinada).

---

## Rodar a partir do código (Windows, Linux ou Mac)

```bash
# 1. instalar as dependências
pip install -r requirements.txt

# 2. executar
python main.py
```

> Em Linux/Debian com "externally-managed-environment", crie um venv antes:
> `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`

### Teste automático (sem abrir janela)

```bash
python main.py --selftest
```
Verifica menu, partida, derrota e vitória e imprime `TUDO OK`.

---

## Gerar o executável (.exe) para Windows — entrega do trabalho

No **Windows** (com Python instalado), basta dar um duplo-clique em
**`build_windows.bat`**. Ele instala tudo, compila e gera:

- `dist\ArenaSobrevivente.exe` — o jogo em um único arquivo
- `ArenaSobrevivente.zip` — o ZIP pronto para anexar na entrega

Ou manualmente:

```bat
pip install pyinstaller pygame numpy
pyinstaller --noconfirm --clean arena.spec
```

> **Sobre os assets:** como todos os gráficos são desenhados por código
> (vetorial) e os sons são gerados na hora, **não há pasta de assets para
> copiar** — o jogo inteiro fica dentro do `.exe`. Isso evita o erro mais
> comum citado no enunciado (caminho de assets que não funciona em outra
> máquina).

> **Dica de depuração:** se o `.exe` fechar sozinho, abra `arena.spec`, troque
> `console=False` por `console=True` e recompile para ver as mensagens de erro.

---

## Estrutura do projeto

```
arena-sobrevivente/
├── main.py              # ponto de entrada (+ modo --selftest)
├── requirements.txt
├── build_windows.bat    # compila o .exe e gera o ZIP de entrega
├── arena.spec           # configuração do PyInstaller
├── README.md
└── src/
    ├── config.py        # constantes, cores, balanceamento
    ├── audio.py         # efeitos sonoros gerados por código (numpy)
    ├── entities.py      # jogador, inimigos, tiros, itens, partículas
    ├── ui.py            # fundo, menu, HUD e telas
    └── game.py          # laço principal e máquina de estados
```
