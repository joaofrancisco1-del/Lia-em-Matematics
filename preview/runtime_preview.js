(() => {
  const BASE = "../lia-em-matematics/";
  const W = 480;
  const H = 270;
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;

  // Integer letterbox scaling (matches Construct 3 letterbox-integer-scale)
  function fitCanvas() {
    const scale = Math.max(1, Math.floor(Math.min(window.innerWidth / W, window.innerHeight / H)));
    canvas.style.width = `${W * scale}px`;
    canvas.style.height = `${H * scale}px`;
  }
  window.addEventListener("resize", fitCanvas);
  fitCanvas();

  // Asset cache
  const imgs = new Map();
  const audioBuffers = new Map();
  let audioCtx = null;
  let bgmNode = null;
  let currentBgm = "";

  function loadImage(relPath) {
    if (imgs.has(relPath)) return Promise.resolve(imgs.get(relPath));
    return new Promise((resolve) => {
      const im = new Image();
      im.onload = () => { imgs.set(relPath, im); resolve(im); };
      im.onerror = () => { imgs.set(relPath, null); resolve(null); };
      im.src = BASE + relPath + "?v=" + Date.now();
    });
  }

  function playSfx(name, vol = 0.35) {
    if (state.mudo) return;
    try {
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const buf = audioBuffers.get("sounds/" + name + ".webm");
      if (!buf) return;
      const src = audioCtx.createBufferSource();
      const gain = audioCtx.createGain();
      gain.gain.value = vol;
      src.buffer = buf;
      src.connect(gain);
      gain.connect(audioCtx.destination);
      src.start();
    } catch (_) {}
  }

  let bgmGainNode = null;
  function applyMuteState() {
    if (bgmGainNode && audioCtx) {
      bgmGainNode.gain.value = state.mudo ? 0 : 0.22;
    }
  }

  function playBgm(name, vol = 0.22) {
    if (currentBgm === name) { applyMuteState(); return; }
    currentBgm = name;
    try {
      if (bgmNode) { bgmNode.stop(); bgmNode = null; }
      if (!name || !audioCtx) return;
      const buf = audioBuffers.get("music/" + name + ".webm");
      if (!buf) return;
      const src = audioCtx.createBufferSource();
      const gain = audioCtx.createGain();
      gain.gain.value = state.mudo ? 0 : vol;
      src.buffer = buf;
      src.loop = true;
      src.connect(gain);
      gain.connect(audioCtx.destination);
      src.start();
      bgmNode = src;
      bgmGainNode = gain;
    } catch (_) {}
  }

  async function preloadAll() {
    const [falas, desafios, c3proj, bosqueLay, menuLay] = await Promise.all([
      fetch(BASE + "files/falas.json").then((r) => r.json()),
      fetch(BASE + "files/desafios.json").then((r) => r.json()),
      fetch(BASE + "project.c3proj").then((r) => r.json()),
      fetch(BASE + "layouts/Bosque.json").then((r) => r.json()),
      fetch(BASE + "layouts/Menu.json").then((r) => r.json()),
    ]);
    const otNames = c3proj.objectTypes.items;
    const ots = {};
    const imgJobs = [];
    await Promise.all(
      otNames.map(async (n) => {
        const ot = await fetch(`${BASE}objectTypes/${n}.json`).then((r) => r.json());
        ots[n] = ot;
        if (ot["plugin-id"] === "Sprite") {
          for (const anim of ot.animations.items) {
            anim.frames.forEach((_f, idx) => {
              imgJobs.push(loadImage(`images/${n.toLowerCase()}-${anim.name.toLowerCase()}-${String(idx).padStart(3, "0")}.png`));
            });
          }
        }
      })
    );
    await Promise.all(imgJobs);
    // Non-blocking background audio preload so Menu renders instantly (< 100ms)
    const audioFiles = [
      ...(c3proj.rootFileFolders?.sound?.items || []).map((it) => "sounds/" + it.name),
      ...(c3proj.rootFileFolders?.music?.items || []).map((it) => "music/" + it.name),
    ];
    if (typeof window.AudioContext !== "undefined" || typeof window.webkitAudioContext !== "undefined") {
      try {
        const tmpCtx = new (window.AudioContext || window.webkitAudioContext)();
        audioCtx = tmpCtx;
        audioFiles.forEach(async (rel) => {
          try {
            const res = await fetch(BASE + rel);
            if (!res.ok) return;
            const arr = await res.arrayBuffer();
            const decoded = await tmpCtx.decodeAudioData(arr);
            audioBuffers.set(rel, decoded);
            if (currentBgm && rel === "music/" + currentBgm + ".webm" && !bgmNode) {
              const name = currentBgm;
              currentBgm = "";
              playBgm(name);
            }
          } catch (_) {}
        });
      } catch (_) {}
    }
    const extractByType = (lay, typeName) =>
      (lay.layers?.[0]?.instances || [])
        .filter((inst) => inst.type === typeName)
        .map((inst) => ({
          type: typeName,
          anim: inst.properties["initial-animation"],
          frameOffset: inst.properties["initial-frame"] || 0,
          x: inst.world.x,
          y: inst.world.y,
          w: inst.world.width,
          h: inst.world.height,
          ox: inst.world.originX,
          oy: inst.world.originY,
          sine: inst.behaviors?.Sine?.properties || null,
        }));
    const solidBoxes = (bosqueLay.layers?.[0]?.instances || [])
      .filter((inst) => inst.type === "SolidoBosque")
      .map((inst) => ({
        x: inst.world.x,
        y: inst.world.y,
        w: inst.world.width,
        h: inst.world.height,
      }));
    return {
      falas,
      desafios,
      ots,
      bosqueAmbient: extractByType(bosqueLay, "AmbienteBosque"),
      bosqueFoliage: extractByType(bosqueLay, "FolhaVento").map((f) => ({ ...f, frame: 0 })),
      menuAmbient: [...extractByType(menuLay, "AmbienteBosque"), ...extractByType(menuLay, "Borboleta")],
      solidBoxes,
    };
  }

  // Game State (mirrors Construct 3 Global Jogo object + Menu/Pause/Save/Bosque/Batalha entities)
  const state = {
    layout: "Menu", // Menu | Historia | Bosque | Batalha
    etapa: 0,
    vidaLia: 20,
    vidaTobias: 20,
    turno: 0,
    fala: "",
    indiceFala: 0,
    emFala: false,
    temEspada: false,
    painelAtivo: false,
    menuAberto: 0, // 0 closed, 1 pause/options, 2 controls guide
    mudo: false,
    avisoTexto: "",
    dadoA: 3,
    dadoB: 5,
    alvo: 8,
    op: "",
    ajuste: 0,
    resultado: 0,
    runaAtual: 0,
    chaveDesafio: "R1",
    quadroIdx: 0,
    fadeAlpha: 0,
    camX: 0,
    lia: {
      x: 120, y: 150, dir: "frente", mirror: false,
      escudo: false, dashTimer: 0, recargaDash: 0, dashDX: 1, dashDY: 0,
      animTime: 0, flashTimer: 0, splashTimer: 0, stepTimer: 0,
    },
    bloqueioZona1: true,
    cortinaLuz: true,
    portaoAberto: false,
    portaoY: 150,
    espadaNoPedestal: true,
    cenaEspadaVisivel: false,
    tobiasAcordado: false,
    shakeTimer: 0,
    pulsarCooldown: 1.4,
    aneis: [],
    particulas: [],
    gusts: [],
    butterflies: [],
    windTimer: 2.2,
    butterflyTimer: 1.8,
    promptAlvo: null,
    gatilhos: {
      zona1: { x: 300, y: 142, w: 76, h: 80, ativo: true, auto: false },
      placa1: { x: 520, y: 126, w: 58, h: 64, ativo: true, auto: false },
      placa2: { x: 700, y: 126, w: 58, h: 64, ativo: true, auto: false },
      mancha: { x: 900, y: 130, w: 64, h: 64, ativo: true, auto: false },
      ponte_antes: { x: 1080, y: 150, w: 36, h: 110, ativo: true, auto: true },
      ponte_depois: { x: 1265, y: 150, w: 36, h: 110, ativo: true, auto: true },
      pedra_antes: { x: 1540, y: 150, w: 36, h: 110, ativo: true, auto: true },
      altar: { x: 2240, y: 150, w: 68, h: 72, ativo: true, auto: false },
      santuario: { x: 2640, y: 146, w: 72, h: 84, ativo: true, auto: true },
      tobias: { x: 3120, y: 150, w: 36, h: 110, ativo: true, auto: true },
    },
    batLiaAnim: "parada",
    batLiaTime: 0,
    batTobiasAnim: "parado",
    batTobiasTime: 0,
    batTobiasFlash: 0,
    batLiaFlash: 0,
    diceRollTimer: 0,
    time: 0,
  };

  let FALAS = {};
  let DESAFIOS = {};
  let OTS = {};
  let BOSQUE_AMBIENT = [];
  let BOSQUE_FOLIAGE = [];
  let MENU_AMBIENT = [];
  let SOLID_BOXES = [];

  const menuButtons = [
    { acao: "jogar", anim: "jogar", x: 240, y: 110, w: 128, h: 24 },
    { acao: "continuar", anim: "continuar", x: 240, y: 140, w: 128, h: 24 },
    { acao: "controles", anim: "controles", x: 240, y: 170, w: 128, h: 24 },
    { acao: "som", anim: "som", x: 240, y: 200, w: 128, h: 24 },
  ];
  const pauseButtons = [
    { acao: "som", anim: "som", x: 240, y: 88, w: 128, h: 24 },
    { acao: "controles", anim: "controles", x: 240, y: 114, w: 128, h: 24 },
    { acao: "salvar", anim: "salvar", x: 240, y: 140, w: 128, h: 24 },
    { acao: "menu", anim: "menu", x: 240, y: 166, w: 128, h: 24 },
  ];
  const gearBtn = { acao: "config", anim: "config", x: 462, y: 16, w: 24, h: 24 };
  const closeBtn = { acao: "fechar", anim: "fechar", x: 354, y: 59, w: 24, h: 24 };

  function saveGameSlot() {
    try {
      const snap = {
        layout: state.layout, etapa: state.etapa, vidaLia: state.vidaLia, vidaTobias: state.vidaTobias,
        turno: state.turno, temEspada: state.temEspada, runaAtual: state.runaAtual,
        lia: { x: state.lia.x, y: state.lia.y, dir: state.lia.dir, mirror: state.lia.mirror },
        bloqueioZona1: state.bloqueioZona1, cortinaLuz: state.cortinaLuz,
        portaoAberto: state.portaoAberto, espadaNoPedestal: state.espadaNoPedestal,
      };
      localStorage.setItem("lia_save", JSON.stringify(snap));
      state.avisoTexto = "Jogo salvo!";
      playSfx("acerto");
    } catch (_) {
      state.avisoTexto = "Jogo salvo!";
    }
  }

  function loadGameSlot() {
    try {
      const raw = localStorage.getItem("lia_save");
      if (!raw) { state.avisoTexto = "Sem save ainda!"; return; }
      const snap = JSON.parse(raw);
      Object.assign(state, {
        layout: snap.layout || "Bosque", etapa: snap.etapa || 1,
        vidaLia: snap.vidaLia ?? 20, vidaTobias: snap.vidaTobias ?? 20,
        turno: snap.turno || 0, temEspada: !!snap.temEspada, runaAtual: snap.runaAtual || 0,
        bloqueioZona1: !!snap.bloqueioZona1, cortinaLuz: !!snap.cortinaLuz,
        portaoAberto: !!snap.portaoAberto, espadaNoPedestal: !!snap.espadaNoPedestal,
        menuAberto: 0, emFala: false, painelAtivo: false, avisoTexto: "",
      });
      if (snap.lia) Object.assign(state.lia, snap.lia);
      state.camX = Math.round(Math.max(0, Math.min(3360 - W, state.lia.x - W / 2)));
      playBgm(state.layout === "Batalha" ? "batalha_bgm" : state.layout === "Bosque" ? "bosque_bgm" : "santuario_sinos");
    } catch (_) {}
  }

  function enterMenu() {
    state.layout = "Menu";
    state.etapa = 0;
    state.temEspada = false;
    state.runaAtual = 0;
    state.vidaLia = 20;
    state.vidaTobias = 20;
    state.turno = 0;
    state.emFala = false;
    state.painelAtivo = false;
    state.menuAberto = 0;
    state.avisoTexto = "";
    state.fadeAlpha = 0.5;
    playBgm("menu_bgm");
  }

  const keys = new Set();
  const botoes = [
    { id: "mais", tipo: "op", valor: "+", x: 132, y: 236, w: 32, h: 32 },
    { id: "menos", tipo: "op", valor: "-", x: 170, y: 236, w: 32, h: 32 },
    { id: "vezes", tipo: "op", valor: "*", x: 208, y: 236, w: 32, h: 32 },
    { id: "div", tipo: "op", valor: "/", x: 246, y: 236, w: 32, h: 32 },
    { id: "mais1", tipo: "espada", valor: "+1", x: 294, y: 236, w: 32, h: 32 },
    { id: "menos1", tipo: "espada", valor: "-1", x: 332, y: 236, w: 32, h: 32 },
    { id: "confirmar", tipo: "confirmar", valor: "ok", x: 418, y: 236, w: 64, h: 32 },
  ];

  function getSpriteImg(objName, animName, frameIdx = 0) {
    const key = `images/${objName.toLowerCase()}-${animName.toLowerCase()}-${String(frameIdx).padStart(3, "0")}.png`;
    return imgs.get(key) || null;
  }

  function getAnimFrameCount(objName, animName) {
    const ot = OTS[objName];
    if (!ot || !ot.animations) return 1;
    const found = ot.animations.items.find((a) => a.name.toLowerCase() === animName.toLowerCase());
    return found ? found.frames.length : 1;
  }

  function isDivExact() {
    const mx = Math.max(state.dadoA, state.dadoB);
    const mn = Math.min(state.dadoA, state.dadoB);
    return mn > 0 && mx % mn === 0;
  }

  function computeMath() {
    const a = state.dadoA;
    const b = state.dadoB;
    const mx = Math.max(a, b);
    const mn = Math.min(a, b);
    let base = 0;
    if (state.op === "+") base = a + b;
    else if (state.op === "-") base = mx - mn;
    else if (state.op === "*") base = a * b;
    else if (state.op === "/") base = Math.floor(mx / mn);
    state.resultado = base + state.ajuste;
  }

  function formatEquation() {
    if (!state.op) return `${state.dadoA}  ?  ${state.dadoB}`;
    const a = state.dadoA;
    const b = state.dadoB;
    const mx = Math.max(a, b);
    const mn = Math.min(a, b);
    let left = "";
    if (state.op === "+") left = `${a} + ${b}`;
    else if (state.op === "-") left = `${mx} − ${mn}`;
    else if (state.op === "*") left = `${a} × ${b}`;
    else if (state.op === "/") left = `${mx} ÷ ${mn}`;
    const adj = state.ajuste === 1 ? " + 1" : state.ajuste === -1 ? " − 1" : "";
    return `${left}${adj} = ${state.resultado}`;
  }

  function iniciarFala(chave) {
    state.fala = chave;
    state.indiceFala = 0;
    state.emFala = true;
  }

  function abrirPainel(chave) {
    const d = DESAFIOS[chave];
    if (!d) return;
    state.chaveDesafio = chave;
    state.dadoA = d.dadoA;
    state.dadoB = d.dadoB;
    state.alvo = d.alvo;
    state.op = "";
    state.ajuste = 0;
    state.resultado = 0;
    state.painelAtivo = true;
    state.diceRollTimer = 0.32;
    playSfx("dado");
  }

  function avancarFala() {
    if (!state.emFala) return;
    const seq = FALAS[state.fala] || [];
    state.indiceFala += 1;
    if (state.indiceFala >= seq.length) {
      state.emFala = false;
      aoTerminarFala();
    }
  }

  function aoTerminarFala() {
    if (state.layout === "Historia") {
      const maxFrame = state.etapa === 0 ? 2 : 3;
      if (state.quadroIdx < maxFrame) {
        state.quadroIdx += 1;
        state.fadeAlpha = 1.0;
        const prefix = state.etapa === 0 ? "prologo_" : "final_";
        iniciarFala(prefix + (state.quadroIdx + 1));
      } else if (state.etapa === 0) {
        state.etapa = 1;
        enterBosque();
      } else {
        enterMenu();
      }
      return;
    }

    if (state.layout === "Bosque") {
      state.cenaEspadaVisivel = false;
      if (state.fala === "zona1") {
        state.bloqueioZona1 = false;
        state.etapa = 2;
      } else if (state.fala === "portao_intro" && state.runaAtual < 4) {
        abrirPainel("R" + (state.runaAtual + 1));
      } else if (state.fala === "tobias_intro") {
        enterBatalha();
      }
      return;
    }

    if (state.layout === "Batalha") {
      if (state.vidaTobias <= 0) {
        state.etapa = 7;
        enterHistoria(7);
      } else if (state.vidaLia <= 0 && state.fala !== "bat_zero") {
        state.vidaLia = 20;
        iniciarFala("bat_zero");
      } else {
        state.turno += 1;
        iniciarTurnoBatalha();
      }
    }
  }

  function confirmarConta() {
    if (!state.op) return;
    computeMath();

    if (state.layout === "Bosque") {
      if (state.resultado === state.alvo) {
        state.runaAtual += 1;
        playSfx("acerto");
        if (state.runaAtual < 4) {
          abrirPainel("R" + (state.runaAtual + 1));
        } else {
          state.painelAtivo = false;
          state.portaoAberto = true;
          playSfx("portao");
          iniciarFala("portao_fim");
        }
      } else {
        playSfx("quase");
        iniciarFala("portao_erro");
      }
      return;
    }

    if (state.layout === "Batalha") {
      state.painelAtivo = false;
      const diff = Math.abs(state.resultado - state.alvo);
      const isAttack = state.turno % 2 === 0;
      if (isAttack) {
        state.batLiaAnim = "ataque";
        state.batLiaTime = 0;
        state.batTobiasAnim = "dano";
        state.batTobiasTime = 0;
        state.batTobiasFlash = 0.35;
        const dmg = diff === 0 ? 4 : diff <= 2 ? 2 : 1;
        state.vidaTobias = Math.max(0, state.vidaTobias - dmg);
        playSfx(diff === 0 ? "acerto" : "quase");
        iniciarFala(diff === 0 ? "bat_exato" : diff <= 2 ? "bat_quase" : "bat_longe");
      } else {
        state.batTobiasAnim = "ataque";
        state.batTobiasTime = 0;
        if (diff === 0) {
          state.batLiaAnim = "defesa";
          state.batLiaTime = 0;
          state.vidaTobias = Math.max(1, state.vidaTobias - 1);
          playSfx("escudo");
          iniciarFala("bat_def_ok");
        } else {
          state.batLiaAnim = "dano";
          state.batLiaTime = 0;
          state.batLiaFlash = 0.35;
          const loss = diff <= 2 ? 3 : 6;
          state.vidaLia = Math.max(0, state.vidaLia - loss);
          playSfx("quase");
          iniciarFala(diff <= 2 ? "bat_quase" : "bat_longe");
        }
      }
    }
  }

  function enterHistoria(etapaVal) {
    state.layout = "Historia";
    state.etapa = etapaVal;
    state.quadroIdx = 0;
    state.fadeAlpha = 1.0;
    state.painelAtivo = false;
    state.menuAberto = 0;
    playBgm("santuario_sinos");
    iniciarFala(etapaVal === 0 ? "prologo_1" : "final_1");
  }

  function enterBosque() {
    state.layout = "Bosque";
    state.fadeAlpha = 0.85;
    state.painelAtivo = false;
    playBgm("bosque_bgm");
    if (state.etapa <= 1) {
      state.etapa = 1;
      iniciarFala("zona1");
    }
  }

  function enterBatalha() {
    state.layout = "Batalha";
    state.temEspada = true;
    state.vidaLia = 20;
    state.vidaTobias = 20;
    state.turno = 0;
    state.fadeAlpha = 0.85;
    playBgm("batalha_bgm");
    iniciarTurnoBatalha();
  }

  function iniciarTurnoBatalha() {
    state.batLiaAnim = "parada";
    state.batTobiasAnim = "parado";
    const prefix = state.turno % 2 === 0 ? "A" : "D";
    const idx = (Math.floor(state.turno / 2) % 6) + 1;
    abrirPainel(prefix + idx);
  }

  // Input handlers
  window.addEventListener("keydown", (e) => {
    const code = e.code;
    keys.add(code);
    if (code === "Enter" && state.menuAberto === 0) {
      e.preventDefault();
      avancarFala();
    } else if (code === "Space" && state.layout === "Bosque" && state.menuAberto === 0) {
      e.preventDefault();
      triggerDash();
    } else if (code === "KeyF" && state.layout === "Bosque" && state.menuAberto === 0 && !state.emFala && !state.painelAtivo && state.promptAlvo) {
      e.preventDefault();
      const tid = state.promptAlvo.tid;
      iniciarFala(tid === "altar" ? "portao_intro" : tid);
    }
  });
  window.addEventListener("keyup", (e) => keys.delete(e.code));

  function triggerDash() {
    if (state.emFala || state.painelAtivo || state.menuAberto > 0 || state.lia.escudo || state.lia.recargaDash > 0) return;
    let dx = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
    let dy = (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0) - (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0);
    if (dx === 0 && dy === 0) {
      if (state.lia.dir === "lado") dx = state.lia.mirror ? -1 : 1;
      else if (state.lia.dir === "frente") dy = 1;
      else dy = -1;
    }
    const len = Math.hypot(dx, dy) || 1;
    state.lia.dashDX = dx / len;
    state.lia.dashDY = dy / len;
    if (Math.abs(state.lia.dashDX) >= Math.abs(state.lia.dashDY)) {
      state.lia.dir = "lado";
      state.lia.mirror = state.lia.dashDX < 0;
    } else {
      state.lia.dir = state.lia.dashDY > 0 ? "frente" : "costas";
      state.lia.mirror = false;
    }
    state.lia.dashTimer = 0.17;
    state.lia.recargaDash = 0.72; // 0.17s dash (~95px) + 0.55s cooldown
    playSfx("dash");
  }

  function hitBtn(b, mx, my) {
    return mx >= b.x - b.w / 2 && mx <= b.x + b.w / 2 && my >= b.y - b.h / 2 && my <= b.y + b.h / 2;
  }

  function handleUiAction(acao) {
    state.avisoTexto = "";
    if (acao === "config") {
      state.menuAberto = state.menuAberto === 0 ? 1 : 0;
    } else if (acao === "controles") {
      state.menuAberto = 2;
    } else if (acao === "fechar") {
      state.menuAberto = 0;
    } else if (acao === "som") {
      state.mudo = !state.mudo;
      applyMuteState();
    } else if (acao === "jogar") {
      state.menuAberto = 0;
      enterHistoria(0);
    } else if (acao === "menu") {
      enterMenu();
    } else if (acao === "salvar") {
      saveGameSlot();
    } else if (acao === "continuar") {
      loadGameSlot();
    }
  }

  canvas.addEventListener("mousedown", (e) => {
    const rect = canvas.getBoundingClientRect();
    const mx = ((e.clientX - rect.left) / rect.width) * W;
    const my = ((e.clientY - rect.top) / rect.height) * H;
    if (audioCtx && audioCtx.state === "suspended") audioCtx.resume();

    // 1. Gear button on non-Menu layouts
    if (state.layout !== "Menu" && hitBtn(gearBtn, mx, my)) {
      handleUiAction("config");
      return;
    }
    // 2. Close [X] button whenever modal is open
    if (state.menuAberto > 0 && hitBtn(closeBtn, mx, my)) {
      handleUiAction("fechar");
      return;
    }
    // 3. Pause modal buttons
    if (state.layout !== "Menu" && state.menuAberto === 1) {
      for (const b of pauseButtons) {
        if (hitBtn(b, mx, my)) { handleUiAction(b.acao); return; }
      }
      return;
    }
    // 4. Main Menu buttons
    if (state.layout === "Menu") {
      if (state.menuAberto === 0) {
        for (const b of menuButtons) {
          if (hitBtn(b, mx, my)) { handleUiAction(b.acao); return; }
        }
      }
      return;
    }
    if (state.menuAberto > 0) return;

    if (state.emFala) {
      avancarFala();
      return;
    }
    if (state.painelAtivo) {
      for (const b of botoes) {
        if (b.tipo === "espada" && !state.temEspada) continue;
        if (b.valor === "/" && !isDivExact()) continue;
        if (mx >= b.x - b.w / 2 && mx <= b.x + b.w / 2 && my >= b.y - b.h / 2 && my <= b.y + b.h / 2) {
          if (b.tipo === "op") {
            state.op = b.valor;
            computeMath();
            playSfx("dado", 0.18);
          } else if (b.tipo === "espada") {
            const v = parseInt(b.valor, 10);
            state.ajuste = state.ajuste === v ? 0 : v;
            computeMath();
            playSfx("espada", 0.25);
          } else if (b.tipo === "confirmar" && state.op) {
            confirmarConta();
          }
          return;
        }
      }
    }
  });

  // Update loop (uses exact SolidoBosque bounding boxes loaded from layouts/Bosque.json!)
  function isSolidBosque(nx, ny, dashing) {
    if (nx < 10 || nx > 3348 || ny < 86 || ny > 214) return true;
    const lx0 = nx - 7, lx1 = nx + 7, ly0 = ny - 10, ly1 = ny;
    for (const b of SOLID_BOXES) {
      if (lx1 > b.x && lx0 < b.x + b.w && ly1 > b.y && ly0 < b.y + b.h) return true;
    }
    // Arquimedes solid box
    if (lx1 > 288 && lx0 < 312 && ly1 > 118 && ly0 < 150) return true;
    if (state.bloqueioZona1 && nx > 448) return true;
    // River broken bridge gap (solid only when NOT dashing)
    if (!dashing && lx1 > 1188 && lx0 < 1220) return true;
    // Zone 4 obelisk & light curtain
    if (Math.hypot(nx - 1720, ny - 135) < 16) return true;
    if (state.cortinaLuz && nx >= 1846 && nx <= 1868) return true;
    // Zone 5 gate
    if (!state.portaoAberto && nx >= 2302 && nx <= 2338) return true;
    // Zone 7 Tobias
    if (nx >= 3176) return true;
    return false;
  }

  function spawnWindGust() {
    state.gusts.push({
      x: Math.max(8, Math.min(3080, state.lia.x - 245)),
      y: 96 + Math.random() * 98,
      vx: 115 + Math.random() * 30,
      vy: (Math.random() - 0.5) * 14,
      age: 0,
      life: 3.6,
      phase: Math.random() * 6.28,
    });
  }

  function spawnButterfly() {
    const goRight = Math.random() < 0.5;
    const deg = goRight ? 28 + Math.random() * 34 : 118 + Math.random() * 34;
    const rad = (deg * Math.PI) / 180;
    const spd = 30 + Math.random() * 18;
    state.butterflies.push({
      x: Math.max(40, Math.min(3260, state.lia.x + (Math.random() - 0.5) * 340)),
      y: 62,
      vx: Math.cos(rad) * spd,
      vy: Math.sin(rad) * spd,
      age: 0,
      life: 5.7,
      phase: Math.random() * 6.28,
    });
  }

  function update(dt) {
    state.time += dt;
    if (state.fadeAlpha > 0) state.fadeAlpha = Math.max(0, state.fadeAlpha - dt * 2.2);
    if (state.diceRollTimer > 0) state.diceRollTimer = Math.max(0, state.diceRollTimer - dt);
    if (state.shakeTimer > 0) state.shakeTimer = Math.max(0, state.shakeTimer - dt);

    if (state.layout === "Bosque") {
      const L = state.lia;
      if (state.menuAberto > 0) return;
      L.animTime += dt;
      if (L.flashTimer > 0) L.flashTimer = Math.max(0, L.flashTimer - dt);
      if (L.splashTimer > 0) L.splashTimer = Math.max(0, L.splashTimer - dt);
      if (L.recargaDash > 0) L.recargaDash = Math.max(0, L.recargaDash - dt);

      if (state.portaoAberto && state.portaoY < 320) {
        state.portaoY = Math.min(320, state.portaoY + 180 * dt);
      }

      const canAct = !state.emFala && !state.painelAtivo && state.menuAberto === 0;
      L.escudo = canAct && L.dashTimer <= 0 && (keys.has("KeyE") || keys.has("KeyZ"));

      if (L.dashTimer > 0) {
        const prevDashing = true;
        L.dashTimer = Math.max(0, L.dashTimer - dt);
        const nx = L.x + L.dashDX * 560 * dt;
        const ny = L.y + L.dashDY * 560 * dt;
        if (!isSolidBosque(nx, L.y, prevDashing)) L.x = nx;
        if (!isSolidBosque(L.x, ny, prevDashing)) L.y = ny;
        // Dash finished -> check if landed inside inner river water (1188..1220)
        if (L.dashTimer === 0 && L.x + 7 > 1188 && L.x - 7 < 1220) {
          L.x = 1150;
          L.y = 150;
          L.flashTimer = 0.25;
          L.splashTimer = 0.35;
          playSfx("quase");
        }
      } else if (canAct && !L.escudo) {
        let ix = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
        let iy = (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0) - (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0);
        if (ix !== 0 || iy !== 0) {
          const len = Math.hypot(ix, iy);
          const spd = keys.has("ShiftLeft") || keys.has("ShiftRight") ? 130 : 80;
          const vx = (ix / len) * spd;
          const vy = (iy / len) * spd;
          if (Math.abs(vx) >= Math.abs(vy)) {
            L.dir = "lado";
            L.mirror = vx < 0;
          } else {
            L.dir = vy > 0 ? "frente" : "costas";
          }
          const nx = L.x + vx * dt;
          const ny = L.y + vy * dt;
          if (!isSolidBosque(nx, L.y, false)) L.x = nx;
          if (!isSolidBosque(L.x, ny, false)) L.y = ny;
          L.stepTimer -= dt;
          if (L.stepTimer <= 0) {
            playSfx("passo", 0.14);
            L.stepTimer = spd > 100 ? 0.22 : 0.32;
          }
        }
      }

      // Camera Scroll To clamped to 3360x270
      state.camX = Math.round(Math.max(0, Math.min(3360 - W, L.x - W / 2)));

      // Periodic wind gusts & butterflies emerging from the trees
      state.windTimer -= dt;
      if (state.windTimer <= 0) {
        state.windTimer = 5.5 + Math.random() * 4.0;
        spawnWindGust();
      }
      state.butterflyTimer -= dt;
      if (state.butterflyTimer <= 0) {
        state.butterflyTimer = 4.5 + Math.random() * 4.0;
        spawnButterfly();
      }
      for (let i = state.gusts.length - 1; i >= 0; i--) {
        const g = state.gusts[i];
        g.age += dt;
        g.x += g.vx * dt;
        g.y += g.vy * dt + Math.sin(g.age * 3.8 + g.phase) * 14 * dt;
        if (g.age >= g.life) state.gusts.splice(i, 1);
      }
      for (let i = state.butterflies.length - 1; i >= 0; i--) {
        const b = state.butterflies[i];
        b.age += dt;
        b.x += b.vx * dt + Math.cos(b.age * 2.1 + b.phase) * 18 * dt;
        b.y += b.vy * dt;
        if (b.age >= b.life) state.butterflies.splice(i, 1);
      }
      // Wind-wave foliage rustling (calm on frame 0 until a passing gust sweeps within 125px!)
      for (const f of BOSQUE_FOLIAGE) {
        const hitByWind = state.gusts.some((g) => Math.abs(f.x - g.x) < 125);
        if (hitByWind) {
          f.frame = (f.frame + dt * 7) % 4;
        } else if (Math.floor(f.frame) !== 0) {
          f.frame = (f.frame + dt * 5) % 4;
          if (f.frame < 0.35) f.frame = 0;
        } else {
          f.frame = 0;
        }
      }

      // Zone 4 Pulsar Obelisk ring every 2.0s
      if (state.cortinaLuz && Math.abs(L.x - 1720) < 340) {
        state.pulsarCooldown -= dt;
        if (state.pulsarCooldown <= 0) {
          state.pulsarCooldown = 2.0;
          const ang = Math.atan2(L.y - 135, L.x - 1720);
          state.aneis.push({ x: 1720, y: 135, vx: Math.cos(ang) * 135, vy: Math.sin(ang) * 135, refletido: false });
        }
      }
      for (let i = state.aneis.length - 1; i >= 0; i--) {
        const a = state.aneis[i];
        a.x += a.vx * dt;
        a.y += a.vy * dt;
        if (a.x < 1400 || a.x > 1940 || a.y < 0 || a.y > 270) {
          state.aneis.splice(i, 1);
          continue;
        }
        if (!a.refletido && Math.hypot(a.x - L.x, a.y - (L.y - 10)) < 16) {
          if (L.escudo) {
            a.refletido = true;
            a.vx = -a.vx * 1.4;
            a.vy = -a.vy * 1.4;
            state.cortinaLuz = false;
            state.etapa = Math.max(state.etapa, 5);
            playSfx("escudo");
            iniciarFala("pedra_ok");
          } else {
            state.aneis.splice(i, 1);
            L.x = Math.max(1456, L.x - 32);
            L.flashTimer = 0.25;
            playSfx("quase");
          }
        }
      }

      // Zone triggers: auto=false shows [F] prompt & waits for [F]; auto=true fires once on walk-through
      state.promptAlvo = null;
      if (canAct) {
        for (const [tid, g] of Object.entries(state.gatilhos)) {
          if (Math.abs(L.x - g.x) < g.w / 2 && Math.abs(L.y - g.y) < g.h / 2) {
            if (!g.auto) {
              state.promptAlvo = { tid, x: g.x, y: g.y - 30 };
            } else if (g.ativo) {
              g.ativo = false;
              if (tid === "santuario") {
                state.temEspada = true;
                state.etapa = 6;
                state.espadaNoPedestal = false;
                state.cenaEspadaVisivel = true;
                playBgm("santuario_sinos");
                playSfx("espada");
                iniciarFala("espada");
              } else if (tid === "tobias") {
                state.tobiasAcordado = true;
                state.shakeTimer = 0.55;
                iniciarFala("tobias_intro");
              } else {
                iniciarFala(tid);
              }
              break;
            }
          }
        }
      }
    } else if (state.layout === "Batalha") {
      state.batLiaTime += dt;
      state.batTobiasTime += dt;
      if (state.batTobiasFlash > 0) state.batTobiasFlash = Math.max(0, state.batTobiasFlash - dt);
      if (state.batLiaFlash > 0) state.batLiaFlash = Math.max(0, state.batLiaFlash - dt);
    }
  }

  // Word-wrapped crisp bitmap-friendly text drawing
  function drawWrappedText(text, x, y, maxW, lineH, color, font = "bold 10px monospace", align = "left", shadowColor = null) {
    ctx.font = font;
    ctx.textAlign = align;
    ctx.textBaseline = "top";
    const words = String(text).split(" ");
    let line = "";
    let cy = y;
    const paint = (str, py) => {
      if (shadowColor) {
        ctx.fillStyle = shadowColor;
        ctx.fillText(str, x + 1, py + 1);
        ctx.fillText(str, x - 1, py);
        ctx.fillText(str, x + 1, py);
        ctx.fillText(str, x, py - 1);
        ctx.fillText(str, x, py + 1);
      }
      ctx.fillStyle = color;
      ctx.fillText(str, x, py);
    };
    for (const w of words) {
      const test = line ? line + " " + w : w;
      if (ctx.measureText(test).width > maxW && line) {
        paint(line, cy);
        line = w;
        cy += lineH;
      } else {
        line = test;
      }
    }
    if (line) paint(line, cy);
    ctx.textAlign = "left";
  }

  function drawDialogueHUD() {
    if (!state.emFala) return;
    const seq = FALAS[state.fala] || [];
    const cur = seq[state.indiceFala];
    if (!cur) return;

    const box = getSpriteImg("CaixaFala", "Default", 0);
    if (box) ctx.drawImage(box, 10, 188, 460, 76);

    const hasPortrait = cur.retrato && cur.retrato !== "placa";
    const textX = hasPortrait ? 88 : 24;
    const textW = hasPortrait ? 368 : 430;

    if (hasPortrait) {
      const ret = getSpriteImg("Retrato", cur.retrato, 0);
      if (ret) ctx.drawImage(ret, 18, 194, 64, 64);
    }

    const txt = cur.texto
      .replace("[resultado]", String(state.resultado))
      .replace("[alvo]", String(state.alvo));

    if (cur.quem) {
      // Nameplate with subtle highlight
      ctx.font = "bold 10px monospace";
      ctx.fillStyle = "#5E3114";
      ctx.fillText(cur.quem, textX, 196);
    }
    drawWrappedText(txt, textX, cur.quem ? 210 : 208, textW, 13, "#2A180D", "bold 10px monospace");

    // Blinking advance prompt arrow
    if (Math.floor(state.time * 3) % 2 === 0) {
      ctx.fillStyle = "#8D5A2B";
      ctx.fillRect(452, 250, 7, 2);
      ctx.fillRect(453, 252, 5, 2);
      ctx.fillRect(455, 254, 1, 2);
    }
  }

  function drawDicePanelHUD(targetAtTop) {
    if (!state.painelAtivo) return;
    const pf = getSpriteImg("PainelFundo", "Default", 0);
    if (pf) ctx.drawImage(pf, 0, 190, 480, 80);

    // Dice
    const rolling = state.diceRollTimer > 0;
    const rollF = Math.floor(state.time * 16) % 4;
    const d1 = rolling ? getSpriteImg("Dado", "rolando", rollF) : getSpriteImg("Dado", "faces", state.dadoA - 1);
    const d2 = rolling ? getSpriteImg("Dado", "rolando", (rollF + 2) % 4) : getSpriteImg("Dado", "faces", state.dadoB - 1);
    if (d1) ctx.drawImage(d1, 18, 218, 32, 32);
    if (d2) ctx.drawImage(d2, 56, 218, 32, 32);

    // Target badge (on Bosque inside panel top-left; on Batalha big at (350, 30))
    if (!targetAtTop) {
      ctx.fillStyle = "#26183D";
      ctx.fillRect(14, 195, 80, 18);
      ctx.strokeStyle = "#6FE7DD";
      ctx.lineWidth = 1;
      ctx.strokeRect(14.5, 195.5, 79, 17);
      drawWrappedText(`ALVO: ${state.alvo}`, 54, 199, 76, 12, "#6FE7DD", "bold 10px monospace", "center");
    }

    // Equation display
    ctx.fillStyle = "#FFF5DC";
    ctx.fillRect(108, 195, 260, 18);
    ctx.strokeStyle = "#8D5A2B";
    ctx.strokeRect(108.5, 195.5, 259, 17);
    drawWrappedText(formatEquation(), 238, 199, 250, 12, "#3B2010", "bold 11px monospace", "center");

    // Buttons
    const divOk = isDivExact();
    for (const b of botoes) {
      if (b.tipo === "espada" && !state.temEspada) continue;
      let anim = b.id;
      if (b.valor === "/" && !divOk) anim = "div_off";
      const selected =
        (b.tipo === "op" && state.op === b.valor) ||
        (b.tipo === "espada" && state.ajuste !== 0 && parseInt(b.valor, 10) === state.ajuste);
      const bim = getSpriteImg("BotaoOp", anim, selected ? 1 : 0);
      if (bim) ctx.drawImage(bim, b.x - b.w / 2, b.y - b.h / 2, b.w, b.h);
    }
  }

  function drawAmbientList(list, camX = 0) {
    const fpsMap = { fumaca: 4, agua_brilho: 4, vagalume: 4, petalas: 4, Default: 8 };
    for (const a of list) {
      let ax = a.x, ay = a.y;
      if (a.sine && a.sine.enabled) {
        const off = Math.sin((state.time * Math.PI * 2) / (a.sine.period || 4) + a.frameOffset) * (a.sine.magnitude || 0);
        if (a.sine.movement === "horizontal") ax += off;
        else if (a.sine.movement === "vertical") ay += off;
      }
      if (ax + a.w < camX - 48 || ax - a.w > camX + W + 48) continue;
      const fc = getAnimFrameCount(a.type || "AmbienteBosque", a.anim);
      const fps = fpsMap[a.anim] || 5;
      const fi = (Math.floor(state.time * fps) + a.frameOffset) % fc;
      const im = getSpriteImg(a.type || "AmbienteBosque", a.anim, fi);
      if (im) {
        ctx.drawImage(im, Math.round(ax - a.w * a.ox), Math.round(ay - a.h * a.oy), a.w, a.h);
      }
    }
  }

  function drawBosqueDynamicNature(camX) {
    // 1. Calm / wind-rustled trees & bushes
    for (const f of BOSQUE_FOLIAGE) {
      if (f.x + f.w < camX - 48 || f.x - f.w > camX + W + 48) continue;
      const im = getSpriteImg("FolhaVento", f.anim, Math.floor(f.frame) % 4);
      if (im) ctx.drawImage(im, Math.round(f.x - f.w * f.ox), Math.round(f.y - f.h * f.oy), f.w, f.h);
    }
    // 2. Passing wind gusts with smooth fade-in / fade-out
    for (const g of state.gusts) {
      const alpha = g.age < 0.4 ? g.age / 0.4 : g.age > g.life - 0.7 ? Math.max(0, (g.life - g.age) / 0.7) : 1.0;
      const im = getSpriteImg("BrisaVento", "Default", Math.floor(g.age * 7) % 6);
      if (im && alpha > 0.02) {
        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.drawImage(im, Math.round(g.x - 32), Math.round(g.y - 14), 64, 28);
        ctx.restore();
      }
    }
    // 3. Flying butterflies emerging from the trees
    for (const b of state.butterflies) {
      const alpha = b.age < 0.45 ? b.age / 0.45 : b.age > b.life - 0.85 ? Math.max(0, (b.life - b.age) / 0.85) : 1.0;
      const im = getSpriteImg("Borboleta", "Default", Math.floor(b.age * 8) % 4);
      if (im && alpha > 0.02) {
        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.drawImage(im, Math.round(b.x - 8), Math.round(b.y - 8), 16, 16);
        ctx.restore();
      }
    }
  }

  function drawConfigHUD() {
    if (state.layout !== "Menu") {
      const g = getSpriteImg("BotaoUI", "config", state.menuAberto > 0 ? 1 : 0);
      if (g) ctx.drawImage(g, gearBtn.x - 12, gearBtn.y - 12, 24, 24);
    }
    if (state.menuAberto > 0) {
      const pc = getSpriteImg("PainelConfig", "Default", state.menuAberto === 2 ? 1 : 0);
      if (pc) ctx.drawImage(pc, 240 - 130, 135 - 92, 260, 184);
      if (state.menuAberto === 1 && state.layout !== "Menu") {
        for (const b of pauseButtons) {
          const fr = b.acao === "som" && state.mudo ? 1 : 0;
          const bi = getSpriteImg("BotaoUI", b.anim, fr);
          if (bi) ctx.drawImage(bi, b.x - b.w / 2, b.y - b.h / 2, b.w, b.h);
        }
        if (state.avisoTexto) {
          drawWrappedText(state.avisoTexto, 240, 183, 220, 14, "#297333", "bold 10px monospace", "center");
        }
      }
      const xim = getSpriteImg("BotaoUI", "fechar", 0);
      if (xim) ctx.drawImage(xim, closeBtn.x - 12, closeBtn.y - 12, 24, 24);
    }
  }

  function render() {
    ctx.clearRect(0, 0, W, H);

    if (state.layout === "Menu") {
      const bg = getSpriteImg("FundoMenu", "Default", 0);
      if (bg) ctx.drawImage(bg, 0, 0, W, H);
      drawAmbientList(MENU_AMBIENT, 0);
      if (state.menuAberto === 0) {
        for (const b of menuButtons) {
          const fr = b.acao === "som" && state.mudo ? 1 : 0;
          const bi = getSpriteImg("BotaoUI", b.anim, fr);
          if (bi) ctx.drawImage(bi, b.x - b.w / 2, b.y - b.h / 2, b.w, b.h);
        }
        if (state.avisoTexto) {
          drawWrappedText(state.avisoTexto, 240, 226, 220, 14, "#FFF0B8", "bold 10px monospace", "center", "#26183D");
        }
      }
      drawConfigHUD();
    } else if (state.layout === "Historia") {
      const anim = state.etapa === 0 ? "prologo" : "final";
      const im = getSpriteImg("QuadroHistoria", anim, state.quadroIdx);
      if (im) ctx.drawImage(im, 0, 0, W, H);
      drawDialogueHUD();
      drawConfigHUD();
    } else if (state.layout === "Bosque") {
      const sx = state.shakeTimer > 0 ? Math.round((Math.random() - 0.5) * 6) : 0;
      const sy = state.shakeTimer > 0 ? Math.round((Math.random() - 0.5) * 4) : 0;
      ctx.save();
      ctx.translate(-state.camX + sx, sy);

      // 7 scenic zone backdrops
      for (let z = 0; z < 7; z++) {
        if ((z + 1) * 480 < state.camX - 32 || z * 480 > state.camX + W + 32) continue;
        const zim = getSpriteImg("ZonaBosque", "Zonas", z);
        if (zim) ctx.drawImage(zim, z * 480, 0, 480, 270);
      }

      // Living animated environment (chimney smoke, water shimmer, fireflies, petals + wind-triggered foliage & periodic gusts/butterflies!)
      drawAmbientList(BOSQUE_AMBIENT, state.camX);
      drawBosqueDynamicNature(state.camX);

      // Arquimedes at (300, 150)
      const arqF = Math.floor(state.time * 3) % getAnimFrameCount("Arquimedes", "parado");
      const arq = getSpriteImg("Arquimedes", "parado", arqF);
      if (arq) ctx.drawImage(arq, 300 - 12, 150 - 32, 24, 32);

      // Zone 4 Obelisk & Light Curtain
      const obF = Math.floor(state.time * 4) % getAnimFrameCount("Obelisco", "Default");
      const ob = getSpriteImg("Obelisco", "Default", obF);
      if (ob) ctx.drawImage(ob, 1720 - 16, 135 - 48, 32, 48);
      if (state.cortinaLuz) {
        const clF = Math.floor(state.time * 6) % getAnimFrameCount("CortinaLuz", "Default");
        const cl = getSpriteImg("CortinaLuz", "Default", clF);
        if (cl) ctx.drawImage(cl, 1856 - 8, 150 - 65, 16, 130);
      }

      // Zone 5 Altar & Gate + 4 Runes
      const alt = getSpriteImg("AltarDados", "Default", 0);
      if (alt) ctx.drawImage(alt, 2240 - 16, 150 - 12, 32, 24);
      const pt = getSpriteImg("Portao", "Default", 0);
      if (pt && state.portaoY < 310) ctx.drawImage(pt, 2320 - 16, state.portaoY - 65, 32, 130);
      if (!state.portaoAberto) {
        [108, 134, 160, 186].forEach((ry, idx) => {
          const rf = idx < state.runaAtual ? 1 : 0;
          const rim = getSpriteImg("RunaPortao", "Default", rf);
          if (rim) ctx.drawImage(rim, 2320 - 8, ry - 8, 16, 16);
        });
      }

      // Zone 6 Sword on Pedestal
      if (state.espadaNoPedestal) {
        const bob = Math.round(Math.sin(state.time * 3.5) * 3);
        const ef = Math.floor(state.time * 4) % getAnimFrameCount("EspadaItem", "item");
        const esp = getSpriteImg("EspadaItem", "item", ef);
        if (esp) ctx.drawImage(esp, 2640 - 8, 135 - 26 + bob, 16, 32);
      }

      // Zone 7 Tobias
      const tobAnim = state.tobiasAcordado ? "ataque" : "parado";
      const tobF = Math.floor(state.time * 4) % getAnimFrameCount("TobiasMapa", tobAnim);
      const tob = getSpriteImg("TobiasMapa", tobAnim, tobF);
      if (tob) ctx.drawImage(tob, 3200 - 24, 140 - 48, 48, 48);

      // Pulsar Rings
      const rF = Math.floor(state.time * 8) % getAnimFrameCount("AnelPulsar", "Default");
      const rIm = getSpriteImg("AnelPulsar", "Default", rF);
      for (const a of state.aneis) {
        if (rIm) ctx.drawImage(rIm, Math.round(a.x - 12), Math.round(a.y - 12), 24, 24);
      }

      // Lia visual sprite (24x32 anchored at feet)
      const L = state.lia;
      const moving =
        !state.emFala && !state.painelAtivo && !L.escudo && L.dashTimer <= 0 &&
        (keys.has("KeyW") || keys.has("KeyA") || keys.has("KeyS") || keys.has("KeyD") ||
         keys.has("ArrowUp") || keys.has("ArrowDown") || keys.has("ArrowLeft") || keys.has("ArrowRight"));
      const running = moving && (keys.has("ShiftLeft") || keys.has("ShiftRight"));
      const actPrefix = L.dashTimer > 0 ? "dash_" : L.escudo ? "escudo_" : moving ? (running ? "correr_" : "andar_") : "parada_";
      const animName = `${actPrefix}${L.dir}${state.temEspada ? "_esp" : ""}`;
      const fCount = getAnimFrameCount("LiaMapa", animName);
      const fps = running ? 13 : moving ? 9 : 4;
      const fIdx = Math.floor(L.animTime * fps) % fCount;
      const liaImg = getSpriteImg("LiaMapa", animName, fIdx);
      if (liaImg && (L.flashTimer <= 0 || Math.floor(L.flashTimer * 24) % 2 === 0)) {
        ctx.save();
        ctx.translate(Math.round(L.x), Math.round(L.y));
        if (L.dir === "lado" && L.mirror) ctx.scale(-1, 1);
        ctx.drawImage(liaImg, -12, -32, 24, 32);
        ctx.restore();
      }
      if (L.escudo) {
        const ef = getSpriteImg("EfeitoMagia", "escudo", Math.floor(state.time * 8) % 2);
        if (ef) ctx.drawImage(ef, Math.round(L.x - 16), Math.round(L.y - 28), 32, 32);
      }
      if (L.splashTimer > 0) {
        const sp = getSpriteImg("EfeitoMagia", "respingo", Math.floor(state.time * 10) % 2);
        if (sp) ctx.drawImage(sp, Math.round(L.x - 16), Math.round(L.y - 24), 32, 32);
      }
      if (state.promptAlvo) {
        const pf = Math.floor(state.time * 4) % 2;
        const pim = getSpriteImg("PromptInteragir", "Default", pf);
        if (pim) ctx.drawImage(pim, Math.round(state.promptAlvo.x - 12), Math.round(state.promptAlvo.y - 22), 24, 22);
      }

      ctx.restore();

      // HUD Layer (parallax 0x0)
      if (state.cenaEspadaVisivel) {
        const ce = getSpriteImg("CenaEspada", "Default", 0);
        if (ce) ctx.drawImage(ce, 0, 0, W, H);
      }
      drawDicePanelHUD(false);
      drawDialogueHUD();
      drawConfigHUD();
    } else if (state.layout === "Batalha") {
      const bg = getSpriteImg("FundoBatalha", "Default", 0);
      if (bg) ctx.drawImage(bg, 0, 0, W, H);

      // Tobias at (350, 90) — always visible during hitstun (dano pose + subtle hit shake & pulse!)
      const tfCount = getAnimFrameCount("TobiasBatalha", state.batTobiasAnim);
      const tf = Math.floor(state.batTobiasTime * 6) % tfCount;
      const tim = getSpriteImg("TobiasBatalha", state.batTobiasAnim, tf);
      if (tim) {
        const hitBlink = state.batTobiasFlash > 0 && Math.floor(state.batTobiasFlash * 24) % 2 === 1;
        const jx = state.batTobiasFlash > 0 ? (hitBlink ? 3 : -2) : 0;
        ctx.save();
        if (hitBlink) ctx.globalAlpha = 0.78;
        ctx.drawImage(tim, 350 - 48 + jx, 90 - 48, 96, 96);
        ctx.restore();
      }

      // Lia at (110, 150) — bottom-centered at y=188 so she sits cleanly above the panel y=190
      const lfCount = getAnimFrameCount("LiaBatalha", state.batLiaAnim);
      const lf = state.batLiaAnim === "ataque"
        ? Math.min(lfCount - 1, Math.floor(state.batLiaTime * 11))
        : Math.floor(state.batLiaTime * 5) % lfCount;
      const lim = getSpriteImg("LiaBatalha", state.batLiaAnim, lf);
      if (lim) {
        const lBlink = state.batLiaFlash > 0 && Math.floor(state.batLiaFlash * 24) % 2 === 1;
        const lx = state.batLiaFlash > 0 ? (lBlink ? -2 : 2) : 0;
        ctx.save();
        if (lBlink) ctx.globalAlpha = 0.78;
        ctx.drawImage(lim, 110 - 32 + lx, 188 - 96, 64, 96);
        ctx.restore();
      }

      // Battle HUD: Turn ribbon cleanly above EmblemaAlvo, Target number centered inside
      const turnLabel = state.turno % 2 === 0 ? "ATAQUE" : "DEFESA";
      const isAtk = state.turno % 2 === 0;
      ctx.fillStyle = "#26183D";
      ctx.fillRect(322, 3, 56, 12);
      ctx.strokeStyle = isAtk ? "#6FE7DD" : "#FFE08A";
      ctx.lineWidth = 1;
      ctx.strokeRect(322.5, 3.5, 55, 11);
      drawWrappedText(turnLabel, 350, 5, 54, 10, isAtk ? "#6FE7DD" : "#FFE08A", "bold 8px monospace", "center");

      const emb = getSpriteImg("EmblemaAlvo", "Default", 0);
      if (emb) ctx.drawImage(emb, 350 - 38, 17, 76, 34);
      drawWrappedText(String(state.alvo), 350, 27, 72, 18, "#FFE08A", "bold 16px monospace", "center", "#1C102B");

      const barBg = getSpriteImg("BarraVidaFundo", "Default", 0);
      const barT = getSpriteImg("BarraVidaTobias", "Default", 0);
      const barL = getSpriteImg("BarraVidaLia", "Default", 0);
      // Tobias HP top-left
      if (barBg) ctx.drawImage(barBg, 14, 14, 116, 18);
      if (barT && state.vidaTobias > 0) ctx.drawImage(barT, 22, 18, Math.round((state.vidaTobias / 20) * 100), 10);
      drawWrappedText(`Tobias  ${state.vidaTobias}/20`, 16, 35, 120, 12, "#FFF5DC", "bold 9px monospace", "left", "#221226");

      // Lia HP right above panel
      if (barBg) ctx.drawImage(barBg, 350, 166, 116, 18);
      if (barL && state.vidaLia > 0) ctx.drawImage(barL, 358, 170, Math.round((state.vidaLia / 20) * 100), 10);
      drawWrappedText(`Lia  ${state.vidaLia}/20`, 464, 152, 120, 12, "#FFF5DC", "bold 9px monospace", "right", "#221226");

      drawDicePanelHUD(true);
      drawDialogueHUD();
      drawConfigHUD();
    }

    if (state.fadeAlpha > 0) {
      ctx.fillStyle = `rgba(20, 12, 28, ${state.fadeAlpha.toFixed(2)})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  // Expose debug/inspection hook for automated Playwright QA
  window.__GAME_DEBUG__ = {
    state,
    avancarFala,
    enterMenu,
    enterHistoria,
    enterBosque,
    enterBatalha,
    handleUiAction,
    triggerDash,
    spawnWindGust,
    spawnButterfly,
    isSolidBosque,
    abrirPainel,
    confirmarConta,
    selectOp: (op) => { state.op = op; computeMath(); },
    toggleEspada: (v) => { state.ajuste = state.ajuste === v ? 0 : v; computeMath(); },
    teleportLia: (x, y = 150) => { state.lia.x = x; state.lia.y = y; state.camX = Math.round(Math.max(0, Math.min(3360 - W, x - W / 2))); },
    reloadImages: async () => {
      const keysArr = Array.from(imgs.keys());
      imgs.clear();
      await Promise.all(keysArr.map((k) => loadImage(k)));
    },
  };

  let last = performance.now();
  function loop(now) {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    update(dt);
    render();
    requestAnimationFrame(loop);
  }

  preloadAll().then(({ falas, desafios, ots, bosqueAmbient, bosqueFoliage, menuAmbient, solidBoxes }) => {
    FALAS = falas;
    DESAFIOS = desafios;
    OTS = ots;
    BOSQUE_AMBIENT = bosqueAmbient;
    BOSQUE_FOLIAGE = bosqueFoliage;
    MENU_AMBIENT = menuAmbient;
    SOLID_BOXES = solidBoxes;
    enterMenu();
    window.__GAME_READY__ = true;
    requestAnimationFrame(loop);
  });
})();
