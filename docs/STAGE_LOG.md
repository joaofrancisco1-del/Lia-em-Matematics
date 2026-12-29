# Log de Construção por Etapa — Lia em Matematics: Missão 1

Conforme **Seção 0** e **Seção 10** do GDD, cada etapa foi construída em ordem, validada com `validate.mjs` + `verify_c3_free.py` (Construct 3 Free Edition: limite **50 eventos**, **2 camadas**, **0 Families**, **0 Effects**, **0 Scripts**):

| Etapa | Escopo Construído | Eventos Usados | Detalhe por Folha | Status Validação |
| :---: | --- | :---: | --- | --- |
| **1** | Mapa `Bosque` (`3360×270`) em blocos, `Lia` 8 direções (`80 px/s`), `Shift` correr (`130 px/s`), câmera `Scroll To`, limites sólidos | **1 / 50** | `FolhaBosque: 1` | `✓ 0 errors, 0 warnings` |
| **2** | `falas.json`, `FolhaComum`, gatilho único com `id`, bloqueio Zona 1, Dash (`72 px / 0,15 s`, recarga `0,6 s`, vão da ponte + retorno `x=1150`), Escudo (`E`/`Z`) + Pedra-Pulsar (`2 s`, recuo `32 px` ou reflexão abrindo cortina) | **21 / 50** | `FolhaComum: 8`, `FolhaBosque: 13` | `✓ 0 errors, 0 warnings` |
| **3** | `desafios.json`, painel compartilhado de dados e operações (`+ − × ÷`, `÷` cinza quando não exata, maior primeiro em `−`/`÷`), Portão das Contas (`x=2320`) com 4 runas e tentativa livre ao errar | **32 / 50** | `FolhaComum: 13`, `FolhaBosque: 19` | `✓ 0 errors, 0 warnings` |
| **4** | Santuário da Espada Unitária (`+1`/`−1` uma vez por turno + sprites `_esp`), encontro com Tobias (`x > 3120`), layout `Batalha` (`A1..A6`, `D1..D6`, contra-ataque `>= 1`, vida `0` recupera para `20` sem Game Over) e layout `Historia` (Prólogo 3 quadros + Final 3 quadros e cartão) | **47 / 50** | `FolhaHistoria: 4`, `FolhaComum: 13`, `FolhaBosque: 21`, `FolhaBatalha: 9` | `✓ 0 errors, 0 warnings` |
| **5** | Arte pixel-art original (`196 PNGs`), animações (12 Princípios da Disney), 7 zonas contínuas do Bosque, 8 ilustrações de história, 11 faixas `.wav` (3 músicas + 8 SFX), fontes `.ase` no LibreSprite, 2 rodadas completas de autoavaliação visual + refação, correção de expressões nativas do Construct 3 (`<>`, `key-is-down`, `Width < 0`, carregamento sequencial AJAX), pacote `.c3p` e playtest automatizado fim-a-fim (17 telas, 0 erros) | **49 / 50** | `FolhaHistoria: 4`, `FolhaComum: 12`, `FolhaBosque: 24`, `FolhaBatalha: 9` | `✓ 0 errors, 0 warnings` |

## Resumo das Rodadas de Autoavaliação Visual e Refação

1. **Rodada 1 — Auditoria 4-painéis (`gamedev-diag audit-sprite`) nos sprites e retratos**:
   - **Defeitos encontrados**: cachos em bolinhas no retrato/batalha da Lia, smear de ataque cortado na borda, mancha do Borrão ausente no peito de Tobias em `dano`, 12 pixels órfãos na sombra da Lia no mapa e óculos estreitos no retrato `arquimedes_feliz`.
   - **Refação**: cachos ondulados contínuos em S, smear em arco ciano/dourado completo, mancha preservada em `dano`, baseline de pés travado (`0 px` de drift), `0` pixels semitransparentes e `0` pixels órfãos em todas as 6 folhas QA.
2. **Rodada 2 — Inspeção ao vivo das 17 capturas de gameplay (`playtest_and_capture.py`)**:
   - **Defeitos encontrados**: emendas verticais de iluminação entre zonas do Bosque (`x = 480·N`), quadros de história muito geométricos (especialmente Prólogo 1–3, Cena da Espada e Final 1–4), rótulo `ATAQUE` encostando na borda do emblema de alvo, Tobias sumindo em quadro de piscada ao levar dano, cabelo salpicado na `LiaBatalha`, e 404 de `favicon.ico` no preview.
   - **Refação**: iluminação, estrada, manchas de grama e copas contínuas em coordenadas globais (`0..3359`) com zero emendas; canteiros de 2/3/4 flores grandes e contáveis; pátio de pedras com borda orgânica e musgo; raio de sol suave com alpha-blend no Santuário; refação integral dos 8 quadros ilustrados (estante/lua crescente/luminária dithered, mão segurando lápis no caderno, vórtice dithered com números, Lia erguendo a espada com os dois braços em arco, Tobias esculpido, vista do Arco com os três heróis detalhados, Arquimedes surpreso com ombros naturais e brasão final com gota viscosa do Borrão); fita `ATAQUE`/`DEFESA` separada acima do alvo; `dano` sempre visível; e `0` erros/404 no playtest completo.

