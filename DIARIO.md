# DIÁRIO — ITM Kart Remake (Godot 4)

> Contexto para qualquer sessão nova do Claude. **Lê isto primeiro**, depois `docs/` e o briefing
> (`ITM_KART_REMAKE_PROMPT.md`, que o Augusto anexa ao chat). Atualizar no fim de cada alteração.

## Estado atual (2026-12-17)
- **Agora:** ver "NOVO ALVO DE ESTILO" abaixo. Nada de .exe até o estilo estar decidido (pedido dele).
- **Fase 0: feita.** Godot 4.8-stable, projeto criado, .exe "olá mundo" exportado (cubo 3D a rodar).
- **.exe confirmado no Windows pelo Augusto (17/12, 16:36):** abre e mostra a cena igual à captura do lavapipe.
- **Fase 1: Augusto escolheu a direção A "Brinquedo Solar" (17/12 17:29)** para o piloto e o kart de prova. Pediu: refazer karts e pilotos do zero, corpos corretos (nada de peças coladas com formas óbvias), muitos polígonos não faz mal, **cada kart único** (pode mudar as ideias dos karts para melhores). Vai mandar texturas do Poly Haven.
- (antigo) **Fase 1:** Tabela de traços e 3 direções com renders em `docs/DIRECOES_VISUAIS.md`.
  Falta: ele escolher A, B, C ou uma mistura → escrever `docs/ESTILO.md` e começar a fase 2.
- **Push:** a partir de 17/12 17:29 o Augusto deu acesso à app Claude no GitHub. Antes disso, a sessão **não conseguiu fazer push** (a app Claude do GitHub não está instalada
  na conta/organização `Shiza-ano`). Os commits ficaram locais e o Augusto recebeu um ZIP com o repositório.
  Se o repositório remoto estiver vazio, pede-lhe esse ZIP (ou que instale a app e repete o push).

## Decisões em vigor
- **17/12 17:22 — Augusto confirmou Godot** (perguntou pelo Unreal, mostrei os prós e contras e ficou Godot).
- **O trabalho é todo feito neste ambiente na nuvem** (o Augusto não quer usar o Claude Code no PC). O jogo é sempre um .exe.
- **Qualidade 3D:** os bonecos da fase 1 eram provas rápidas feitas com primitivas. O Augusto achou-os "AI slop" e com razão.
  Daqui para a frente: malha base a sério (quads, loops na cara e nas articulações), shape keys para expressões,
  rig com pesos, roupa e cabelo como peças próprias, texturas pintadas por bake (AO, curvatura, gradientes),
  karts hard-surface com bevels, painéis e bake de normais. Primeiro 1 piloto e 1 kart para aprovação, depois os 24.
  Bases CC0 (Poly Haven, Kenney, Quaternius) só se o Augusto liberar os domínios (estão bloqueados na rede, 403).
- Skills: `.claude/skills/` (Godot e disciplinas + seleção "studio-*") e `.claude/agents/` (17 especialistas). Sem hooks.

| Decisão | Valor | Porquê |
|---|---|---|
| Motor | Godot **4.8-stable**, Forward+ | Versão estável mais recente a 17/12/2026 |
| Linguagem | GDScript com tipos | Briefing §5.2 |
| Identificadores | inglês; textos do jogo em PT-PT (CSV de tradução a partir da fase 6) | Briefing §5.1 |
| Pastas | `scenes/`, `scripts/`, `shaders/`, `art/`, `assets/fonts/`, `lab/` (só testes), `tools/` (scripts Blender e render), `docs/`, `tests/` | |
| Export | preset "Windows Desktop", PCK embutido no .exe, exclui `lab/ tools/ tests/ docs/ shots/ art/proto/` | |
| Modelos 3D | Blender 5.3 por Python (`pip install bpy`) → `.glb` → Godot. Materiais por **nome** (`paint`, `skin`, `cap`…) e o estilo aplica-os no Godot | Sem modelador humano |
| Fontes | OFL, de `github.com/google/fonts` (Lilita One, Bangers, Fredoka). Licença em `assets/fonts/OFL.txt` | |

