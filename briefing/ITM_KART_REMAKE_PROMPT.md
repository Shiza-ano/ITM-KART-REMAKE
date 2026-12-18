# ITM Kart: Remake em Godot 4

> **Instruções para o Claude do novo chat.** Este ficheiro é o briefing completo do projeto. Lê-o inteiro antes de fazeres
> o que quer que seja. Ele manda mais do que os teus hábitos, mas o que o Augusto escrever no chat manda mais do que ele.
> Junto com este ficheiro vêm **prints de outros jogos**, escolhidas pelo Augusto como referência visual. Não te vai dizer
> os nomes dos jogos. Usa-as como descrito na secção 6.

---

## 1. Quem, o quê e porquê

- **Dono:** Augusto Santos, aluno do 12.º ano do curso de ITM (Informática e Tecnologias Multimédia) do Colégio de Gaia,
  turma 12ITM2. Escreve em **português de Portugal** e percebe melhor com **números concretos**, por exemplo
  "141 km/h contra 139 km/h" e não "mais rápido".
- **O jogo original:** *ITM Kart*, um jogo de karts feito em Unity 6.3 por 4 alunos em 3 meses, entregue a 7/12/2026.
  Os pilotos são colegas e professores da turma, que aceitaram entrar no jogo. Está no repositório
  `Shiza-ano/ITM-KART-V0`, que é público. O site é https://itmkart.netlify.app.
  - Equipa original: Augusto Santos (personagens, mapas, interface, GDD), João Barroso (mecânicas de condução e banda
    sonora original), Paulo Loureiro (ideia original, testes e erros) e Rodrigo Mourão (testes).
- **O remake:** um ITM Kart novo, **completo**, feito de raiz em **Godot 4**, com interface e estilo visual
  **completamente novos**. O objetivo é ficar o mais bonito e atraente possível: pistas, karts e personagens melhores do
  que no original. O Augusto pediu "triple A". O alvo realista, que já combinámos, é **um indie muito polido**: luz,
  sombras, reflexos, nevoeiro, partículas e pós-processamento de alto nível, num estilo coerente. Não é preciso voltar a
  explicar isto.
- **Entrega:** um **.exe para Windows 10 e 11 (64 bits)**, distribuído num ZIP. Já não é trabalho escolar, por isso não há
  prazo. O Augusto aceita esperar muito e gastar tokens para ficar bem feito.

## 1.1 Regra do ZERO: todo o aspeto visual é refeito de raiz

O Augusto quer **mudar tudo** para um estilo completamente novo. **Nenhum asset visual do original entra no remake.**
Do original só passam as **ideias**: quem são os pilotos e o que os torna reconhecíveis, os poderes, os nomes, os números
de jogo, os temas dos mapas, a música, os sons e as vozes. Tudo o que se vê é refeito do zero no estilo escolhido na fase 1.

| O quê | Quantos | O que se refaz |
|---|---|---|
| Pilotos | 24 | Modelo 3D, materiais, rig, animações (sentado no kart, curvas, levar com um item, vitória, derrota, emotes) |
| Skins | 9 | Modelo próprio de cada uma, no estilo novo |
| Versões das cartas | 6 por piloto | Prateada, Dourada (com aura), Possuída, Equipa Dino e Equipa Magma, como materiais e efeitos novos |
| Karts | 24 × 5 níveis = 120 | Modelo de cada nível, de SUCATA a LENDA, com peças que mudam de nível para nível |
| Cartas e retratos | 33 retratos + molduras por raridade | Arte nova das cartas, molduras das 7 raridades e retratos para a interface |
| Itens | 11 | Modelo 3D de cada item na pista, efeito ao usar e **ícone novo** |
| Efeitos dos poderes | 24 | Partículas, shaders e animações novas |
| Pistas | 18 | **Traçados novos.** Do original fica só o tema e o sítio (Porto, Rio, Mónaco…), não o desenho da estrada |
| Cenário e props | Todos | Casas, público, árvores, sinais, obstáculos A-B, tudo novo |
| Fotos das pistas | 18 | Novas, tiradas do jogo novo, para os menus e para o site |
| Imagens dos biomas | 6 | Ilustrações novas para o mapa do modo história |
| Interface | Toda | Menus, HUD, garagem, seleção, resultados, sala online, fontes, ícones e transições |
| Logótipo e ícone do .exe | 1 + ícone | Logótipo novo "ITM Kart" no estilo novo (o nome mantém-se) e ícone do .exe |

