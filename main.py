import struct
import zlib
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, Response

app = FastAPI(title="FotoGPS Map Camera - Local")


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    crc = zlib.crc32(chunk) & 0xFFFFFFFF
    return struct.pack("!I", len(data)) + chunk + struct.pack("!I", crc)


def render_png_icon(size: int) -> bytes:
    bg = (15, 17, 21, 255)
    border = (42, 47, 58, 255)
    yellow = (250, 204, 21, 255)
    mint = (52, 211, 153, 255)
    dark_card = (24, 27, 32, 255)

    pad = max(4, int(size * 0.06))
    cam_l, cam_r = int(size * 0.18), int(size * 0.82)
    cam_t, cam_b = int(size * 0.34), int(size * 0.74)

    cx, cy = int(size * 0.44), int(size * 0.54)
    r_lens = int(size * 0.11)

    px, py = int(size * 0.69), int(size * 0.48)
    r_pin = int(size * 0.08)

    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            px_col = bg

            if (x == pad or x == size - 1 - pad) and pad <= y <= size - 1 - pad:
                px_col = border
            elif (y == pad or y == size - 1 - pad) and pad <= x <= size - 1 - pad:
                px_col = border

            if cam_l <= x <= cam_r and cam_t <= y <= cam_b:
                if (
                    x <= cam_l + max(2, size // 40)
                    or x >= cam_r - max(2, size // 40)
                    or y <= cam_t + max(2, size // 40)
                    or y >= cam_b - max(2, size // 40)
                ):
                    px_col = yellow
                else:
                    px_col = dark_card

            dx_l = x - cx
            dy_l = y - cy
            dist_l2 = dx_l * dx_l + dy_l * dy_l
            if r_lens * r_lens <= dist_l2 <= int((r_lens * 1.25) ** 2):
                px_col = mint
            elif dist_l2 < (r_lens // 2) ** 2:
                px_col = yellow

            dx_p = x - px
            dy_p = y - py
            if dx_p * dx_p + dy_p * dy_p <= r_pin * r_pin:
                px_col = yellow if dx_p * dx_p + dy_p * dy_p >= (r_pin // 2) ** 2 else bg
            elif py < y <= py + int(r_pin * 2.1):
                half_w = max(1.0, r_pin * (1.0 - (y - py) / (r_pin * 2.1)))
                if abs(dx_p) <= half_w:
                    px_col = yellow

            raw.extend(px_col)

    ihdr = struct.pack("!IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


ICON_192_PNG = render_png_icon(192)
ICON_512_PNG = render_png_icon(512)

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

SCRIPT_HTML = """<script>
const video=document.getElementById('video'),canvas=document.getElementById('canvas'),preview=document.getElementById('preview');
const mapTileImg=document.getElementById('mapTileImg'),noteDrawer=document.getElementById('noteDrawer'),noteInput=document.getElementById('noteInput'),toast=document.getElementById('toast');
let facingMode='environment',stream=null,zoomFactor=1,lastDataUrl=null,showingPreview=false;
let gps={lat:null,lon:null,title:'Ubicación GPS',addr:'Obteniendo dirección...',note:'Capture'};
function showToast(m){toast.textContent=m;toast.style.display='block';clearTimeout(window._tt);window._tt=setTimeout(()=>{toast.style.display='none';},2400);}
function formatDateStamp(){const now=new Date(),w=now.toLocaleDateString('es-CL',{weekday:'long'}),d=now.toLocaleDateString('es-CL'),t=now.toLocaleTimeString('es-CL',{hour:'2-digit',minute:'2-digit',second:'2-digit'}),om=-now.getTimezoneOffset(),s=om>=0?'+':'-',h=String(Math.floor(Math.abs(om)/60)).padStart(2,'0');return `${w}, ${d}  ${t} GMT${s}${h}:00`;}
function updateClockAndNote(){document.getElementById('stTime').textContent=formatDateStamp();const v=noteInput.value.trim();gps.note=v||'Capture';document.getElementById('stNote').textContent=`Note: ${gps.note}`;}
setInterval(updateClockAndNote,1000);noteInput.addEventListener('input',updateClockAndNote);updateClockAndNote();
function latLonToTile(lat,lon,z){const lr=lat*Math.PI/180,n=Math.pow(2,z),x=Math.floor(((lon+180)/360)*n),y=Math.floor(((1-Math.log(Math.tan(lr)+1/Math.cos(lr))/Math.PI)/2)*n);return{x,y,z};}
async function fetchLocationDetails(lat,lon){const{x,y,z}=latLonToTile(lat,lon,16);mapTileImg.crossOrigin='anonymous';mapTileImg.src=`https://tile.openstreetmap.org/${z}/${x}/${y}.png`;try{const r=await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}&zoom=18&addressdetails=1`);const d=await r.json();if(d&&d.address){const a=d.address,city=a.city||a.town||a.village||a.municipality||'Santiago',reg=a.state||a.region||'Región Metropolitana',cnt=a.country||'Chile',fl=a.country_code==='cl'?' 🇨🇱':'';gps.title=`${city}, ${reg}, ${cnt}${fl}`;const rd=a.road||'',hn=a.house_number?` ${a.house_number}`:'',pc=a.postcode?`${a.postcode} `:'',sb=a.suburb||a.neighbourhood||'';gps.addr=`${rd}${hn}${rd?', ':''}${pc}${city}${sb?', '+sb:''}, ${reg}, ${cnt}`;}else if(d&&d.display_name){gps.addr=d.display_name;}document.getElementById('stTitle').textContent=gps.title;document.getElementById('stAddr').textContent=gps.addr;}catch(_){}}
function startGPS(){if(!('geolocation'in navigator))return;navigator.geolocation.watchPosition((p)=>{const lat=p.coords.latitude,lon=p.coords.longitude,ft=gps.lat===null;gps.lat=lat.toFixed(6);gps.lon=lon.toFixed(6);document.getElementById('stCoords').textContent=`Lat ${gps.lat}° Long ${gps.lon}°`;if(ft)fetchLocationDetails(lat,lon);},()=>showToast('Activa el permiso de ubicación GPS'),{enableHighAccuracy:true,maximumAge:4000,timeout:15000});}
async function startCamera(){if(stream)stream.getTracks().forEach(t=>t.stop());try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:facingMode},width:{ideal:1920},height:{ideal:1080}},audio:false});video.srcObject=stream;}catch(_){showToast('Permiso de cámara requerido (HTTPS)');}}
function saveFileLocal(du){if(!du)return;const a=document.createElement('a'),st=new Date().toISOString().replace(/[:.]/g,'-').slice(0,19);a.download=`GPSMapCam_${st}.jpg`;a.href=du;document.body.appendChild(a);a.click();document.body.removeChild(a);showToast(`Grabada localmente: ${a.download}`);}
document.getElementById('captureBtn').addEventListener('click',()=>{const vw=video.videoWidth||1280,vh=video.videoHeight||720;canvas.width=vw;canvas.height=vh;const ctx=canvas.getContext('2d'),sw=vw/zoomFactor,sh=vh/zoomFactor,sx=(vw-sw)/2,sy=(vh-sh)/2;ctx.drawImage(video,sx,sy,sw,sh,0,0,vw,vh);const sc=Math.max(vw,vh)/1080,mg=Math.round(24*sc),ch=Math.round(230*sc),cy=vh-ch-mg,cw=vw-mg*2;ctx.fillStyle='rgba(12,14,18,.78)';ctx.fillRect(mg,cy,cw,ch);const ms=ch-Math.round(24*sc),mx=mg+Math.round(12*sc),my=cy+Math.round(12*sc);ctx.fillStyle='#1f2937';ctx.fillRect(mx,my,ms,ms);try{if(mapTileImg.complete&&mapTileImg.naturalWidth>0)ctx.drawImage(mapTileImg,mx,my,ms,ms);}catch(_){}ctx.fillStyle='#ef4444';ctx.beginPath();ctx.arc(mx+ms/2,my+ms/2,Math.round(10*sc),0,Math.PI*2);ctx.fill();ctx.strokeStyle='#fff';ctx.lineWidth=Math.max(2,Math.round(3*sc));ctx.stroke();const tx=mx+ms+Math.round(18*sc),mw=mg+cw-tx-Math.round(12*sc);let ty=my+Math.round(24*sc);const stp=Math.round(34*sc);ctx.fillStyle='#fff';ctx.font=`bold ${Math.round(26*sc)}px system-ui,sans-serif`;ctx.fillText(gps.title.slice(0,38),tx,ty,mw);ty+=stp;ctx.font=`${Math.round(20*sc)}px system-ui,sans-serif`;ctx.fillStyle='#e5e7eb';ctx.fillText(gps.addr.slice(0,62),tx,ty,mw);ty+=stp;ctx.fillText(gps.lat?`Lat ${gps.lat}° Long ${gps.lon}°`:'Lat --.------° Long ---.------°',tx,ty,mw);ty+=stp;ctx.fillText(formatDateStamp(),tx,ty,mw);ty+=stp;ctx.fillText(`Note: ${gps.note}`,tx,ty,mw);lastDataUrl=canvas.toDataURL('image/jpeg',0.92);preview.src=lastDataUrl;saveFileLocal(lastDataUrl);});
document.querySelectorAll('.zoom-pill').forEach((b,i)=>{b.addEventListener('click',()=>{document.querySelectorAll('.zoom-pill').forEach(x=>x.classList.remove('active'));b.classList.add('active');zoomFactor=i===2?2:1;video.style.transform=`scale(${zoomFactor})`;});});
document.getElementById('switchCamBtn').addEventListener('click',()=>{facingMode=facingMode==='environment'?'user':'environment';startCamera();});
const toggleNote=()=>{const o=noteDrawer.style.display==='block';noteDrawer.style.display=o?'none':'block';if(!o)noteInput.focus();};
document.getElementById('noteToggleBtn').addEventListener('click',toggleNote);document.getElementById('noteQuickBtn').addEventListener('click',toggleNote);
const refreshAddr=()=>{if(gps.lat&&gps.lon){fetchLocationDetails(parseFloat(gps.lat),parseFloat(gps.lon));showToast('Actualizando dirección...');}else showToast('Esperando coordenadas GPS...');};
document.getElementById('gpsRefreshBtn').addEventListener('click',refreshAddr);document.getElementById('addrRefreshBtn').addEventListener('click',refreshAddr);
document.getElementById('saveCopyBtn').addEventListener('click',()=>{if(lastDataUrl)saveFileLocal(lastDataUrl);else showToast('Toma una foto primero');});
document.getElementById('previewToggleBtn').addEventListener('click',()=>{if(!lastDataUrl){showToast('Sin captura previa aún');return;}showingPreview=!showingPreview;preview.style.display=showingPreview?'block':'none';video.style.display=showingPreview?'none':'block';});
document.getElementById('torchBtn').addEventListener('click',async()=>{if(!stream)return;const tr=stream.getVideoTracks()[0],cp=tr.getCapabilities?tr.getCapabilities():{};if(cp.torch){const cur=tr.getSettings().torch||false;await tr.applyConstraints({advanced:[{torch:!cur}]});showToast(!cur?'Linterna activada':'Linterna apagada');}else showToast('Linterna no soportada en este navegador');});
document.getElementById('infoBtn').addEventListener('click',()=>{showToast(gps.lat?`GPS activo: ${gps.lat}, ${gps.lon}`:'Buscando señal GPS...');});
startCamera();startGPS();
</script>
</body>
</html>"""

HTML_CONTENT = "\n".join([HEAD_HTML, BODY_HTML, SCRIPT_HTML])


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML_CONTENT


@app.get("/icon-192.png")
def icon_192():
    return Response(content=ICON_192_PNG, media_type="image/png")


@app.get("/icon-512.png")
def icon_512():
    return Response(content=ICON_512_PNG, media_type="image/png")


@app.get("/manifest.json")
def manifest_json():
    return JSONResponse(
        {
            "id": "/",
            "name": "GPS Map Cam Local",
            "short_name": "GPS Map Cam",
            "description": "Cámara con estampado de mapa, coordenadas GPS, dirección, fecha y nota guardada localmente.",
            "start_url": "/",
            "scope": "/",
            "lang": "es",
            "display": "standalone",
            "orientation": "portrait",
            "background_color": "#000000",
            "theme_color": "#000000",
            "icons": [
                {
                    "src": "/icon-192.png",
                    "sizes": "192x192",
                    "type": "image/png",
                    "purpose": "any",
                },
                {
                    "src": "/icon-512.png",
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "any maskable",
                },
            ],
        },
        media_type="application/manifest+json",
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}
  