## Ambiente (refazer numa sessão nova, ~3 min)
```bash
V=4.8-stable
curl -sLO https://github.com/godotengine/godot/releases/download/$V/Godot_v${V}_linux.x86_64.zip && unzip -o Godot_*.zip
ln -sf $PWD/Godot_v${V}_linux.x86_64 /usr/local/bin/godot
curl -sL -o t.tpz https://github.com/godotengine/godot/releases/download/$V/Godot_v${V}_export_templates.tpz
D=~/.local/share/godot/export_templates/4.8.stable; mkdir -p $D
unzip -joq t.tpz 'templates/windows_*x86_64*' 'templates/version.txt' -d $D && rm t.tpz
apt-get install -y mesa-vulkan-drivers   # Vulkan por software (lavapipe) para ver o Forward+
pip install bpy --break-system-packages  # Blender 5.3 em Python
```
- Ver o jogo: `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json xvfb-run -a godot --path . --rendering-driver vulkan --write-movie shots/f.png --fixed-fps 30 --quit-after 8 <cena>` (~9 s por frame a 1280×720).
- Exportar: `godot --headless --path . --export-release "Windows Desktop" build/ITM_Kart.exe`
- Testar os dados exportados: `godot --headless --path . --export-pack "Windows Desktop" build/t.pck && godot --headless --main-pack build/t.pck --quit-after 120`
- **Wine não funciona** neste ambiente (crasha até com `cmd /c echo`). O .exe em si não pode ser corrido aqui; testa-se o PCK.
- Referências: `git clone --depth 1 --filter=blob:none --no-checkout -b online https://github.com/Shiza-ano/ITM-KART-V0 v0`
  e sparse-checkout dos `.cs`/`.py`. Skills: `git clone --depth 1 https://github.com/gamedev-skills/awesome-gamedev-agent-skills skills`.

## Pipeline de modelos 3D (em vigor desde 17/12)
- **Escultura por SDF** (`tools/sdf/`): formas com uniões suaves (como plasticina) e cortes (órbitas, boca, costuras);
  uma **malha por material** (roupa por cima do corpo, bainhas limpas). `sdf.py` = núcleo, `rig.py` = esqueleto e IK
  (de pé / a conduzir, o banco ajusta-se ao braço do piloto), `chars.py` = pilotos, `karts.py` = karts.
- `python3 tools/sdf/build.py <nome> pe|kart:<kart> [voxel]` → `art/chars|karts/*.glb` (≈20–90 s). Pilotos a 3,5 mm,
  karts a 6 mm (a 3,5 mm o Rabelo esgota os 7 GB de RAM).
- `tools/blender/sdf_to_glb.py`: suaviza, reduz (≈160 mil triângulos por modelo), oclusão cozida nos vértices (Cycles).
- No Godot, `scripts/core/mat_lib.gd` dá o acabamento por nome de material: `eye_<hex>` (shader de olho com íris),
  `*_fur`, `*_fabric`, `*_wood|_rust|_leather` (texturas Poly Haven), `vidro`.
- Ver: `tools/render_view.sh <glb,glb> 34|frente|lado|tras|rosto <out.png> [--spacing=0] [--zoom=2]`.
- Texturas Poly Haven em `art/textures/polyhaven/` (22, 2K: albedo/normal/rough em JPG); HDRIs em `art/hdri/` (6, 2K EXR ZIP —
  o Godot não lê EXR DWAA). Originais 4K ficam fora do repositório. Modelos Poly Haven (rochas, plantas) ainda por converter.

## Plano (fases do briefing §8) e tarefas
- [x] F0 Preparação
- [ ] F1 Estilo — escolha do Augusto → `docs/ESTILO.md`
- [ ] F2 Condução — kart físico (decidir: RigidBody3D vs. raycast-vehicle próprio; **propor ao Augusto**), drift 3 cores,
      salto+truques, vácuo, câmara, comando, HUD mínimo, bot de teste headless (volta completa, tempo estável)
