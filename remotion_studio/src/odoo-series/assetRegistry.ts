export const ODOO_SERIES_ASSETS = {
  images: {
    avatar: "images/younis_avatar.jpg",
  },
  audio: {
    ep01: {
      scene1: "audio/odoo20_sales/reel1_scene1.mp3",
      scene2: "audio/odoo20_sales/reel1_scene2.mp3",
      scene3: "audio/odoo20_sales/reel1_scene3.mp3",
      scene4: "audio/odoo20_sales/reel1_scene4.mp3",
    },
    ep02: {
      scene1: "audio/odoo20_sales/ep02_scene1.mp3",
      scene2: "audio/odoo20_sales/ep02_scene2.mp3",
      scene3: "audio/odoo20_sales/ep02_scene3.mp3",
      scene4: "audio/odoo20_sales/ep02_scene4.mp3",
    },
  },
  overlays: {
    whipTransition1: "assets/odoo-series/overlays/whip_transition_1.mp4",
    whipTransition2: "assets/odoo-series/overlays/whip_transition_2.mp4",
    ambientMotion: "assets/odoo-series/overlays/ambient_motion.mp4",
  },
  sfx: {
    // Clean, dry, modern SaaS/Apple UI micro-sounds (< 0.30s, zero bells/chimes)
    whooshSoft: "assets/odoo-series/sfx/whoosh_soft.wav",
    swooshFast: "assets/odoo-series/sfx/swoosh_fast.mp3",
    whipLoud: "assets/odoo-series/sfx/whip_loud.mp3",
    softThud: "assets/odoo-series/sfx/soft_thud.wav",
    hitImpact: "assets/odoo-series/sfx/hit_impact.wav",
    uiTap: "assets/odoo-series/sfx/ui_tap.wav",
    clickUi: "assets/odoo-series/sfx/click_ui.wav",
    keyType1: "assets/odoo-series/sfx/key_type_1.wav",
    keyType2: "assets/odoo-series/sfx/key_type_2.wav",
    keyType3: "assets/odoo-series/sfx/key_type_3.wav",
    switchToggle: "assets/odoo-series/sfx/switch_toggle.wav",
    uiPop: "assets/odoo-series/sfx/ui_pop.wav",
    uiPopSoft: "assets/odoo-series/sfx/ui_pop_soft.wav",
    uiConfirm: "assets/odoo-series/sfx/ui_confirm.wav",
    tickCounter: "assets/odoo-series/sfx/tick_counter.wav",
    ambientBed: "assets/odoo-series/sfx/ambient.wav",
    // Episode 01 backwards-compatible aliases (routed to clean UI micro-sounds)
    ambient: "assets/odoo-series/sfx/ambient.wav",
    pop: "assets/odoo-series/sfx/ui_pop.wav",
    click: "assets/odoo-series/sfx/ui_tap.wav",
    error: "assets/odoo-series/sfx/soft_thud.wav",
    whoosh: "assets/odoo-series/sfx/whoosh.mp3",
    chime: "assets/odoo-series/sfx/ui_confirm.wav",
    swoosh: "assets/odoo-series/sfx/swoosh_fast.mp3",
    tick: "assets/odoo-series/sfx/tick.wav",
    coin: "assets/odoo-series/sfx/ui_pop_soft.wav",
  },
} as const;
