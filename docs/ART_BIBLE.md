# ART BIBLE — Lia em Matematics: Missão 1 (A Espada Unitária)

## 1. Direção de Arte & Atmosfera
- **Estilo**: Pixel art top-down 3/4, campestre, calorosa e acolhedora (inspirada na atmosfera rústica de *Stardew Valley*, sem copiar personagens, tiles ou UI).
- **Resolução nativa**: `480 × 270` px (escala inteira 4× em `1920 × 1080`), tiles base de `16 × 16` px, amostragem `nearest` (sem borramento), `pixelRounding: true`.
- **Iluminação global**: Luz vinda do **alto à esquerda (45°)**. Contornos escuros suaves e tingidos (*selout* — marrom-casca `#2B1B17`, verde-musgo escuro `#1F381C`, ardósia `#262D3B`, roxo-tinta `#231638`), evitando preto puro `#000000` em interiores.
- **Arco de cor das 7 Zonas do Bosque (`3360 × 270`)**:
  - Zona 1–2 (Clareira e Trilha): Manhã dourada ensolarada (`#FFE08A`, grama viva `#7CB342`).
  - Zona 3 (Riacho da Ponte): Sol fresco refletindo na água azul (`#4FA3D1`) com espuma clara.
  - Zona 4 (Clareira da Pedra-Pulsar): Bosque fechado com sombra esverdeada profunda (`#2E5730`), cogumelos e vaga-lumes dourados.
  - Zona 5 (Portão das Contas): Pedra antiga com hera, contraste místico com runas azul-água (`#6FE7DD`).
  - Zona 6 (Santuário da Unidade): Pedra clara serena, espelho d'água, árvore branca e facho dourado (`#FFE08A`).
  - Zona 7 (Arco de Pedra & Batalha): Fim de tarde alaranjado-coral (`#FF9E5E` / `#D96548`), grama alta dourada e Portal do Igual brilhando em `#6FE7DD` ao longe.

---

## 2. Paleta Mestra Travada (`lia_matematics.gpl`)

| Grupo | Luz | Base | Sombra | Contorno / Profundo |
| --- | --- | --- | --- | --- |
| **Grama / Folhagem** | `#A5D65A` | `#7CB342` | `#558B2F` | `#264923` |
| **Terra / Trilha** | `#E2C287` | `#C8A165` | `#9F7542` | `#5E3E22` |
| **Madeira / UI** | `#C8A165` | `#8D5A2B` | `#633B1B` | `#3B2010` |
| **Pergaminho UI** | `#FFF5DC` | `#F5E4C3` | `#DFC191` | `#B58E5B` |
| **Pedra / Arco** | `#C7C9BC` | `#9E9E8E` | `#6E7068` | `#3D403D` |
| **Água / Riacho** | `#A9E4F7` | `#4FA3D1` | `#2E6F9E` | `#1E466B` |
| **Luz Dourada** | `#FFF7CC` | `#FFE08A` | `#E3AE3F` | `#9E6919` |
| **Magia do Igual (`=`)** | `#D6FFFA` | `#6FE7DD` | `#2EB5B5` | `#186A75` |
| **Tinta do Borrão** | `#7E57B5` | `#3B2A5A` | `#26183D` | `#160C26` |
| **Pele da Lia** | `#F2AD7E` | `#D88958` | `#AD623A` | `#6B341E` (blush `#D96852`) |
| **Cabelo da Lia** | `#84492C` | `#5C311E` | `#381C12` | `#1C0E0A` |
| **Blusa Verde-Azulada** | `#6CCBC3` | `#3A9A94` | `#226A6C` | `#133F45` |
| **Colete Mostarda** | `#F5C758` | `#DDA431` | `#A67018` | `#633F0C` |
| **Lenço Coral** | `#FF9380` | `#E86A58` | `#B54036` | `#6B211E` |
| **Barba / Arquimedes** | `#FFFDF8` | `#DCE3EC` | `#9BA6B8` | `#556075` |

---

## 3. Especificação de Personagens & Proporções