- [ ] F3 Pilotos (24 + 9 skins + 6 versões) e karts (24 × 5 níveis), seleção, pesos, 24 poderes
- [ ] F4 Itens (11, pesos §7.3) e 7 bots
- [ ] F5 Pistas: Porto e Colégio de Gaia primeiro, depois as outras 16; obstáculos A-B
- [ ] F6 Menus (menu principal tipo "capa": pilotos e karts em pose, com expressões — pedido EXTRA), garagem, história, Free Play, opções, save, admin
- [ ] F7 Som (música do João Barroso, efeitos, vozes, motor com tom por rotações)
- [ ] F8 Online (propor opções: ENet LAN / backend / relay próprio / WebRTC; a escola bloqueia UDP)
- [ ] F9 Polimento, ZIP < 1 GB, requisitos medidos

## Pedidos extra do Augusto (17/12)
- Menu com personagens e karts em posições e expressões dinâmicas, ao estilo de uma capa ilustrada (karts no ar, caretas).
- Dar mais vida às personagens: movimento, expressões, sons.
- Fazer tudo até ao fim, uma fase de cada vez, sempre testado.

## Opinião do Augusto sobre o teste (17/12 19:10)
- **Karts: aprovados** ("parecem bons"). Mantém-se o método SDF para os karts.
- **Pilotos: reprovados** ("feios e assustadores", mistura realismo com jogo). Quer o estilo dos jogos de heróis
  mobile que mandou como referência (5 modelos de estudo em `build/ref/`, FORA do repositório e do .exe; nunca copiar).
  O que se aprendeu: 10–28 mil triângulos por personagem, peças separadas (cabeça, cabelo, chapéu, sobrancelhas),
  formas robustas com arestas definidas (não "bolhas"), **cara pintada na textura** (olhos gráficos com contorno, sem
  globos oculares), uma textura 1024² pintada à mão com sombras suaves, ~70–100 ossos.
- **Dino tem de ter os acessórios do original:** boné amarelo com pala e botão, óculos de sol cor-de-rosa com hastes,
  manchas azul-claro, espinho amarelo, garras azul-claro. Ver os outros pilotos no original (`ITMElencoHD.cs`) antes de os fazer.
- Próximo: novo método para pilotos (Blender, peças com bevel + atlas pintado por código + caras em textura).

## NOVO ALVO DE ESTILO (17/12 20:50) — LER PRIMEIRO
- O Augusto **rejeitou o estilo "fofinho"** (v3/v4): "parece muito o original". Quer um remake a sério como nas duas
  imagens que mandou (geradas no ChatGPT, guardadas fora do repositório em `build/ficha/alvo_v5_*.png`):
  proporções de herói (~4 cabeças, pernas e braços compridos), pelo com textura, cabedal gasto, costuras e dobras,
  ténis detalhados, poses com atitude (braços cruzados, mão na anca). Personagens e acessórios do original mantêm-se.
- Este nível (pelo, tecido, dobras) **não sai de peças procedurais** em Python: precisa de escultura/texturas pintadas
  ou de geração imagem→3D (TRELLIS, Hunyuan3D…), que aqui está bloqueada pela rede (HuggingFace dá 403). Decidir com ele.
- Ele vai gerar as fichas novas no ChatGPT a partir das **fichas dos 33 pilotos originais** que lhe mandei em ZIP
  (`tools/assets/ficha_original.py` + `compor_fichas.py`; o .PNG Guy ficou de fora porque no original é só uma imagem).

## Modelos Hunyuan3D pintados por zonas (17/12 21:40)
- O Augusto gerou os 5 pilotos no hy3d.dev (vêm sem cor, 20 mil faces, Gavião virado para +X). Originais fora do repo.
- Método que ele pediu: **separar as cores da ficha e pintar zona a zona, com limites** (nada de colar a imagem).
  `tools/hy3d/paint_zonas_tex.py <nome> <glb> <ficha> <caixas.json> <saída>`: paleta por piloto (cor final + tons de
  sombra da mesma zona, hex tirados da ficha), cada texel vota na zona pelas vistas frente/lado/costas (encaixe pela
  silhueta, oclusão, cos^24), manchas < 220 texels removidas, textura de cores lisas (filtro "Closest").
