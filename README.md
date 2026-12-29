# Lia em Matematics — Missão 1: A Espada Unitária

Jogo educacional 2D em pixel art (`480 x 270`, tiles `16 x 16`) desenvolvido no Construct 3 para crianças de 8 a 10 anos praticarem as quatro operações básicas (`+`, `-`, `x`, `/`). Combina exploração top-down em 8 direções, quebra-cabeças matemáticos e batalha por turnos com dados, dentro dos limites da Construct 3 Free Edition (50 eventos, 2 camadas por layout, 0 Families, 0 Effects e 0 Scripts).

## Mecânicas e conteúdo

- Exploração pelo Bosque em 7 zonas contínuas (`3360 x 270`) com streaming dinâmico em 2 chunks e pausa automática de animações fora da câmera.
- Movimentação em 8 direções com corrida (`Shift`), dash para cruzar a ponte partida, escudo refletor (`E`/`Z`) contra a Pedra-Pulsar e interação explícita com `[F]`.
- Portão das Contas com 4 runas resolvidas em painel compartilhado de dados e operações (divisão desabilitada quando não exata; ordenação do maior termo em subtração e divisão) e tentativa livre em caso de erro.
- Coleta da Espada Unitária (`+1` ou `-1` uma vez por turno) e batalha por turnos contra o golem Tobias (ataque, defesa e recuperação automática ao zerar a vida, sem Game Over).
- Menu inicial, pausa e opções, controle de volume, salvamento local (`lia_save`), diálogos e desafios externos em JSON, 259 sprites/cenários em pixel art, 4 trilhas sonoras e 8 efeitos em WebM Opus.

## Estrutura

```text
Lia-em-Matematics/
├── lia-em-matematics.c3p         # Pacote pronto para importar no Construct 3
├── lia-em-matematics/            # Projeto Construct 3 em formato de pasta
│   ├── project.c3proj
│   ├── layouts/                  # Menu, Historia, Bosque e Batalha (2 camadas cada)
│   ├── eventSheets/              # FolhaComum (17), FolhaBosque (24), FolhaBatalha (6), FolhaHistoria (3)
│   ├── objectTypes/              # 55 tipos de objeto
│   ├── files/                    # falas.json e desafios.json
│   ├── images/                   # 259 arquivos PNG em pixel art
│   ├── music/                    # 4 músicas CC0 em WebM Opus
│   └── sounds/                   # 8 efeitos sonoros em WebM Opus
├── preview/                      # Player HTML5 Canvas para teste rápido no navegador
├── docs/
│   ├── ART_BIBLE.md              # Direção de arte, paleta e proporções dos personagens
│   ├── STAGE_LOG.md              # Histórico de construção e auditorias por etapa
│   ├── lia_matematics.gpl        # Paleta mestra no formato GIMP/LibreSprite
│   └── ase_sources/              # Fontes editáveis em pixel art (.ase)
└── tools/                        # Scripts Python de arte, montagem, áudio e verificação
```

## Como abrir e rodar localmente

No Construct 3 ([editor.construct.net](https://editor.construct.net/)):

1. Abra o arquivo `lia-em-matematics.c3p` diretamente ou selecione a pasta `lia-em-matematics/`.
2. Pressione `F5` para executar o preview a partir do layout `Menu`.

Para testar o preview HTML5 no navegador sem abrir o Construct 3:

```bash
python3 -m http.server 8000
```

Abra `http://localhost:8000/preview/` no navegador.

Controles: setas ou `WASD` para mover, `Shift` para correr, `Espaço` para dash, `E`/`Z` para escudo, `F` para interagir e `Enter` ou clique para avançar diálogos e operar os painéis.

## Validação

O script de auditoria verifica o limite de 50 eventos da Construct 3 Free Edition, a estrutura dos 4 layouts e a integridade de todos os sprites, arquivos JSON e áudios registrados:

```bash
python3 tools/verify_c3_free.py
```

Resultado atual: 50/50 eventos, 55 tipos de objeto, 4 layouts (177 instâncias), 259 imagens verificadas, 19 arquivos de áudio/dados/ícones registrados e 0 erros.

## Tecnologias e créditos

- Construct 3 (Event Sheets, comportamentos 8Direction, Solid, ScrollTo, Bullet, Sine e Fade)
- JSON (diálogos e banco de desafios), WebM Opus (áudio) e HTML5 Canvas (preview)
- Python e Pillow (geração de sprites, montagem do `.c3proj`/`.c3p` e auditoria automatizada)
- Trilhas sonoras em domínio público (CC0 1.0, OpenGameArt): *Meadow Thoughts* (Écrivain), *Town Theme RPG* e *A New Town* (cynicmusic) e *Retro Game Music Pack — Level 2* (Juhani Junkala)
