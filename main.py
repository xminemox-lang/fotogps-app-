import base64
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, Response

app = FastAPI(title="FotoGPS Stamp - Local")

SVG_ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <rect width="512" height="512" rx="112" fill="#0f1115"/>
  <rect x="24" y="24" width="464" height="464" rx="92" fill="none" stroke="#2a2f3a" stroke-width="8"/>
  <rect x="104" y="164" width="304" height="212" rx="34" fill="#181b20" stroke="#38bdf8" stroke-width="14"/>
  <path d="M176 164 L202 120 L310 120 L336 164" fill="#181b20" stroke="#38bdf8" stroke-width="14" stroke-linejoin="round"/>
  <circle cx="236" cy="270" r="56" fill="#0f1115" stroke="#34d399" stroke-width="14"/>
  <circle cx="236" cy="270" r="20" fill="#38bdf8"/>
  <path d="M356 210 C328 210 306 232 306 260 C306 298 356 346 356 346 C356 346 406 298 406 260 C406 232 384 210 356 210 Z" fill="#38bdf8"/>
  <circle cx="356" cy="260" r="16" fill="#0f1115"/>
</svg>""".strip()

SVG_DATA_URI = "data:image/svg+xml;base64," + base64.b64encode(SVG_ICON.encode("utf-8")).decode("ascii")

HTML_CONTENT = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta name="theme-color" content="#0f1115">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="FotoGPS">
    <link rel="manifest" href="/manifest.json">
    <link rel="icon" type="image/svg+xml" href="/icon.svg">
    <link rel="apple-touch-icon" href="/icon.svg">
    <title>FotoGPS Local</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: system-ui, -apple-system, sans-serif;
            background: #0f1115;
            color: #f3f4f6;
            display: flex;
            flex-direction: column;
            min-height: 100dvh;
        }}
        header {{
            padding: 0.9rem 1rem;
            background: #181b20;
            border-bottom: 1px solid #2a2f3a;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .brand {{ display: flex; align-items: center; gap: 0.55rem; }}
        .brand img {{ width: 28px; height: 28px; border-radius: 7px; }}
        header h1 {{ font-size: 1.05rem; font-weight: 700; }}
        .badge-local {{
            font-size: 0.72rem;
            color: #9ca3af;
            margin-left: 0.35rem;
            font-weight: 500;
        }}
        .gps-pill {{
            font-size: 0.78rem;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            background: #f59e0b22;
            color: #fbbf24;
            font-weight: 600;
        }}
        .gps-pill.ready {{ background: #10b98122; color: #34d399; }}
        .gps-pill.error {{ background: #ef444422; color: #f87171; }}

        .viewer {{
            position: relative;
            flex: 1;
            background: #000;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }}
        video, img#preview {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}
        img#preview {{ display: none; }}

        .hud {{
            position: absolute;
            bottom: 12px;
            left: 12px;
            right: 12px;
            background: rgba(15, 17, 21, 0.78);
            backdrop-filter: blur(6px);
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            font-size: 0.8rem;
            line-height: 1.4;
            pointer-events: none;
        }}
        .hud strong {{ color: #38bdf8; }}

        .status-msg {{
            text-align: center;
            font-size: 0.82rem;
            color: #34d399;
            background: #181b20;
            padding: 0.35rem 0.75rem;
            min-height: 1.6rem;
        }}

        .controls {{
            padding: 1rem;
            background: #181b20;
            border-top: 1px solid #2a2f3a;
            display: flex;
            gap: 0.75rem;
            justify-content: center;
            align-items: center;
        }}
        button {{
            border: none;
            border-radius: 12px;
            padding: 0.85rem 1.2rem;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
        }}
        button:active {{ opacity: 0.8; }}
        .btn-primary {{ background: #2563eb; color: #fff; flex: 1; }}
        .btn-secondary {{ background: #2a2f3a; color: #e5e7eb; }}
        .btn-success {{ background: #10b981; color: #06281e; flex: 1; }}
        canvas {{ display: none; }}
    </style>
</head>
<body>
    <header>
        <div class="brand">
            <img src="/icon.svg" alt="Ícono FotoGPS">
            <h1>FotoGPS<span class="badge-local">Solo local</span></h1>
        </div>
        <span id="gpsStatus" class="gps-pill">Buscando GPS...</span>
    </header>

    <div class="viewer">
        <video id="video" autoplay playsinline muted></video>
        <img id="preview" alt="Foto estampada">
        <div class="hud" id="hudOverlay">
            <div><strong>GPS:</strong> <span id="hudCoords">Obteniendo coordenadas...</span></div>
            <div><strong>Lugar:</strong> <span id="hudAddress">Resolviendo dirección...</span></div>
            <div><strong>Fecha:</strong> <span id="hudTime">--/--/---- --:--:--</span></div>
        </div>
    </div>

    <div id="localStatus" class="status-msg"></div>

    <div class="controls" id="cameraControls">
        <button class="btn-secondary" id="switchBtn" title="Cambiar cámara">🔄</button>
        <button class="btn-primary" id="captureBtn">📸 Tomar y Grabar Local</button>
    </div>

    <div class="controls" id="resultControls" style="display:none;">
        <button class="btn-secondary" id="retakeBtn">↩️ Otra foto</button>
        <button class="btn-success" id="saveAgainBtn">💾 Grabar copia</button>
    </div>

    <canvas id="canvas"></canvas>

    <script>
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const preview = document.getElementById('preview');
        const gpsStatus = document.getElementById('gpsStatus');
        const hudCoords = document.getElementById('hudCoords');
        const hudAddress = document.getElementById('hudAddress');
        const hudTime = document.getElementById('hudTime');
        const localStatus = document.getElementById('localStatus');

        let currentFacingMode = 'environment';
        let currentStream = null;
        let gpsData = {{ lat: null, lon: null, acc: null, address: 'Ubicación sin dirección' }};
        let lastGeocodeTime = 0;
        let lastStampedDataUrl = null;

        function formatNow() {{
            const now = new Date();
            return now.toLocaleDateString('es-CL') + ' ' + now.toLocaleTimeString('es-CL');
        }}
        setInterval(() => {{ hudTime.textContent = formatNow(); }}, 1000);
        hudTime.textContent = formatNow();

        async function startCamera() {{
            if (currentStream) {{
                currentStream.getTracks().forEach(t => t.stop());
            }}
            try {{
                currentStream = await navigator.mediaDevices.getUserMedia({{
                    video: {{
                        facingMode: {{ ideal: currentFacingMode }},
                        width: {{ ideal: 1920 }},
                        height: {{ ideal: 1080 }}
                    }},
                    audio: false
                }});
                video.srcObject = currentStream;
            }} catch (err) {{
                localStatus.style.color = '#f87171';
                localStatus.textContent = 'No se pudo acceder a la cámara. Revisa permisos e HTTPS.';
            }}
        }}

        function startGPS() {{
            if (!('geolocation' in navigator)) {{
                gpsStatus.textContent = 'Sin soporte GPS';
                gpsStatus.className = 'gps-pill error';
                return;
            }}
            navigator.geolocation.watchPosition(
                async (pos) => {{
                    const {{ latitude, longitude, accuracy }} = pos.coords;
                    gpsData.lat = latitude.toFixed(6);
                    gpsData.lon = longitude.toFixed(6);
                    gpsData.acc = Math.round(accuracy);

                    gpsStatus.textContent = `GPS ±${{gpsData.acc}}m`;
                    gpsStatus.className = 'gps-pill ready';
                    hudCoords.textContent = `${{gpsData.lat}}, ${{gpsData.lon}} (±${{gpsData.acc}}m)`;

                    const now = Date.now();
                    if (now - lastGeocodeTime > 15000) {{
                        lastGeocodeTime = now;
                        try {{
                            const res = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${{latitude}}&lon=${{longitude}}&zoom=17`);
                            const data = await res.json();
                            if (data && data.display_name) {{
                                gpsData.address = data.display_name.split(',').slice(0, 3).join(',');
                                hudAddress.textContent = gpsData.address;
                            }}
                        }} catch (_) {{}}
                    }}
                }},
                () => {{
                    gpsStatus.textContent = 'Permiso GPS denegado';
                    gpsStatus.className = 'gps-pill error';
                    hudCoords.textContent = 'Activa la ubicación en el dispositivo';
                }},
                {{ enableHighAccuracy: true, maximumAge: 5000, timeout: 15000 }}
            );
        }}

        function saveLocally(dataUrl) {{
            if (!dataUrl) return;
            const link = document.createElement('a');
            const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
            link.download = `FotoGPS_${{stamp}}.jpg`;
            link.href = dataUrl;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            localStatus.style.color = '#34d399';
            localStatus.textContent = `Grabada localmente en tu teléfono (${{link.download}})`;
        }}

        document.getElementById('captureBtn').addEventListener('click', () => {{
            const w = video.videoWidth || 1280;
            const h = video.videoHeight || 720;
            canvas.width = w;
            canvas.height = h;

            const ctx = canvas.getContext('2d');
            ctx.drawImage(video, 0, 0, w, h);

            const scale = Math.max(w, h) / 1000;
            const padding = Math.round(22 * scale);
            const fontSize = Math.round(24 * scale);
            const lineHeight = Math.round(32 * scale);
            const boxHeight = (lineHeight * 3) + (padding * 1.6);

            ctx.fillStyle = 'rgba(10, 12, 16, 0.72)';
            ctx.fillRect(0, h - boxHeight, w, boxHeight);

            ctx.fillStyle = '#38bdf8';
            ctx.fillRect(0, h - boxHeight, w, Math.round(4 * scale));

            ctx.fillStyle = '#ffffff';
            ctx.font = `bold ${{fontSize}}px system-ui, sans-serif`;
            const coordsLine = gpsData.lat
                ? `GPS: ${{gpsData.lat}}, ${{gpsData.lon}} (±${{gpsData.acc}}m)`
                : 'GPS: Coordenadas no disponibles';
            const addrLine = `Ubicación: ${{gpsData.address}}`;
            const timeLine = `Fecha/Hora: ${{formatNow()}}`;

            const startY = h - boxHeight + padding + fontSize * 0.8;
            ctx.fillText(coordsLine, padding, startY);
            ctx.font = `${{Math.round(fontSize * 0.92)}}px system-ui, sans-serif`;
            ctx.fillStyle = '#e5e7eb';
            ctx.fillText(addrLine, padding, startY + lineHeight);
            ctx.fillText(timeLine, padding, startY + (lineHeight * 2));

            lastStampedDataUrl = canvas.toDataURL('image/jpeg', 0.92);
            preview.src = lastStampedDataUrl;
            video.style.display = 'none';
            document.getElementById('hudOverlay').style.display = 'none';
            preview.style.display = 'block';

            document.getElementById('cameraControls').style.display = 'none';
            document.getElementById('resultControls').style.display = 'flex';

            saveLocally(lastStampedDataUrl);
        }});

        document.getElementById('saveAgainBtn').addEventListener('click', () => {{
            saveLocally(lastStampedDataUrl);
        }});

        document.getElementById('switchBtn').addEventListener('click', () => {{
            currentFacingMode = currentFacingMode === 'environment' ? 'user' : 'environment';
            startCamera();
        }});

        document.getElementById('retakeBtn').addEventListener('click', () => {{
            localStatus.textContent = '';
            preview.style.display = 'none';
            video.style.display = 'block';
            document.getElementById('hudOverlay').style.display = 'block';
            document.getElementById('resultControls').style.display = 'none';
            document.getElementById('cameraControls').style.display = 'flex';
        }});

        startCamera();
        startGPS();
    </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML_CONTENT


@app.get("/icon.svg")
def icon_svg():
    return Response(content=SVG_ICON, media_type="image/svg+xml")


@app.get("/manifest.json")
def manifest_json():
    return JSONResponse(
        {
            "name": "FotoGPS Local",
            "short_name": "FotoGPS",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#0f1115",
            "theme_color": "#0f1115",
            "icons": [
                {
                    "src": SVG_DATA_URI,
                    "sizes": "any",
                    "type": "image/svg+xml",
                    "purpose": "any maskable",
                }
            ],
        },
        media_type="application/manifest+json",
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}
  