- Dino: placas amarelas novas no dorso e na cauda (peças à parte). Coxinha: saia de blocos da parte de trás apagada e
  trocada por um anel de 22 blocos brancos iguais. O Gavião fica pior porque a forma gerada (penas grandes atrás)
  não bate com a ficha.
- Versões antigas (por projeção da imagem) em `paint.py` e por face em `paint_zonas.py` — não usar.


## Kuma separado no Blender do Augusto via MCP (18/12)
- Blender MCP (addon "MCP for Blender", porta 9876; `uvx blender-mcp` no claude_desktop_config.json da app MSIX). Ferramentas `mcp__remote-devices__blender__*`.
- `tools/hy3d/refinar.py`: corte em grafo (PyMaxflow, Potts) sobre os votos das vistas; dobras côncavas custam menos (fronteiras ficam nas costuras). Regras: kimono não acima de z=0.30, nem nas mãos (|x|>0.45, z<-0.1) nem nos pés (z<-0.81; as calças acabam em z≈-0.79); escuro na cabeça só em z>0.4; faixa só em z∈[-0.70, 0.00].
- Kuma final (lambda 4.5): pelo 7924, kimono 10044, faixa 1229, sobrancelhas 224, orelhas_dentro 73 + peças à mão (focinho 305, nariz 78, olhos 65+58).
- Passagem das etiquetas: RLE pela ordem das faces do objeto original "olhoesquerdo.ply" (recarregado do .blend guardado), depois separate por material.
- 18/12 tarde: `tools/hy3d/partes.py` separa em 15 PARTES LÓGICAS (cabeça, orelhas dentro E/D, sobrancelhas E/D, peito, casaco, mangas E/D, faixa, calções, braços E/D, pernas E/D). Cada parte tem um núcleo seguro (cor + posição, encolhido 2 anéis, decidido em conjunto com a face gémea espelhada) e o resto é corte mínimo em que as dobras côncavas são quase grátis (0.03) — os cortes caem nas costuras. Entrada: rótulos de cor de refinar.py SEM a regra das mãos ("9,-0.1,-0.81,0.4"). Aplicado no Blender do Augusto (peças com material próprio, kuma_<parte>).
- 18/12 12h: sobrancelhas e orelhas sem núcleo de cabeça à volta (5 anéis) → blocos inteiros; alisamento de fronteiras entre pares; normais suavizadas no Blender do Augusto a partir de uma cópia junta (arestas vivas >55°), para não haver riscas entre peças. Godot usa estas normais no glTF.
- Problemas que só a retopologia resolve: bainhas esfarrapadas (calções, mangas), relevo irregular do hy3d, malha em triângulos que deforma mal em cotovelos/ombros nos emotes.
- Falta (antigo): decote em V ainda serrilhado, restos brancos nos punhos e castanho nas pontas das mangas; depois Dino, Gavião, Coxinha, Cria.

## Pilotos v4 (17/12 20:00–20:45) — feitos e testados, mas estilo rejeitado
- `tools/toy/ficha.py` + `ficha_build.py <nome>`: os 5 pilotos copiados da ficha fofinha (`build/ficha/alvo.png`),
  ~1 m de altura, 43–78 mil triângulos, e uma folha de comparação lado a lado em `/tmp/cmp_<nome>.jpg` (8 s por piloto).
- **Esqueleto que funciona** (fica para os próximos): `toy.py` tem `with T.on("osso"):` e `export(..., bones=...)`.
  Cada peça fica 100 % num osso (peças rígidas = nada estica nem rasga). 16 ossos humanoides + cauda/asas.
- Teste automático: `godot --headless --path . -s tests/test_pilotos.gd` → verifica esqueleto, ossos, ligação das
  malhas e pesos; resultado a 17/12: **0 erros**. `lab/viewer.gd -- --pose=teste` mostra uma pose para ver a olho.

