import io
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, Response
from PIL import Image, ImageDraw

app = FastAPI(title="FotoGPS Map Camera - Local")


def render_png_icon(size: int) -> bytes:
    img = Image.new("RGBA", (size, size), (15, 17, 21, 255))
    draw = ImageDraw.Draw(img)

    pad = max(4, int(size * 0.05))
    stroke = max(3, int(size * 0.028))

    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=int(size * 0.18),
        outline=(42, 47, 58, 255),
        width=max(2, stroke // 2),
    )

    cam_left = int(size * 0.20)
    cam_right = int(size * 0.80)
    cam_top = int(size * 0.34)
    cam_bottom = int(size * 0.74)
    draw.rounded_rectangle(
        [cam_left, cam_top, cam_right, cam_bottom],
        radius=int(size * 0.06),
        fill=(24, 27, 32, 255),
        outline=(250, 204, 21, 255),
        width=stroke,
    )

    draw.polygon(
        [
            (int(size * 0.34), cam_top),
            (int(size * 0.40), int(size * 0.24)),
            (int(size * 0.60), int(size * 0.24)),
            (int(size * 0.66), cam_top),
        ],
        fill=(24, 27, 32, 255),
        outline=(250, 204, 21, 255),
    )

    cx, cy = int(size * 0.46), int(size * 0.54)
    r_outer = int(size * 0.11)
    r_inner = int(size * 0.04)
    draw.ellipse(
        [cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
        fill=(15, 17, 21, 255),
        outline=(52, 211, 153, 255),
        width=stroke,
    )
    draw.ellipse(
        [cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner],
        fill=(250, 204, 21, 255),
    )

    px, py = int(size * 0.69), int(size * 0.50)
    pr = int(size * 0.085)
    draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(250, 204, 21, 255))
    draw.polygon(
        [
            (px - pr + 1, py + int(pr * 0.25)),
            (px + pr - 1, py + int(pr * 0.25)),
            (px, py + int(pr * 2.15)),
        ],
        fill=(250, 204, 21, 255),
    )
    hole = max(2, int(pr * 0.38))
    draw.ellipse([px - hole, py - hole, px + hole, py + hole], fill=(15, 17, 21, 255))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


ICON_192_PNG = render_png_icon(192)
ICON_512_PNG = render_png_icon(512)