Os ficheiros visuais do original (renders dos karts, cartas, fotos dos mapas, malhas "ITM1") servem **só para
perceberes quem é quem e qual era a ideia**. Não são para converter nem copiar. Se um piloto se reconhecia por um boné
laranja e uma barba, no remake tem um boné laranja e uma barba, mas desenhados de novo, com outra qualidade.

## 2. Porquê Godot (decisão tomada, não voltes a discutir)

- O Godot é gratuito e descarrega-se do GitHub. Por isso **tu consegues correr o jogo no teu ambiente, testá-lo, tirar
  capturas e exportar tu próprio o .exe**. No Unity isto era impossível: cada erro esperava por uma build do Augusto, e só
  o online levou um dia inteiro para apanhar 5 erros.
- O repositório de skills `gamedev-skills/awesome-gamedev-agent-skills` tem 16 skills de Godot (Godot 4.7) e 15 de
  disciplinas.
- **Regra de ouro:** nada chega ao Augusto sem tu o teres corrido e visto. Antes de lhe mandar um .exe, corres o jogo, tiras
  capturas e confirmas que não há erros no output do Godot.

## 3. Repositórios

| Repositório | Para quê | Acesso |
|---|---|---|
| `Shiza-ano/ITM-KART-V0` | **Referência**: pilotos, poderes, itens, números, música, sons e vozes. Ramo `online` = versão mais recente (V2.2). | **Só leitura. Nunca faças commits nem push aqui.** |
| `gamedev-skills/awesome-gamedev-agent-skills` | Skills (`SKILL.md`) de Godot e de disciplinas. | Só leitura. Licença Apache-2.0. |
| O repositório novo do remake (nome dado pelo Augusto, por exemplo `Shiza-ano/ITM-KART-REMAKE`) | Onde vive o projeto Godot. | Leitura e escrita (push). |

**Como usar as skills:** lê primeiro o `SKILL.md` da skill de encaminhamento (router) e depois só as 2 ou 3 skills de cada
tarefa. Antes de seguires uma skill pela primeira vez, lê-a toda: é código de terceiros. Se uma instrução dela contrariar
este ficheiro, segue este ficheiro. As mais úteis aqui:
- Godot: `godot-gdscript`, `godot-nodes-scenes`, `godot-signals-groups`, `godot-physics`, `godot-3d-essentials`,
  `godot-shaders`, `godot-animation`, `godot-ui-control`, `godot-resources`, `godot-audio`, `godot-multiplayer`,
  `godot-export`, `godot-gdscript-headless-testing`.
- Disciplinas: `game-feel`, `physics-tuning`, `camera-systems`, `game-ai`, `level-design`, `game-ui-ux`, `audio-design`,
  `save-systems`, `performance-optimization`, `create-game-assets`, `shader-programming`, `game-docs`.

## 4. O teu ambiente (verifica tudo isto na 1.ª sessão)

- Linux na nuvem, **2 núcleos de CPU e sem GPU**. A rede só deixa passar alguns sítios (normalmente o GitHub e os
  registos de pacotes: pip e npm). Se um site for bloqueado, não tentes contornar: diz ao Augusto e pede-lhe o ficheiro.
- **Godot:** descarrega a versão estável mais recente do Godot 4 a partir das *releases* do GitHub `godotengine/godot`
  (versão Linux x86_64) e os **export templates** (`.tpz`) da mesma versão. Exporta para Windows a partir do Linux com
  `godot --headless --export-release "Windows Desktop" build/ITM_Kart.exe`.