## Pilotos v2 (17/12 noite) — substituídos pelos v4
- `tools/sdf/chars2.py` (o `build.py` usa-o por defeito; `ITM_STYLE=1` volta ao v1). Formas robustas, cabeça ~40 %,
  mãos/pés grandes, ~37 mil triângulos, gradiente pintado + oclusão nos vértices.
- **Cara pintada por shader** (`shaders/face.gdshader`): olhos (branco+pupila, botão preto, feliz ^^), pálpebra
  inclinada, sobrancelhas, boca (aberta com dentes e língua / linha / nada), bochechas. Os números de cada piloto
  vão para `art/chars/<nome>.face.json` (centro e eixos da cabeça já em coordenadas do Godot) e o `mat_lib.gd` lê-os.
  Expressões no jogo = mudar uniforms.
- Dino com boné amarelo (pala + botão) e óculos de sol rosa, como no original.
- **Galeria** `scenes/gallery/gallery.tscn` é a cena principal por agora (.exe v0.1.0, 168 MB, ZIP 98 MB):
  8 itens, ←/→, arrastar, roda do rato, Espaço, Esc. `-- --item=N` abre num item (para capturas).
- Export: exclui as texturas/HDRIs que a galeria não usa (ver `exclude_filter`); `*.json` incluído.
- HDRIs passaram a `.hdr` (o Godot não lia os EXR comprimidos do Blender).
- Referências de estudo (17 modelos de jogos de heróis) em `/home/claude/ref` e `build/ref/` — nunca no repositório.

## Teste de modelos (17/12) — pilotos reprovados, karts aprovados
- 5 pilotos (corpos diferentes): Kuma (peluche), Dino (dinossauro), Gavião (ave), Coxinha (comida), Cria do Rio (base humana).
- 3 karts: Barco Rabelo (Kuma ao leme de navio, espadela, pipas), Banana (polpa como banco, cascas como guarda-lamas),
  Nave Hover (4 almofadas de levitação, motores azuis). Folhas: `docs/img/teste_pilotos.jpg`, `docs/img/teste_karts.jpg`.
- Ainda não têm rig/animação (as poses são esculpidas diretamente); expressões também. Próximo passo se aprovar: rig com
  pesos automáticos + shape keys de expressão, e os restantes 19 pilotos / 21 karts.

## Registo
- **2026-12-17** — F0: Godot 4.8 + templates; projeto; cena `scenes/boot/hello.tscn`; .exe exportado (104 MB, 37 MB em ZIP).
  F1: laboratório `lab/style_lab.gd` (pista oval, deserto, kart e piloto de teste do Blender), 3 direções renderizadas.
- **2026-12-17 (noite)** — v3 (peças em Blender) e v4 (cópia da ficha fofinha, com esqueleto e teste 0 erros);
  Augusto mudou o alvo para o estilo "remake a sério"; fichas de 4 vistas dos 33 pilotos originais em ZIP.
- **2026-12-17 (tarde)** — Godot confirmado; skills/agentes em `.claude/`; 28 texturas e 6 HDRIs do Poly Haven
  convertidos; pipeline SDF; 5 pilotos + 3 karts de teste no estilo A.

## Kuma modelado do zero (18/12)
- `tools/modelos/kuma.py`: Kuma construído em código, peça a peça (esferas de quadrados, tubos por anéis, caixas redondas) com Subdivision + Solidify na roupa. Medidas tiradas do modelo hy3d (só como referência, nada copiado).
- 36 objetos, 3981 faces base. Hierarquia: Kuma (raiz no chão) > corpo > cabeca > orelhas/focinho/nariz/boca/olhos/sobrancelhas/tufo; corpo > casaco > gola/mangas/faixa > nó > pontas; corpo > calcoes, braco_* > mao_*; Kuma > perna_* > pe_* > dedos_*. Pivôs nas articulações.
- Coleção "Kuma_novo" no Blender do Augusto, a 1,5 m à direita do modelo antigo. Materiais Kuma_* (cores da paleta da ficha).
- A seguir: esqueleto e pesos para emotes; depois os outros 4 pilotos com o mesmo sistema.
