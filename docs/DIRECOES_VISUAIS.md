# Fase 1 — Direções visuais (proposta, à espera de escolha)

Renders feitos no próprio Godot 4.8, renderizador **Forward+** (o mesmo do .exe), por software (lavapipe),
com o kart e o piloto **de teste** (boneco genérico, não é nenhum piloto do jogo). Cena: `lab/style_lab.tscn`.
Para gerar de novo: `tools/render_lab.sh <a|b|c> <jogo|heroi>`.

## Tabela de traços das prints

| Traço | P1 (grelha, deserto) | P2 (autoestrada) | P3 (capa ilustrada) | P4 (ecrã dividido) | Repete? |
|---|---|---|---|---|---|
| Deserto / canyon, areia laranja e céu ciano | ✓ | ✓ | ✓ | ✓ | **4/4** |
| Personagens "brinquedo": cabeça grande, ~3 cabeças de altura, formas redondas | ✓ | ✓ | ✓ | ✓ | **4/4** |
| Cenário com textura semi-realista (asfalto gasto, madeira, pedra) e bonecos lisos | ✓ | ✓ |  | ✓ | **3/4** |
| Névoa de distância quente (planaltos a desaparecer no ar) | ✓ | ✓ |  | ✓ | **3/4** |
| Números de posição enormes, em itálico, com contorno grosso, canto inferior direito | ✓ | ✓ |  | ✓ | **3/4** |
| Moedas + voltas em "pílulas" escuras no canto inferior esquerdo; minimapa em linha branca | ✓ | ✓ |  | ✓ | **3/4** |
| Turbo com chamas laranja/roxas e faíscas muito saturadas |  | ✓ | ✓ | ✓ | **3/4** |
| Muita vida à volta (camião, helicóptero, placas, bandeiras, público) |  | ✓ | ✓ | ✓ | **3/4** |
| Verticalidade (pontes, rampas, estradas em vários níveis) | ✓ |  | ✓ | ✓ | **3/4** |
| Câmara baixa e próxima, FOV largo, sensação de velocidade | ✓ | ✓ |  | ✓ | 3/4 |
| Expressões exageradas, poses dinâmicas, karts no ar |  |  | ✓ |  | 1/4 |
| Contorno preto e pintura à mão |  |  | ✓ |  | 1/4 |

**O que queres (o que se repete):** cartoon 3D "de brinquedo" com cenário rico e luz de sol forte, deserto quente contra céu
ciano, névoa de distância, efeitos de turbo saturados e um HUD de números grandes com contorno.

## Direção A — "Brinquedo Solar" (a mais perto das prints)
- **Paleta:** `#2F8DE4` céu · `#E2A46A` areia · `#E8402A` vermelho · `#FFC93C` amarelo · `#4A4A50` asfalto · `#FF7A1A` laranja
- **Luz e pós:** sol forte e quente (1,7), sombras suaves, SSAO + SSIL (luz que ressalta), névoa de distância
  cor de areia, AgX, saturação +18 %, glow só nos turbos e moedas.
- **Proporções:** 3 cabeças de altura (cabeça 0,27 m de raio), olhos médios.
- **Materiais:** PBR "de vinil": pintura com verniz (clearcoat), metal cromado, borracha com relevo; cenário com
  textura gasta (fissuras no asfalto, riscos meio apagados).
- **Interface:** Lilita One, números laranja com contorno castanho e sombra, painéis escuros translúcidos com cantos de 26 px.

## Direção B — "Cartoon Contorno" (a energia da capa ilustrada, em 3D)
- **Paleta:** `#35B6FF` céu · `#FFB85C` areia · `#FF3B30` vermelho · `#FFD23F` amarelo · `#2D7DFF` azul · `#120A1E` contorno
- **Luz e pós:** toon de 3 faixas com sombra azulada, luz de contorno, brilho duro, nuvens de bordas duras,
  quase sem névoa, sem tonemapping (cores exatas), saturação +30 %.
- **Proporções:** 2,5 cabeças de altura (cabeça 0,34 m), olhos grandes (0,095 m), sobrancelhas inclinadas, mais caretas.
- **Materiais:** cores lisas + contorno preto de 1,4 cm em tudo o que mexe; cenário facetado (7 lados) e chão em manchas.
- **Interface:** Bangers (banda desenhada), painéis azuis com contorno preto de 7 px e sombra dura, números inclinados −8°.

## Direção C — "Miniatura Dourada" (diorama de plasticina ao fim da tarde)
- **Paleta:** `#FFC89A` horizonte · `#D99C6C` areia · `#C8553D` terracota · `#5B8E7D` verde-sálvia · `#F4E285` creme · `#6F8FC2` céu
- **Luz e pós:** sol baixo (14°) cor de laranja, sombras compridas, névoa rosada densa, ACES, profundidade de campo
  (desfoca perto e longe, como uma maquete fotografada), vinheta.
- **Proporções:** 2,8 cabeças, corpo mais largo (+18 %), pneus 18 % maiores, olhos pequenos.
- **Materiais:** plasticina mate (rugosidade 0,92) com marcas de dedos (relevo de ruído), dourado pintado em vez de cromado.
- **Interface:** Fredoka, painéis cor de creme com cantos de 40 px, texto castanho, tudo muito suave.

## Notas honestas
- O boneco e o kart são **provas de estilo**, feitos por código no Blender em 1 hora. Os 24 pilotos finais serão modelados
  a sério (rosto, mãos, roupa, rig e animações) depois de escolhida a direção.
- A pista é um oval simples só para luz e materiais; os traçados reais vêm na fase 5.
- As capturas são por software (lavapipe): mostram os efeitos do Forward+, mas sem anti-aliasing temporal.