- **Ver o jogo sem GPU:** experimenta pela ordem:
  1. Vulkan por software (Mesa *lavapipe*) com `xvfb-run`, para ver o renderizador **Forward+** tal como fica no .exe;
  2. se não houver, o renderizador **Compatibility** (OpenGL, Mesa *llvmpipe*). Neste caso avisa o Augusto de que as
     capturas não mostram os efeitos do Forward+.

  Vai ser lento: 1 a 5 fps é normal. Para testes, usa resoluções pequenas e capturas de frames isolados. Para provar que
  o jogo funciona, usa **testes automáticos headless**: um bot conduz uma volta inteira, um script confirma que não há
  erros, que o kart acaba a volta e quanto tempo demora.
- **Modelos 3D:** não há modelador humano. Opções, por ordem:
  1. **Blender por Python** (o `bpy` vem do pip; se não der, o Blender do GitHub ou de onde a rede deixar), para gerar
     malhas, texturas e LODs por código;
  2. **assets CC0** (Kenney, Quaternius, Poly Haven). Se a rede bloquear, pede ao Augusto para os descarregar e anexar;
  3. modelação procedural direta em Godot (`SurfaceTool`, `CSG`), só para protótipos.

  Os modelos `.bytes` "ITM1" do jogo original servem de referência de forma e de cor, não de qualidade final.
- **Imagens geradas:** podes fazer *concept art* rápido com renders do Blender ou do Godot. Nunca uses fotos de pessoas
  reais tiradas da internet.

## 5. Regras de trabalho

1. **Português de Portugal** em tudo o que o jogador vê e no que escreves ao Augusto. Código e nomes de ficheiros podem ser
   em inglês ou em português, mas escolhe um e mantém-no. Recomendo **identificadores em inglês e textos do jogo em PT-PT**,
   com os textos num ficheiro de tradução (CSV do Godot), para poder haver inglês mais tarde.
2. **GDScript com tipos** (Godot 4). Usa C# só se houver uma razão forte, e diz qual.
3. **Uma fase de cada vez** (secção 8). Cada fase acaba com:
   - um **.exe** que tu próprio exportaste e testaste;
   - **capturas** do que mudou;
   - uma lista curta do que o Augusto deve testar;
   - um commit com uma mensagem clara em PT-PT.
4. **Antes de construir uma coisa grande e difícil de desfazer** (estilo visual, física da condução, estrutura de cenas,
   escolha da solução online), propõe e espera pela escolha do Augusto. Para o resto, decide e diz o que decidiste.
5. Mantém um ficheiro `DIARIO.md` no repositório do remake com o que foi feito, as decisões em vigor e o que falta. Uma
   sessão nova começa por lê-lo.
6. Respostas finais curtas, com números concretos. O Augusto não precisa do relato dos passos.
7. **Desempenho alvo:** 60 fps em 1080p numa placa gráfica média de 2020 (por exemplo GTX 1650), e 30 fps numa gráfica
   integrada recente, nas definições baixas. Tem de haver um menu de qualidade (Baixo, Médio, Alto e Ultra).
8. **Tamanho alvo do ZIP:** menos de 1 GB. Comprime as texturas (VRAM compression), usa LODs e não metas áudio WAV na
   build.
9. Créditos: as personagens são pessoas reais da turma com autorização. Mantém isso nos créditos, e mantém também os créditos
   da equipa original e das licenças de terceiros (CC0, OFL, Apache).

## 6. As prints de referência (visuais)

O Augusto vai anexar prints de jogos que ainda está a escolher, sem nomes. Para cada print:
1. Descreve em 1 ou 2 linhas o que vês: paleta, tipo de luz, nível de detalhe, forma das personagens, interface, câmara.
2. Junta tudo numa **tabela de traços** e marca os que se repetem em várias prints. São esses que ele quer.
3. A partir daí, propõe **3 direções visuais** diferentes entre si. Cada uma traz:
   - um nome;
   - a paleta em 5 ou 6 cores hex;
   - a luz e o pós-processamento;
   - as proporções das personagens;
   - os materiais;
   - o estilo da interface;
   - **uma imagem de prova**: um render teu de uma pista simples com 1 kart e 1 piloto nesse estilo.