- **Lia (Mapa `24 × 32`, Batalha `64 × 96`, Retratos `96 × 96`)**:
  - Referência fiel a `Retratos de Uma Heroína em Pixel Art.png`: pele morena quente, cabelo cacheado castanho-escuro muito volumoso em espirais com cachinhos soltos na testa, olhos castanho-claros expressivos com brilho 2×2 no alto à esquerda, brincos pequenos de argola dourada, blusa verde-azulada, colete mostarda, lenço coral no pescoço, botas marrons e bolsinha de dados na cintura.
  - **Proporção Overworld (`24 × 32`)**: Cabeça ~13 px de altura (estilo chibi acolhedor de RPG 3/4), base dos pés travada em `max_y = 30` (`originX: 0.5, originY: 1.0`), hitbox física separada `14 × 10` nos pés.
  - **Animações Overworld**: `parada` (2f respiração subpixel), `andar` (4f Contact–Down–Passing–Up com balanço de cachos e lenço), `correr` (4f inclinação para frente), `dash` (2f esticado com rastro `#6FE7DD`), `escudo` (2f erguendo o Bracelete do Igual com barreira `=` azul-água) — direções `frente`, `costas`, `lado` (espelhado; diagonais usam `lado`), duplicadas com a Espada Unitária (`_esp`).
  - **Retratos (`96 × 96`)**: `neutra`, `surpresa`, `preocupada`, `determinada`, `feliz`.
  - **Batalha (`64 × 96`)**: Visão 3/4 de costas voltada para Tobias — `parada` (2f), `ataque` (4f antecipação + smear crescente `#6FE7DD`/`#FFE08A` + overshoot + retorno), `defesa` (2f), `dano` (2f), `vitoria` (2f erguendo a Espada Unitária).
- **Seu Arquimedes (Mapa `24 × 32` parado 2f; Retratos `96 × 96`: `neutro`, `preocupado`, `feliz`)**:
  - Senhor baixinho e acolhedor, chapéu de palha trançada com faixa escura, óculos redondos, barba branca fofa, colete xadrez e régua de madeira marcada como bengala.
- **Tobias, o Golem Contador (Mapa `48 × 48`; Batalha `96 × 96`: `parado`, `ataque`, `dano`, `curado`)**:
  - Pedras arredondadas com musgo verde e florzinhas, olhos amarelos grandes e expressivos (fofo, nunca assustador). Mancha roxa do Borrão no peito durante a luta; quando curado, `=` acende em `#6FE7DD` e ele sorri feliz.
- **Espada Unitária (`16 × 32` item no pedestal e `32 × 64` cena)**:
  - Lâmina prateada em formato claro do **número `1`** (bico inclinado no topo + base larga como guarda/punho), núcleo dourado `#FFE08A` e brilho rúnico `#6FE7DD`.
- **UI, Dados (`32 × 32`) e Botões (`32 × 32` / `64 × 32`)**:
  - Molduras de madeira entalhada + pergaminho quente (referências `images.jpeg`, `invetario.jpeg`, `menuexemple.jpeg`, `images3.jpeg`).
  - Dados de madeira clara com cantos chanfrados, faces `1` a `6` e 4 frames de rolagem.
  - Botões chanfrados 3D de alta legibilidade para crianças de 8–10 anos (`+`, `−`, `×`, `÷`, `÷` cinza desativado, `+1`, `−1` dourados da espada, e `Confirmar` verde-dourado).

---

## 4. Critérios Obrigatórios de Autoavaliação Visual ("Isso está bom?")
1. Zero pixels semitransparentes soltos (`semi_transparent_pixels == 0`) em sprites pixel-art.
2. Zero deriva de pés (`foot_baseline.drift_px == 0`) em ciclos apoiados no chão.
3. Conservação de volume dentro de `±20%` (Squash & Stretch Disney) e silhueta 1-bit imediatamente reconhecível.
4. Texto 100% dentro das caixas de fala e botões, alto contraste para crianças de 8–10 anos, sem sobreposição de HUD.
5. Se qualquer retrato, sprite, cenário ou quadro de história parecer rígido, vazio ou "tanto faz", **refazer antes de concluir**.