HTML_CONTENT = """
<!DOCTYPE html>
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
        * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
        body {
            font-family: system-ui, -apple-system, Roboto, sans-serif;
            background: #000000;
            color: #ffffff;
            display: flex;
            flex-direction: column;
            min-height: 100dvh;
            overflow: hidden;
        }

        .top-bar {
            height: 52px;
            background: #000000;
            display: flex;
            align-items: center;
            justify-content: space-around;
            padding: 0 0.5rem;
            z-index: 5;
        }
        .icon-btn {
            background: transparent;
            border: none;
            color: #e5e7eb;
            font-size: 1.15rem;
            padding: 0.4rem 0.65rem;
            border-radius: 999px;
            cursor: pointer;
        }
        .icon-btn.active { color: #facc15; background: rgba(250, 204, 21, 0.15); }

        .stage {
            position: relative;
            flex: 1;
            background: #09090b;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        video, img#preview {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        img#preview { display: none; }

        .zoom-bar {
            position: absolute;
            bottom: 158px;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            gap: 0.6rem;
            z-index: 4;
        }
        .zoom-pill {
            width: 34px;
            height: 34px;
            border-radius: 50%;
            border: none;
            background: rgba(0, 0, 0, 0.55);
            color: #ffffff;
            font-size: 0.72rem;
            font-weight: 700;
            cursor: pointer;
        }
        .zoom-pill.active {
            background: rgba(0, 0, 0, 0.85);
            color: #facc15;
            border: 1px solid #facc15;
        }

        .stamp-card {
            position: absolute;
            bottom: 10px;
            left: 10px;
            right: 10px;
            background: rgba(12, 14, 18, 0.76);
            backdrop-filter: blur(6px);
            border-radius: 6px;
            padding: 8px;
            display: flex;
            gap: 10px;
            align-items: stretch;
            z-index: 4;
            pointer-events: none;
        }
        .map-box {
            width: 96px;
            min-width: 96px;
            height: 96px;
            border-radius: 4px;
            background: #1f2937;
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 1px solid rgba(255,255,255,0.15);
        }
        .map-box img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
        .map-pin {
            position: absolute;
            width: 12px;
            height: 12px;
            background: #ef4444;
            border: 2px solid #ffffff;
            border-radius: 50%;
            transform: translate(-50%, -50%);
            top: 50%;
            left: 50%;
            box-shadow: 0 0 6px rgba(0,0,0,0.8);
        }
        .map-badge {
            position: absolute;
            bottom: 2px;
            left: 3px;
            font-size: 0.65rem;
            font-weight: 800;
            color: #ffffff;
            text-shadow: 0 1px 3px #000;
        }
        .stamp-info {
            flex: 1;
            min-width: 0;
            font-size: 0.72rem;
            line-height: 1.3;
        }
        .stamp-title {
            font-size: 0.86rem;
            font-weight: 700;
            color: #ffffff;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .stamp-addr {
            color: #e5e7eb;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            margin-top: 1px;
        }
        .stamp-coords, .stamp-time, .stamp-note {
            color: #f3f4f6;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .note-drawer {
            display: none;
            position: absolute;
            top: 10px;
            left: 10px;
            right: 10px;
            background: rgba(17, 20, 26, 0.94);
            border: 1px solid #374151;
            border-radius: 8px;
            padding: 8px;
            z-index: 6;
        }
        .note-drawer input {
            width: 100%;
            background: #090b0e;
            color: #fff;
            border: 1px solid #4b5563;
            border-radius: 6px;
            padding: 6px 8px;
            font-size: 0.82rem;
            outline: none;
        }

        .mode-bar {
            background: #000000;
            padding: 6px 0;
            display: flex;
            justify-content: center;
            gap: 1.2rem;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            color: #9ca3af;
        }
        .mode-bar span.active { color: #facc15; }

        .bottom-bar {
            background: #000000;
            padding: 10px 16px 14px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .side-action {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 3px;
            background: transparent;
            border: none;
            color: #e5e7eb;
            font-size: 0.68rem;
            cursor: pointer;
            min-width: 64px;
        }
        .side-action span.ico { font-size: 1.25rem; }

        .shutter-btn {
            width: 68px;
            height: 68px;
            border-radius: 50%;
            background: #facc15;
            border: 4px solid #000000;
            outline: 2px solid #ffffff;
            cursor: pointer;
        }
        .shutter-btn:active { transform: scale(0.95); }

        .toast {
            position: fixed;
            top: 60px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(16, 185, 129, 0.92);
            color: #042f2e;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 5px 12px;
            border-radius: 999px;
            display: none;
            z-index: 10;
        }

        canvas { display: none; }
    </style>
</head>
<body>
    <div id="toast" class="toast"></div>

    <div class="top-bar">
        <button class="icon-btn" id="gpsRefreshBtn" title="Actualizar GPS">⌖</button>
        <button class="icon-btn" id="torchBtn" title="Linterna / Modo">⚡</button>
        <button class="icon-btn" id="noteToggleBtn" title="Nota">📝</button>
        <button class="icon-btn" id="gridBtn" title="Guía">⊞</button>
        <button class="icon-btn" id="switchCamBtn" title="Cambiar cámara">⟳</button>
        <button class="icon-btn" id="infoBtn" title="Estado">⚙</button>
    </div>

    <div class="stage">
        <video id="video" autoplay playsinline muted></video>
        <img id="preview" alt="Captura GPS">

        <div class="note-drawer" id="noteDrawer">
            <input id="noteInput" type="text" placeholder="Escribe una nota para estampar (ej: Capture)..." maxlength="70">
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
        <button class="side-action" id="previewToggleBtn">
            <span class="ico">🖼</span>
            <span>Vista previa</span>
        </button>
        <button class="side-action" id="addrRefreshBtn">
            <span class="ico">📍</span>
            <span>Dirección</span>
        </button>
        <button class="shutter-btn" id="captureBtn" title="Capturar y grabar local"></button>
        <button class="side-action" id="saveCopyBtn">
            <span class="ico">📁</span>
            <span>Almacenamiento</span>
        </button>
        <button class="side-action" id="noteQuickBtn">
            <span class="ico">📋</span>
            <span>Nota</span>
        </button>
    </div>

    <canvas id="canvas"></canvas>

    <script>
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const preview = document.getElementById('preview');
        const mapTileImg = document.getElementById('mapTileImg');
        const noteDrawer = document.getElementById('noteDrawer');
        const noteInput = document.getElementById('noteInput');
        const toast = document.getElementById('toast');

        let facingMode = 'environment';
        let stream = null;
        let zoomFactor = 1;
        let lastDataUrl = null;
        let showingPreview = false;

        let gps = {
            lat: null,
            lon: null,
            title: 'Ubicación GPS',
            addr: 'Obteniendo dirección...',
            note: 'Capture'
        };

        function showToast(msg) {
            toast.textContent = msg;
            toast.style.display = 'block';
            clearTimeout(window._toastTimer);
            window._toastTimer = setTimeout(() => { toast.style.display = 'none'; }, 2400);
        }

        function formatDateStamp() {
            const now = new Date();
            const weekday = now.toLocaleDateString('es-CL', { weekday: 'long' });
            const dateStr = now.toLocaleDateString('es-CL');
            const timeStr = now.toLocaleTimeString('es-CL', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
            const offsetMin = -now.getTimezoneOffset();
            const sign = offsetMin >= 0 ? '+' : '-';
            const hours = String(Math.floor(Math.abs(offsetMin) / 60)).padStart(2, '0');
            return `${weekday}, ${dateStr}  ${timeStr} GMT${sign}${hours}:00`;
        }

        function updateClockAndNote() {
            document.getElementById('stTime').textContent = formatDateStamp();
            const val = noteInput.value.trim();
            gps.note = val || 'Capture';
            document.getElementById('stNote').textContent = `Note: ${gps.note}`;
        }
        setInterval(updateClockAndNote, 1000);
        noteInput.addEventListener('input', updateClockAndNote);
        updateClockAndNote();

        function latLonToTile(lat, lon, zoom) {
            const latRad = (lat * Math.PI) / 180;
            const n = Math.pow(2, zoom);
            const x = Math.floor(((lon + 180) / 360) * n);
            const y = Math.floor(((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2) * n);
            return { x, y, z: zoom };
        }

        async function fetchLocationDetails(lat, lon) {
            const { x, y, z } = latLonToTile(lat, lon, 16);
            mapTileImg.crossOrigin = 'anonymous';
            mapTileImg.src = `https://tile.openstreetmap.org/${z}/${x}/${y}.png`;

            try {
                const res = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}&zoom=18&addressdetails=1`);
                const data = await res.json();
                if (data && data.address) {
                    const a = data.address;
                    const city = a.city || a.town || a.village || a.municipality || 'Santiago';
                    const region = a.state || a.region || 'Región Metropolitana';
                    const country = a.country || 'Chile';
                    const flag = (a.country_code === 'cl') ? ' 🇨🇱' : '';
                    gps.title = `${city}, ${region}, ${country}${flag}`;

                    const road = a.road || '';
                    const house = a.house_number ? ` ${a.house_number}` : '';
                    const postcode = a.postcode ? `${a.postcode} ` : '';
                    const suburb = a.suburb || a.neighbourhood || '';
                    gps.addr = `${road}${house}${road ? ', ' : ''}${postcode}${city}${suburb ? ', ' + suburb : ''}, ${region}, ${country}`;
                } else if (data && data.display_name) {
                    gps.addr = data.display_name;
                }
                document.getElementById('stTitle').textContent = gps.title;
                document.getElementById('stAddr').textContent = gps.addr;
            } catch (_) {}
        }

        function startGPS() {
            if (!('geolocation' in navigator)) return;
            navigator.geolocation.watchPosition(
                (pos) => {
                    const lat = pos.coords.latitude;
                    const lon = pos.coords.longitude;
                    const firstTime = gps.lat === null;
                    gps.lat = lat.toFixed(6);
                    gps.lon = lon.toFixed(6);
                    document.getElementById('stCoords').textContent = `Lat ${gps.lat}° Long ${gps.lon}°`;
                    if (firstTime) {
                        fetchLocationDetails(lat, lon);
                    }
                },
                () => showToast('Activa el permiso de ubicación GPS'),
                { enableHighAccuracy: true, maximumAge: 4000, timeout: 15000 }
            );
        }

        async function startCamera() {
            if (stream) stream.getTracks().forEach(t => t.stop());
            try {
                stream = await navigator.mediaDevices.getUserMedia({
                    video: {
                        facingMode: { ideal: facingMode },
                        width: { ideal: 1920 },
                        height: { ideal: 1080 }
                    },
                    audio: false
                });
                video.srcObject = stream;
            } catch (_) {
                showToast('Permiso de cámara requerido (HTTPS)');
            }
        }

        function saveFileLocal(dataUrl) {
            if (!dataUrl) return;
            const a = document.createElement('a');
            const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
            a.download = `GPSMapCam_${stamp}.jpg`;
            a.href = dataUrl;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            showToast(`Grabada localmente: ${a.download}`);
        }

        document.getElementById('captureBtn').addEventListener('click', () => {
            const vw = video.videoWidth || 1280;
            const vh = video.videoHeight || 720;
            canvas.width = vw;
            canvas.height = vh;
            const ctx = canvas.getContext('2d');

            // Aplica zoom digital centrado sobre el video
            const sw = vw / zoomFactor;
            const sh = vh / zoomFactor;
            const sx = (vw - sw) / 2;
            const sy = (vh - sh) / 2;
            ctx.drawImage(video, sx, sy, sw, sh, 0, 0, vw, vh);

            // Dibujar tarjeta tipo GPS Map Camera en la parte inferior
            const scale = Math.max(vw, vh) / 1080;
            const margin = Math.round(24 * scale);
            const cardH = Math.round(230 * scale);
            const cardY = vh - cardH - margin;
            const cardW = vw - margin * 2;

            ctx.fillStyle = 'rgba(12, 14, 18, 0.78)';
            ctx.fillRect(margin, cardY, cardW, cardH);

            const mapSize = cardH - Math.round(24 * scale);
            const mapX = margin + Math.round(12 * scale);
            const mapY = cardY + Math.round(12 * scale);

            ctx.fillStyle = '#1f2937';
            ctx.fillRect(mapX, mapY, mapSize, mapSize);
            try {
                if (mapTileImg.complete && mapTileImg.naturalWidth > 0) {
  