4. Não copies personagens, logótipos nem marcas de nenhum desses jogos. Usa-os só como ambiente e qualidade.
5. O Augusto escolhe uma direção, ou mistura. Escreve a escolhida em `docs/ESTILO.md` (cores, materiais, luz, regras) e
   segue-a no jogo inteiro.

## 7. O conteúdo do jogo (o que passa do original para o remake)

> Os números exatos estão no repositório de referência (ramo `online`). Os caminhos são relativos a
> `Assets/ITM_Jogo/Scripts/`. **Lê-os em vez de inventar.** Os números abaixo são os mais importantes, para teres a ideia
> geral.

### 7.1 Pilotos (24, mais 9 skins)
Raridades: Comum, Raro, Super Raro, Épico, Mítico, Lendário e Celestial.

| Piloto | Raridade | Poder | O que faz | Skins |
|---|---|---|---|---|
| Paulo | Comum | Camisa do Baiano | Escudo durante 6 s | Mecha Paulo |
| Mourão | Comum | Pastel de Nata | Lança uma nata para a frente | |
| Jhonny B. | Comum | Óleo de Barba | Mancha de óleo atrás | |
| MJC | Comum | Cartão Vermelho | Bomba à frente, rebenta numa área de 6 m | |
| Francesinha | Raro | Tornado Picante | Tornado de 60 m que faz rodar o 1.º kart que apanhar | |
| Vicente | Raro | Cabeçada | Remata uma bola para a frente | |
| Paula | Raro | Caracóis | Bolha de 6 s que protege e puxa moedas | |
| Santos | Super Raro | Zero Medo das Curvas | 3 turbos curtos | Santos Gym |
| Hélder | Super Raro | Descida de Ski | 3 turbos, cada um com escudo | |
| Cria do Rio | Super Raro | Chinelo Voador | 3 chinelos seguidos | Guna do Porto |
| Coxinha | Super Raro | Crocância | Coxinha gigante a rolar 5 s, empurra os karts | |
| Team Dino Guy | Épico | Bolas da Team Dino | 2 bolas de picos teleguiadas | Team Magma Guy |
| .PNG Guy | Épico | Fundo Transparente | Intangível 5 s | |
| Gavião | Épico | Voo Rasante | Mergulha à frente do kart da frente e fá-lo rodar | |
| Kuma | Mítico | Ippon | Agarra o kart da frente e atira-o para trás | |
| Magma | Mítico | Rasto de Lava | Turbo forte com lava atrás | |
| Mei Vox | Mítico | Nota Alta | Onda de som, faz rodar quem estiver a 10 m | Mei Sakura |
| Rui Turbo | Mítico | Pit Stop Perfeito | Turbo de 3 s com escudo | Rui Retro |
| Paulo Animatronic | Lendário | Susto da Meia-Noite | Rebenta à volta e faz rodar quem estiver a 12 m | Paulo Golden |
| Dino | Lendário | Ovos em Órbita | 3 ovos à volta e +10 % de velocidade | Mecha Dino |
| João o Sujo | Lendário | Nuvem de Moscas | Trovoada por cima de si durante 8 s | João o Limpo |
| Mentelisa | Lendário | Hipnose | Os 3 da frente andam aos ziguezagues 4 s | |
| Dragão Azul | Lendário | Sopro Azul | Voa 6 s por cima da pista, imune a tudo | |
| Espectro | Celestial | Tempo Parado | Os outros em câmara lenta e ele em modo lenda | |

- **Aparência de cada piloto:** `Assets/ITM_Personagens/` (`ITMElencoHD.cs` é gerado por `Ferramentas/personagens_hd.py`;
  o dicionário `EXTRA` tem roupas e cores) e as cartas em `Assets/ITM_Jogo/Resources/ITM_UI/`. O Kuma é o urso de peluche
  do Paulo, de quimono com faixa preta. No remake, **refaz** todos do zero no estilo novo, mas mantém o que os torna
  reconhecíveis: cores, roupa, acessórios e silhueta.
