HEAD_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#000000">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="GPS Map Cam">
<link rel="manifest" href="/manifest.json">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" sizes="192x192" href="/icon-192.png">
<title>GPS Map Cam Local</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;user-select:none}
html,body{height:100dvh;width:100%;overflow:hidden;background:#000;color:#fff;font-family:system-ui,-apple-system,Roboto,sans-serif}
body{display:flex;flex-direction:column}
.top-bar{height:48px;flex-shrink:0;background:#000;display:flex;align-items:center;justify-content:space-around;padding:0 .5rem;z-index:5}
.icon-btn{background:transparent;border:none;color:#e5e7eb;font-size:1.1rem;padding:.35rem .6rem;border-radius:999px;cursor:pointer}
.stage{position:relative;flex:1;min-height:0;background:#09090b;display:flex;align-items:center;justify-content:center;overflow:hidden}
video,img#preview{width:100%;height:100%;object-fit:cover}
img#preview{display:none}
.zoom-bar{position:absolute;bottom:136px;left:50%;transform:translateX(-50%);display:flex;gap:.55rem;z-index:4}
.zoom-pill{width:32px;height:32px;border-radius:50%;border:none;background:rgba(0,0,0,.6);color:#fff;font-size:.7rem;font-weight:700;cursor:pointer}
.zoom-pill.active{background:rgba(0,0,0,.88);color:#facc15;border:1px solid #facc15}
.stamp-card{position:absolute;bottom:8px;left:8px;right:8px;background:rgba(12,14,18,.78);backdrop-filter:blur(6px);border-radius:6px;padding:7px;display:flex;gap:9px;align-items:stretch;z-index:4;pointer-events:none}
.map-box{width:88px;min-width:88px;height:88px;border-radius:4px;background:#1f2937;position:relative;overflow:hidden;display:flex;align-items:center;justify-content:center;border:1px solid rgba(255,255,255,.15)}
.map-box img{width:100%;height:100%;object-fit:cover;display:block}
.map-pin{position:absolute;width:11px;height:11px;background:#ef4444;border:2px solid #fff;border-radius:50%;transform:translate(-50%,-50%);top:50%;left:50%;box-shadow:0 0 6px rgba(0,0,0,.8)}
.map-badge{position:absolute;bottom:2px;left:3px;font-size:.62rem;font-weight:800;color:#fff;text-shadow:0 1px 3px #000}
.stamp-info{flex:1;min-width:0;font-size:.69rem;line-height:1.25}
.stamp-title{font-size:.82rem;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.stamp-addr{color:#e5e7eb;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-top:1px}
.stamp-coords,.stamp-time,.stamp-note{color:#f3f4f6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.note-drawer{display:none;position:absolute;top:8px;left:8px;right:8px;background:rgba(17,20,26,.94);border:1px solid #374151;border-radius:8px;padding:8px;z-index:6}
.note-drawer input{width:100%;background:#090b0e;color:#fff;border:1px solid #4b5563;border-radius:6px;padding:6px 8px;font-size:.82rem;outline:none}
.mode-bar{flex-shrink:0;background:#000;padding:4px 0;display:flex;justify-content:center;gap:1.1rem;font-size:.68rem;font-weight:700;letter-spacing:.04em;color:#9ca3af}
.mode-bar span.active{color:#facc15}
.bottom-bar{flex-shrink:0;background:#000;padding:6px 12px 10px;display:flex;align-items:center;justify-content:space-between}
.side-action{display:flex;flex-direction:column;align-items:center;gap:2px;background:transparent;border:none;color:#e5e7eb;font-size:.65rem;cursor:pointer;min-width:58px}
.side-action span.ico{font-size:1.15rem}
.shutter-btn{width:62px;height:62px;border-radius:50%;background:#facc15;border:4px solid #000;outline:2px solid #fff;cursor:pointer;flex-shrink:0}
.shutter-btn:active{transform:scale(.95)}
.toast{position:fixed;top:54px;left:50%;transform:translateX(-50%);background:rgba(16,185,129,.94);color:#042f2e;font-size:.76rem;font-weight:700;padding:5px 12px;border-radius:999px;display:none;z-index:10}
canvas{display:none}
</style>
</head>"""

BODY_HTML = """<body>
<div id="toast" class="toast"></div>
<div class="top-bar">
<button class="icon-btn" id="gpsRefreshBtn" title="Actualizar GPS">⌖</button>
<button class="icon-btn" id="torchBtn" title="Linterna">⚡</button>
<button class="icon-btn" id="noteToggleBtn" title="Nota">📝</button>
<button class="icon-btn" id="gridBtn" title="Guía">⊞</button>
<button class="icon-btn" id="switchCamBtn" title="Cambiar cámara">⟳</button>
<button class="icon-btn" id="infoBtn" title="Estado">⚙</button>
</div>
<div class="stage">
<video id="video" autoplay playsinline muted></video>
<img id="preview" alt="Captura GPS">
<div class="note-drawer" id="noteDrawer">
<input id="noteInput" type="text" placeholder="Escribe una nota para estampar..." maxlength="70">
</div>
<div class="zoom-bar">
<button class="zoom-pill" data-zoom="1">0.6x</button>
<button class="zoom-pill active" data-zoom="1">1x</button>
<button class="zoom-pill" data-zoom="2">2x</button>
</div>
<div class="stamp-card" id="stampCard">
<div class="map-box">
<img id="mapTileImg" alt="Mapa">
<div class="map-pin"></div>
<div class="map-badge">GPS Map</div>
</div>
<div class="stamp-info">
<div class="stamp-title" id="stTitle">Buscando ubicación... 🇨🇱</div>
<div class="stamp-addr" id="stAddr">Esperando señal GPS...</div>
<div class="stamp-coords" id="stCoords">Lat --.------° Long ---.------°</div>
<div class="stamp-time" id="stTime">--/--/---- --:--:-- GMT-03:00</div>
<div class="stamp-note" id="stNote">Note: Capture</div>
</div>
</div>
</div>
<div class="mode-bar">
<span>COMPARTIR FOTO</span>
<span class="active">FOTO</span>
<span>LOCAL</span>
<span>GPS STAMP</span>
</div>
<div class="bottom-bar" id="cameraBottom">
<button class="side-action" id="previewToggleBtn"><span class="ico">🖼</span><span>Vista previa</span></button>
<button class="side-action" id="addrRefreshBtn"><span class="ico">📍</span><span>Dirección</span></button>
<button class="shutter-btn" id="captureBtn" title="Capturar y grabar local"></button>
<button class="side-action" id="saveCopyBtn"><span class="ico">📁</span><span>Almacenamiento</span></button>
<button class="side-action" id="noteQuickBtn"><span class="ico">📋</span><span>Nota</span></button>
</div>
<canvas id="canvas"></canvas>"""