## Pass 6 — Menu Inicial, Som/Controles/Save, Interação [F], Dash Eixo Y, Músicas CC0 WebM Opus e Ambiente Vivo (2026-12-27)
- **Menu Inicial (`Menu`) + Pausa/Opções/Save/Load**:
  - Adicionado layout `Menu` (`firstLayout = "Menu"`, usando `FolhaComum` diretamente) com arte pixel-art inédita (`FundoMenu`), `NOVO JOGO`, `CONTINUAR` (`System: load "lia_save"`), `CONTROLES` (`PainelConfig` ilustrado) e `SOM: LIGADO/MUDO` (`Audio: set-master-volume`).
  - Adicionado botão de engrenagem (`⚙`) no canto superior direito do HUD em `Bosque`, `Batalha` e `Historia` abrindo `OPCOES E PAUSA` (`SOM`, `CONTROLES`, `SALVAR JOGO` via `System: save "lia_save"`, `IR AO MENU`, `X`).
  - Auto-criação de `Jogo` em `FolhaComum` (`Jogo.Count = 0`) para preview isolado (`F5`) funcionar em qualquer layout.
- **Interação Explícita `[F]`**:
  - Adicionado `PromptInteragir` (balão `[F]` animado) sobre Arquimedes (`zona1`), Placa 1 (`placa1`), Placa 2 (`placa2`), Mancha do Borrão (`mancha`) e Altar dos Dados (`altar`), todos repetíveis com a tecla `F`.
- **Correção do Dash no Eixo Y**:
  - `art_characters.py`: `dash_frente` e `dash_costas` agora têm rastros verticais próprios (em vez de rastros horizontais do lado esquerdo).
  - `FolhaBosque`: ao acionar Dash ou andar no eixo Y, `Lia.dir` atualiza imediatamente e `LiaMapa.Width` volta para `+24` (removendo o espelhamento `-24` herdado do movimento `-X`).
- **4 Músicas RPG CC0 (Domínio Público) + Áudio Nativo WebM Opus (`audio/webm; codecs=opus`)**:
  - `menu_bgm.webm` — *Meadow Thoughts* (Écrivain, CC0 1.0, OpenGameArt)
  - `bosque_bgm.webm` — *Town Theme RPG* (cynicmusic, CC0 1.0, OpenGameArt)
  - `santuario_sinos.webm` — *A New Town* (cynicmusic, CC0 1.0, OpenGameArt)
  - `batalha_bgm.webm` — *Retro Game Music Pack — Level 2* (Juhani Junkala, CC0 1.0, OpenGameArt)
  - Todos os 8 SFX convertidos para `.webm` Opus e registrados em `project.c3proj`.
- **6 Espécies de Árvores + 4 Tipos de Arbustos + 8 Animações Ambientais (`AmbienteBosque`, 0 eventos extras)**:
  - Árvores: Carvalho, Pinheiro, Bétula de casca branca, Macieira florida, Salgueiro-chorão na beira do rio e Árvore Branca Sagrada.
  - Arbustos: arbusto de frutinhas, samambaia, arbusto florido e tufo de capim dourado.
  - Ambiente animado: fumaça subindo na chaminé da casa da Zona 1 (`fumaca`), brisa e folhas voando (`brisa`), arbustos e copas balançando ao vento (`arbusto_vento`, `copa_vento`), borboletas (`borboleta`), brilho da água (`agua_brilho`), vaga-lumes (`vagalume`) e pétalas brancas (`petalas`).
- **Auditoria Construct 3 Free Edition**:
  - `validate.mjs`: **0 erros, 0 avisos** (52 objetos, 4 layouts, 167 instâncias, 4 folhas de evento, 0 scripts).
  - `verify_c3_free.py`: **50 / 50 eventos**, máx. 2 camadas/layout, 0 famílias, 0 efeitos, 257 PNGs e 19 arquivos/áudios/ícones verificados.
  - Pacote atualizado: `lia-em-matematics.c3p` (5,8 MB).

## Pass 7 — Correção Crítica do [F]/JSON no Construct 3, Colisões nos Objetos do Mapa e Natureza Dinâmica Periódica (2026-12-27)
- **Correção definitiva da interação `[F]` e diálogos no Construct 3**:
  - Causa raiz identificada: `JSONFalas` e `JSONDesafios` não possuíam instância em `nonworld-instances` de nenhum layout, fazendo `JSONFalas.parse`/`ArraySize` retornar `0` em silêncio no runtime do Construct 3.
  - Adicionados `JSONFalas` e `JSONDesafios` em `nonworld-instances` de `Menu.json` (e checagem automática em `verify_c3_free.py`).
  - Hitboxes/gatilhos invisíveis (`Lia`, `Gatilho`, `SolidoBosque`, etc.) atualizados com PNGs opacos e `useCollisionPoly: false` para colisão retangular 100% confiável.