- **Peso do piloto** (`ITMClasses.cs`): LEVE, MÉDIO ou PESADO.

  | | Velocidade | Aceleração | Viragem | Massa nos choques |
  |---|---|---|---|---|
  | LEVE | ×0,98 | ×1,12 | ×1,08 | ×0,7 |
  | MÉDIO | ×1 | ×1 | ×1 | ×1 |
  | PESADO | ×1,02 | ×0,90 | ×0,94 | ×1,4 |

- **Versões das cartas:** Normal, Prateada (compra-se com moedas), Dourada (nível 5 de maestria, com aura), Possuída,
  Equipa Dino e Equipa Magma. Há exceções: o Dino, o Mecha Dino, o Magma e o Espectro não têm versões de equipa. Estão em
  `ITMMaestria.cs` → `ITMVariantes`.

### 7.2 Karts (24, em 6 biomas, com 5 níveis)
- Níveis: SUCATA, REMENDOS, PINTADO, TURBO e LENDA. São precisos 0, 8, 16, 26 e 40 "gomos" de melhoria.
- Biomas e karts. A raridade do bioma é a raridade dos karts dele.

  | Bioma | Raridade | Karts |
  |---|---|---|
  | Porto | Comum | Kart do Colégio, Barco Rabelo, Elétrico 67, Trono |
  | Atlântico Norte | Raro | Chuveiro, Trenó a Jato, Kart Vulcão, Tanque |
  | Brasil | Super Raro | Banana, Pizza, Fusca de Carnaval, Kombi da Praia |
  | Faroeste | Épico | Taco, Broca, Diligência do Xerife, Esqueleto T-Rex |
  | Riviera do Futuro | Mítico | JDM 09, Fórmula Riviera, Nave Hover, Ninja |
  | Reino do Espectro | Lendário | Dragão, Abóbora Assombrada, Pesadelo, Kart ITM Coroa |

- Velocidade de ponta em LENDA nas pistas A-B (`KmhBioma` em `ITMGaragemTeste.cs`), na ordem dos karts:
  - Porto: 121, 123, 125, 127
  - Atlântico Norte: 126, 128, 129, 131
  - Brasil: 128, 129, 131, 133
  - Faroeste: 132, 133, 135, 137
  - Riviera do Futuro: 135, 136, 138, 140
  - Reino do Espectro: 137, 138, 140, 143

  Nas pistas de 3 voltas a velocidade é 20 km/h menor. Aceleração, manobra e força estão nas tabelas `maxAcel`, `maxMan` e
  `maxForca` do mesmo ficheiro (por exemplo, a aceleração vai de 10,8 a 13,6).
- Os renders de cada kart em cada nível estão em `Site/img/karts/<id>_<nível>.webp`. Servem só para perceber a ideia de cada kart.
  No remake, os 120 modelos são feitos do zero no estilo novo.

### 7.3 Itens e caixas
Pesos reais do sorteio (`ITMItens.cs`), conforme a posição no pelotão:

| Posição | Itens (peso) |
|---|---|
| **À frente** (1.º quarto do pelotão) | Óleo 20, Bola 20, Muro 15, Escudo 15, Fumo 15, Turbo 8 |
| **No meio** (25 % a 60 %) | Bola 17, Nata 15, Turbo 12, Triplo Turbo 11, Bola de Picos 10, Óleo 10, Fumo 9, Muro 8, Escudo 8 |
| **Lá atrás** (últimos 40 %) | Triplo Turbo 20, Modo Lenda 14, Bola de Picos 13, Nata 13, Turbo 12, Trovoada 12, Bola 10, Escudo 6 |

O que cada item faz:
- Turbo: 2,2 s.
- Escudo: 9 s.
- Triplo Turbo: 3 turbos de 1,6 s.
- Modo Lenda: 7 s a fundo e invencível.
- Bola de Picos: vai direita ao 1.º lugar.
- Muro: fica 4 m atrás.
- Fumo: fica 5 m atrás.
- Trovoada: um raio em cada um dos outros karts.

Os ícones originais estão em `Resources/ITM_UI/Itens/`. No remake, os ícones, os modelos e os efeitos dos itens são todos novos.

### 7.4 Condução (a parte mais importante do jogo)
Os valores e a lógica estão em `ITMConducao.cs` e `ITMPowerups.cs`.
- Teclas: W/↑ acelerar, S/↓ travar e marcha-atrás, A/D/←/→ virar, **Shift** drift, **Espaço** saltar e fazer truques no ar
  (dá turbo ao aterrar), **E** usar item, **R** voltar à pista, **Esc** pausa.
- Drift com mini-turbo em 3 cores, por esta ordem: azul, laranja e roxo.
- Arranque perfeito: acelerar quando as 5 luzes do semáforo se apagam. No semáforo das corridas de 3 voltas, as luzes
  acendem a cada 0,45 a 0,85 s.
- Vácuo atrás de outro kart.
- Moedas na pista: até 10, e cada uma dá um pouco de velocidade.
- 2 jogadores no mesmo PC em ecrã dividido. O jogador 2 usa as setas, o Shift direito, Enter e Backspace.
- Suporte a **comando** (Xbox e PlayStation) **novo no remake**.
- **A condução tem de ser excelente antes de tudo o resto** (fase 2).

### 7.5 Pistas (18 no original: 12 de 3 voltas e 6 de A para B)
- 3 voltas: Colégio de Gaia, Porto, Rio de Janeiro, Neo Química Arena, Lapónia: Rovaniemi, Base Mecha, Canyon,
  Dino vs Magma, Mónaco, Galactic War, Pizzaria Abandonada, Reino do Espectro.
- A para B (descidas com obstáculos que caem, rolam e esmagam): Porto: Ribeira Abaixo, Rio: Morro Abaixo,
  Açores: Sete Cidades, Canyon: Desfiladeiro, Mónaco: Corniche, Queda do Espectro.
- Os traçados e os objetos estão em `Assets/ITM_Jogo/Editor/Mapas/*.json` (não abras os ficheiros inteiros, que são
  grandes). As fotos estão em `Site/img/mapas/`.
- **Os traçados são novos** (regra do zero, secção 1.1). Dos originais fica o tema e o tipo: 3 voltas ou A para B. O
  Augusto quer **pistas melhores**: mais verticalidade, atalhos, pontos de referência visuais e mais vida à volta
  (público, trânsito, animais, pássaros).
- O Canyon é um faroeste: sem props de circuito.

### 7.6 Modos
- **Modo História:** 6 biomas por ordem (Porto, Atlântico Norte, Brasil, Faroeste, Riviera do Futuro, Reino do Espectro),
  com 4 corridas cada, ou seja 24 ao todo.
  - Cada corrida dá até 4 estrelas.
  - O boss do Porto pede 16 estrelas, e cada bioma pede mais 2 do que o anterior: o último pede 26.
  - Ganhar a um boss dá o piloto dele.
  - Os bosses têm música própria.
- **Free Play:** qualquer pista, piloto e kart já abertos. Corridas de 3 voltas ou A-B, e 2 jogadores.
- **Jogar com amigos (online):** 2 a 5 jogadores, sem bots. Está explicado em `ONLINE_LEIA-ME.md`.
  - O anfitrião escolhe o mapa e as regras: tudo liberado ou "o meu jogo", velocidade igual ou não, itens, poderes e voltas.
  - Pontos 10, 8, 6, 4 e 2.
  - Votação de revanche durante 20 s.
  - A corrida acaba 30 s depois de o 1.º chegar.
  - Frases rápidas nas teclas 1 a 4.
  - Missões "Piloto Online" (3 corridas, dá 1500 moedas) e "Rei da Sala".