- **Colisões sólidas em todos os objetos físicos do Bosque**:
  - Adicionados colisores `SolidoBosque` nas duas placas da Zona 2 (`placa1`, `placa2`), canteiros de flores, cerca caída, poste de marcas e mesa de estudos da Zona 1, poste da ponte e pedras do riacho na Zona 3, troncos caídos da Zona 4, lanternas de pedra e Altar dos Dados na Zona 5, espelho d'água, tronco da árvore branca e pedestal da Espada na Zona 6, e troncos salientes das árvores.
- **Natureza dinâmica periódica (sem parecer GIF repetitivo)**:
  - `Borboleta` (com `Bullet` + `Sine` + `Fade`): nasce periodicamente (`random(4.5, 8.5)s`) saindo das árvores superiores (`y = 62`), atravessa o mapa em voo ondulado diagonal e some suavemente nas árvores inferiores. No `Menu`, as borboletas deslizam suavemente pela clareira.
  - `BrisaVento` (com `Bullet` + `Sine` + `Fade`): rajada translúcida suave com folhas caindo que cruza o cenário periodicamente (`random(5.5, 9.5)s`).
  - `FolhaVento` (`copa_vento` e `arbusto_vento`): árvores e arbustos ficam calmos no frame 0 e só balançam/soltam folhas em onda da esquerda para a direita quando uma rajada `BrisaVento` passa perto (`abs(Self.X - BrisaVento.X) < 125`), retornando ao repouso depois.
  - Fumaça da chaminé (`fumaca`, 8 frames) suavizada com fade translúcido; vaga-lumes e pétalas com movimento `Sine`.
- **Auditoria Construct 3 Free Edition**:
  - `validate.mjs`: **0 erros, 0 avisos** (55 objetos, 4 layouts, 182 instâncias, 4 folhas de evento, 0 scripts).
  - `verify_c3_free.py`: **50 / 50 eventos** (`FolhaComum: 17`, `FolhaBosque: 24`, `FolhaBatalha: 6`, `FolhaHistoria: 3`), `nonworld-instances` validado.
  - Pacote atualizado: `lia-em-matematics.c3p` (5,9 MB).

## Pass 8 — Correção do Dash na Ponte Partida, Legendas/Acentos PT-BR e Streaming Dinâmico de 2 Chunks + Culling (2026-12-27)
- **Dash na Ponte Partida (Zona 3) — CORRIGIDO**:
  - Causa raiz: `SolidoVaoPonte` (comportamento `Solid`) fazia o `8Direction` empurrar a Lia de volta para a margem esquerda no mesmo tick em que o Dash tentava atravessar.
  - Fix (0 eventos extras): `SolidoVaoPonte` sobe para `y = -400` enquanto `Lia.dashTimer > 0` e retorna para `y = 84` ao encerrar o Dash; alcance do Dash aumentado para ~95 px (`0.17s @ 560 px/s`) e `AguaRiacho`/`SolidoVaoPonte` ajustados ao vão interno exato (`x = 1188..1220`, largura `32 px`).
- **Legendas e Acentos PT-BR**:
  - `CaixaFala` agora tem `enable-collisions: true` (clicar na caixa avança as falas normalmente além do `Enter`).
  - `TextoNome` (`8pt`, `y=192`, `h=15`) e `TextoFala` (`7pt`, `line-height: 1`, `y=207`, `h=52`, `w=372`, `enable-bbcode: false`) ajustados para nunca cortar linhas longas dentro da caixa no Construct 3.
  - Fonte pixelada 5×7 (`art_menu_and_ambient.py`) ampliada com acentos PT-BR (`Ã, Á, Â, É, Ê, Í, Ó, Ô, Õ, Ú, Ç`): `"MISSÃO 1: A ESPADA UNITÁRIA"`, `"OPÇÕES E PAUSA"`, `"DIREÇÕES"`, `"RÁPIDO"`, `"ESPAÇO"`, `"AVANÇAR"`.
- **Otimização de Streaming Dinâmico + Activity Culling (0 eventos extras)**:
  - `ZonaBosque` reduzido de 7 para apenas **2 chunks dinâmicos (`slot = 0` e `slot = 1`)** que mudam de posição `X` e quadro (`AnimationFrame`) em tempo real conforme `Lia.X`, renderizando somente a zona atual e a vizinha visível.
  - `AmbienteBosque` e `FolhaVento` fora do raio da câmera (`abs(Self.X - Lia.X) >= 320`) ficam automaticamente pausados (`speed = 0`) e ocultos (`opacity = 0`).
- **Auditoria Construct 3 Free Edition**:
  - `validate.mjs`: **0 erros, 0 avisos** (55 objetos, 4 layouts, 177 instâncias, 4 folhas de evento, 0 scripts).
  - `verify_c3_free.py`: **50 / 50 eventos**, `lia-em-matematics.c3p` reempacotado.