- **Progressão:**
  - moedas e joias;
  - garagem com melhorias;
  - maestria por piloto: título no nível 2, emote exclusivo no nível 4, versão dourada no nível 5, e depois "fama" até ao
    título Imortal;
  - missões e evento da semana;
  - guardar e carregar uma cópia da conta.
- **Comandos de admin** (`ITMAdmin.cs`): mantém um equivalente, incluindo o **modo apresentação** (CTRL+SHIFT+ALT+A abre
  tudo, e carregar outra vez volta à conta normal).

### 7.7 Som
- **Banda sonora original do João Barroso**, com músicas gerais, músicas por mapa e música de boss. Está em
  `Assets/ITM_Jogo/Resources/ITM_Musica/`.
- Efeitos em `Resources/ITM_Sons/` e vozes das personagens em `Resources/ITM_Vozes/` (ver `Ferramentas/sons/`).
- Reaproveita os ficheiros. Converte para OGG Vorbis se for preciso, e usa os *buses* de áudio do Godot: Música, Efeitos,
  Vozes e Motor, cada um com volume próprio nas opções.
- **Som de motor a sério**: um *loop* com o tom ligado às rotações. No original ficou por fazer.

## 8. Fases

| Fase | Entrega | Pronta quando… |
|---|---|---|
| **0. Preparação** | Godot e templates instalados; projeto vazio no repositório novo; `DIARIO.md`; um .exe "olá mundo" exportado | O .exe abre uma cena 3D com um cubo e foi exportado por ti |
| **1. Estilo** | Tabela de traços das prints e 3 direções visuais com render de prova; `docs/ESTILO.md` com a escolhida | O Augusto escolheu |
| **2. Condução** | 1 kart, 1 pista de teste; drift e mini-turbo, saltos e truques, vácuo, câmara, comando; HUD mínimo | Testes headless a passar (volta completa sem erros, tempo de volta estável) e o Augusto aprova a sensação |
| **3. Pilotos e karts** | Os 24 pilotos e os 24 karts × 5 níveis no estilo novo; seleção; pesos; poderes | Todos aparecem e todos os poderes funcionam em teste |
| **4. Itens e bots** | Caixas e sorteio com os pesos da 7.3; 7 bots com IA de corrida (linha ideal, uso de itens, dificuldade) | Uma corrida de 3 voltas com 8 karts acaba sem ninguém ficar preso |
| **5. Pistas** | Primeiro Porto e Colégio de Gaia, depois as outras 16; objetos A-B | Cada pista: volta de bot sem ficar preso, 60 fps no alvo, captura aprovada |
| **6. Menus e progressão** | Menu principal, garagem, modo história, Free Play, opções (qualidade, áudio, teclas), save | Um jogo novo vai do menu ao fim do Porto sem erros |
| **7. Som** | Música, efeitos, vozes e motor, todos ligados | Nenhuma ação importante fica em silêncio |
| **8. Online** | Rede local (ENet) e internet | 2 instâncias ligadas no teu ambiente acabam uma corrida juntas |
| **9. Polimento e lançamento** | Desempenho, tamanho, ícone, nome do .exe, créditos, atualização do site | ZIP com menos de 1 GB e lista de requisitos medida |

**Online no Godot (decide na fase 8, não antes):** o Godot não tem um serviço de Relay como o da Unity. Antes de escolher,
apresenta ao Augusto as opções com prós e contras:
- rede local com ENet, que é simples;
- um serviço de backend para Godot;
- um relay próprio;
- WebRTC com servidor de sinalização.

Lembra-te de que a rede da escola bloqueia UDP e que, no original, o "modo escola" com WebSocket foi a solução.

## 9. Primeira mensagem do novo chat (o que fazer já)

1. Lê este ficheiro todo.
2. Liga os 3 repositórios da secção 3. Se o repositório novo ainda não existir, pede ao Augusto o nome exato.
3. Faz a **fase 0**, mostra a tabela de traços das prints (secção 6) e faz **uma pergunta de cada vez** sobre o que faltar.
4. Começa a **fase 1** e manda as 3 direções visuais com imagens.
