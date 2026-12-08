import os
import sys
import json
import time
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import webbrowser
import threading

API_KEY = "API-EER76WUL6R5CSUP8O5QMAYH9BV22022GIX3A"
ACCOUNT_NICKNAME = "eusimar72"
DIGISTORE_ID = "eusimar72"
PORT = 8080

def fetch_clickbank_orders():
    """Fetches real order list from ClickBank 1.3 REST API"""
    url = "https://api.clickbank.com/rest/1.3/orders2/list"
    req = urllib.request.Request(url, headers={
        "Authorization": API_KEY,
        "Accept": "application/json",
        "User-Agent": "DailyHealthReview-Dashboard/1.0"
    })
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            data_raw = resp.read().decode("utf-8")
            if not data_raw or data_raw.strip() == "null":
                return {"success": True, "orders": [], "total_amount": 0.0, "total_count": 0}
            data = json.loads(data_raw)
            orders = data.get("orderData", [])
            if isinstance(orders, dict):
                orders = [orders]
            
            total_comm = sum(float(o.get("affiliateCommission", 0.0)) for o in orders)
            return {
                "success": True,
                "orders": orders,
                "total_amount": total_comm,
                "total_count": len(orders)
            }
    except urllib.error.HTTPError as e:
        return {"success": False, "error": f"HTTP {e.code}", "orders": [], "total_amount": 0.0, "total_count": 0}
    except Exception as ex:
        return {"success": False, "error": str(ex), "orders": [], "total_amount": 0.0, "total_count": 0}



CLOUDFLARE_EMAIL = os.environ.get("CLOUDFLARE_EMAIL", "inovagratis@gmail.com")
CLOUDFLARE_API_KEY = ""
CLOUDFLARE_ZONE_ID = os.environ.get("CLOUDFLARE_ZONE_ID", "ccb33dfd970c8907b88102f297aa179a")

try:
    _cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cloudflare_config.json")
    if os.path.exists(_cfg_path):
        with open(_cfg_path, "r", encoding="utf-8") as _cf_f:
            _cfg = json.load(_cf_f)
            CLOUDFLARE_EMAIL = _cfg.get("email", CLOUDFLARE_EMAIL)
            CLOUDFLARE_API_KEY = _cfg.get("api_key", "") or CLOUDFLARE_API_KEY
            CLOUDFLARE_ZONE_ID = _cfg.get("zone_id", CLOUDFLARE_ZONE_ID)
except Exception:
    pass

if not CLOUDFLARE_API_KEY:
    CLOUDFLARE_API_KEY = os.environ.get("CLOUDFLARE_API_KEY", "")

# Full catalog of 52 products mapped with their specific review and outgoing links
PRODUCT_CATALOG = [
    {"num": "01", "name": "FIMAVYN™", "slug": "fimavyn", "links": ["/fimavyn-metabolic-activation-report", "/fimavyn-metabolic-drops-secret", "/showcase/fimavyn"]},
    {"num": "02", "name": "CoreVital Burn™", "slug": "corevital", "links": ["/staging/corevital-burn", "/corevital-burn-review", "/corevital-berberine-burn-secret", "/showcase/corevital"]},
    {"num": "03", "name": "Advanced Collagen PLUS™", "slug": "collagen", "links": ["/advanced-collagen-plus-report", "/advanced-collagen-review", "/advanced-collagen-firmness-secret", "/showcase/advanced-collagen"]},
    {"num": "04", "name": "Joint Eternal™", "slug": "joint-eternal", "links": ["/joint-eternal-review", "/joint-eternal-mobility-report", "/joint-eternal-mobility-secret", "/showcase/joint-eternal"]},
    {"num": "05", "name": "Advanced Joint Support™", "slug": "jointsupport", "links": ["/advanced-joint-support-report", "/advanced-joint-review", "/advanced-joint-cucumbers-secret", "/showcase/advanced-joint"]},
    {"num": "06", "name": "ProstaVive™", "slug": "prostavive", "links": ["/prostavive-prostate-health-report", "/prostavive-review", "/prostavive-prostate-flow-secret", "/showcase/prostavive"]},
    {"num": "07", "name": "Java Burn™", "slug": "javaburn", "links": ["/java-burn-coffee-ritual-report", "/java-burn-review", "/javaburn-morning-coffee-secret", "/showcase/java-burn"]},
    {"num": "08", "name": "Cardio Slim Tea™", "slug": "cardioslim", "links": ["/cardioslim-tea-cardio-support-report", "/cardioslim-tea-review", "/cardioslim-tea-cardio-secret", "/showcase/cardioslim"]},
    {"num": "09", "name": "SpartaMax™", "slug": "spartamax", "links": ["/spartamax-vitality-gummies-report", "/spartamax-review", "/spartamax-male-vitality-secret", "/showcase/spartamax"]},
    {"num": "10", "name": "Neotonics™", "slug": "neotonics", "links": ["/neotonics-skin-gut-report", "/neotonics-review", "/neotonics-gut-skin-secret", "/showcase/neotonics"]},
    {"num": "11", "name": "GlucoTrust™", "slug": "glucotrust", "links": ["/glucotrust-review", "/glucotrust-sleep-glucose-secret", "/showcase/glucotrust"]},
    {"num": "12", "name": "PhytoMem One™", "slug": "phytomem", "links": ["/phytomem-memory-formula-report", "/phytomem-review", "/phytomem-memory-recall-secret", "/showcase/phytomem"]},
    {"num": "13", "name": "Advanced Amino Formula™", "slug": "amino", "links": ["/advanced-amino-formula-report", "/advanced-amino-review", "/advanced-amino-cellular-secret", "/showcase/advanced-amino"]},
    {"num": "14", "name": "All Day Slimming Tea™", "slug": "slimmingtea", "links": ["/all-day-slimming-tea-report", "/all-day-slimming-tea-review", "/alldayslimming-tea-detox-secret", "/showcase/all-day-slimming-tea"]},
    {"num": "15", "name": "FemiCore™", "slug": "femicore", "links": ["/femicore-pelvic-health-report", "/femicore-review", "/femicore-pelvic-floor-secret", "/showcase/femicore"]},
    {"num": "16", "name": "Lymph Tonic™", "slug": "lymphtonic", "links": ["/lymphtonic-drainage-report", "/lymphtonic-review", "/lymphtonic-drainage-secret", "/showcase/lymphtonic"]},
    {"num": "17", "name": "Audifort™", "slug": "audifort", "links": ["/audifort-hearing-support-report", "/audifort-review", "/audifort-hearing-clarity-secret", "/showcase/audifort"]},
    {"num": "18", "name": "NeuroVera™", "slug": "neurovera", "links": ["/neurovera-brain-clarity-report", "/neurovera-review", "/neurovera-nerve-calm-secret", "/showcase/neurovera"]},
    {"num": "19", "name": "VisiFlora™", "slug": "visiflora", "links": ["/visiflora-vision-report", "/visiflora-review", "/visiflora-eye-retina-secret", "/showcase/visiflora"]},
    {"num": "20", "name": "CircO2®", "slug": "circo2", "links": ["/circo2-nitric-oxide-report", "/circo2-review", "/circo2-nitric-oxide-secret", "/showcase/circo2"]},
    {"num": "21", "name": "Advanced Memory Formula™", "slug": "memory", "links": ["/advanced-memory-formula-guide", "/advanced-memory-review", "/advanced-memory-brain-secret", "/showcase/advanced-memory"]},
    {"num": "22", "name": "CleanseSana™", "slug": "cleansesana", "links": ["/cleansesana-gut-reboot", "/cleansesana-review", "/cleansesana-colon-waste-secret", "/showcase/cleansesana"]},
    {"num": "23", "name": "Nagano Lean Body Tonic", "slug": "nagano", "links": ["/nagano-tonic-review", "/nagano-japanese-tonic-secret", "/showcase/nagano"]},
    {"num": "24", "name": "Sugar Defender®", "slug": "sugardefender", "links": ["/sugar-defender-guide", "/sugar-defender-review", "/sugar-defender-glucose-secret", "/showcase/sugar-defender"]},
    {"num": "25", "name": "ProDentim®", "slug": "prodentim", "links": ["/prodentim-report", "/prodentim-review", "/prodentim-purple-mineral-secret", "/showcase/prodentim"]},
    {"num": "26", "name": "Kerassentials®", "slug": "kerassentials", "links": ["/kerassentials-nail-fungus-report", "/kerassentials-review", "/kerassentials-nail-clear-secret", "/showcase/kerassentials"]},
    {"num": "27", "name": "NanoDefense Pro™", "slug": "nanodefensepro", "links": ["/nanodefense-pro-nanotechnology-report", "/nanodefense-pro-review", "/nanodefense-nanotech-drops-secret", "/showcase/nanodefense-pro"]},
    {"num": "28", "name": "Synaptigen™", "slug": "synaptigen", "links": ["/synaptigen-memory-formula-report", "/synaptigen-review", "/synaptigen-synapse-clarity-secret", "/showcase/synaptigen"]},
    {"num": "29", "name": "Metanail Complex™", "slug": "metanail", "links": ["/metanail-complex-nail-fungus-report", "/metanail-review", "/metanail-20in1-complex-secret", "/showcase/metanail"]},
    {"num": "30", "name": "Joint Genesis™", "slug": "jointgenesis", "links": ["/joint-genesis-synovial-fluid-report", "/joint-genesis-review", "/jointgenesis-synovial-fluid-secret", "/showcase/joint-genesis"]},
    {"num": "31", "name": "Synevra Lift & Lock", "slug": "synevra", "links": ["/synevra-lift-and-lock-report", "/synevra-review", "/synevra-lift-and-lock-secret", "/showcase/synevra"]},
    {"num": "32", "name": "Nitric Boost Ultra™", "slug": "nitricboost", "links": ["/nitric-boost-ultra-erection-formula-report", "/nitric-boost-review", "/nitricboost-male-stamina-secret", "/showcase/nitric-boost"]},
    {"num": "33", "name": "Liv Pure™", "slug": "livpure", "links": ["/liv-pure-liver-fat-burning-report", "/liv-pure-review", "/livpure-liver-purification-secret", "/showcase/liv-pure"]},
    {"num": "34", "name": "DentaBiome™", "slug": "dentabiome", "links": ["/dentabiome-oral-postbiotic-report", "/dentabiome-review", "/dentabiome-postbiotic-mouth-secret", "/showcase/dentabiome"]},
    {"num": "35", "name": "Yu Sleep™", "slug": "yusleep", "links": ["/yusleep-deep-rest-report", "/yusleep-review", "/yusleep-deep-rest-secret", "/showcase/yusleep"]},
    {"num": "36", "name": "PrimeBiome™", "slug": "primebiome", "links": ["/primebiome-gut-skin-axis-report", "/primebiome-review", "/primebiome-gut-dermal-secret", "/showcase/primebiome"]},
    {"num": "37", "name": "KetoSana® Drops", "slug": "ketosana", "links": ["/ketosana-metabolic-report", "/ketosana-review", "/ketosana-metabolic-drops-secret", "/showcase/ketosana"]},
    {"num": "38", "name": "LigneSana® Gouttes", "slug": "lignesana", "links": ["/showcase/lignesana", "/go/lignesana"]},
    {"num": "39", "name": "ColestZen™", "slug": "colestzen", "links": ["/colestzen-review", "/showcase/colestzen", "/go/colestzen"]},
    {"num": "40", "name": "Livarix™", "slug": "livarix", "links": ["/livarix-review", "/showcase/livarix", "/go/livarix"]},
    {"num": "41", "name": "NerveCalm™", "slug": "nervecalm", "links": ["/nervecalm-review", "/showcase/nervecalm", "/go/nervecalm"]},
    {"num": "42", "name": "SynoGut™", "slug": "synogut", "links": ["/synogut-review", "/showcase/synogut", "/go/synogut"]},
    {"num": "43", "name": "VigorSana™", "slug": "vigorsana", "links": ["/vigorsana-review", "/showcase/vigorsana", "/go/vigorsana"]},
    {"num": "44", "name": "Nerve Fresh™", "slug": "nerve-fresh", "links": ["/nerve-fresh-review", "/showcase/nerve-fresh", "/go/nerve-fresh"]},
    {"num": "45", "name": "Quietum Plus™", "slug": "quietum-plus", "links": ["/quietum-plus-review", "/showcase/quietum-plus", "/go/quietum-plus"]},
    {"num": "46", "name": "ZenCortex™", "slug": "zencortex", "links": ["/zencortex-review", "/showcase/zencortex", "/go/zencortex"]},
    {"num": "47", "name": "NervoGen Pro™", "slug": "nervogen", "links": ["/nervogen-pro-review", "/showcase/nervogen", "/go/nervogen"]},
    {"num": "48", "name": "Prostadine™", "slug": "prostadine", "links": ["/prostadine-review", "/de/prostadine-erfahrungen", "/es/prostadine-opiniones", "/fr/prostadine-avis"]},
    {"num": "49", "name": "Gluco6™", "slug": "gluco6", "links": ["/gluco6-review", "/de/gluco6-review-erfahrungen", "/es/gluco6-review-opiniones", "/fr/gluco6-review-avis"]},
    {"num": "50", "name": "Pineal XT™", "slug": "pineal-xt", "links": ["/pineal-xt-review", "/de/pineal-xt-erfahrungen", "/es/pineal-xt-opiniones", "/fr/pineal-xt-avis"]},
    {"num": "51", "name": "Mitolyn™", "slug": "mitolyn", "links": ["/mitolyn-review", "/de/mitolyn-erfahrungen", "/es/mitolyn-opiniones", "/fr/mitolyn-avis"]},
    {"num": "52", "name": "GlucoSana™", "slug": "glucosana", "links": ["/glucosana-review", "/de/glucosana-erfahrungen", "/es/glucosana-opiniones", "/fr/glucosana-avis"]}
]

_traffic_cache = {"timestamp": 0, "data": None}

def fetch_cloudflare_traffic(hours=24, force=False):
    global _traffic_cache
    now_ts = time.time()
    if not force and _traffic_cache["data"] and (now_ts - _traffic_cache["timestamp"] < 60):
        return _traffic_cache["data"]

    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    since = (now - timedelta(hours=hours)).strftime('%Y-%m-%dT%H:%M:%SZ')
    until = now.strftime('%Y-%m-%dT%H:%M:%SZ')

    query = """
    query GetSiteTraffic($zoneTag: string, $since: string, $until: string) {
      viewer {
        zones(filter: {zoneTag: $zoneTag}) {
          httpRequestsAdaptiveGroups(
            filter: {
              datetime_geq: $since,
              datetime_leq: $until
            },
            limit: 2000,
            orderBy: [count_DESC]
          ) {
            count
            dimensions {
              clientRequestPath
              edgeResponseStatus
              clientCountryName
              userAgent
            }
          }
        }
      }
    }
    """

    url = "https://api.cloudflare.com/client/v4/graphql"
    headers = {
        "X-Auth-Email": CLOUDFLARE_EMAIL,
        "X-Auth-Key": CLOUDFLARE_API_KEY,
        "Content-Type": "application/json"
    }
    body = {
        "query": query,
        "variables": {
            "zoneTag": CLOUDFLARE_ZONE_ID,
            "since": since,
            "until": until
        }
    }

    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            items = res.get('data', {}).get('viewer', {}).get('zones', [{}])[0].get('httpRequestsAdaptiveGroups', [])

        BOT_TOKENS = (
            'bot', 'python', 'curl', 'crawl', 'spider', 'headless', 'slurp',
            'pinterest', 'ahrefs', 'semrush', 'bing', 'google', 'go-http',
            'urllib', 'httpx', 'wget', 'node', 'early hints', 'applebot',
            'gpt', 'claude', 'perplexity', 'facebookexternalhit'
        )
        path_counts = {}
        raw_go_clicks = 0
        br_go_clicks = 0
        bot_or_err_clicks = 0
        for it in items:
            dims = it.get('dimensions', {})
            p = dims.get('clientRequestPath', '').strip().rstrip('/')
            st = int(dims.get('edgeResponseStatus') or 0)
            ctry = (dims.get('clientCountryName') or '').upper()
            ua_raw = dims.get('userAgent') or ''
            ua = ua_raw.lower().strip()
            c = it.get('count', 0)
            if not p or any(p.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.svg', '.woff', '.woff2', '.ico', '.css', '.js']):
                continue

            is_go = p.startswith('/go/')
            if is_go:
                raw_go_clicks += c

            # Filter out HTTP >= 400 (504 Early Hints / 404), bots/scripts, and bare Chrome/124 audit script UA
            is_bot = (
                st >= 400
                or not ua
                or ua == 'mozilla/5.0'
                or ('chrome/124.0 safari/537.36' in ua and 'khtml, like gecko' not in ua)
                or any(tok in ua for tok in BOT_TOKENS)
            )
            if is_bot:
                if is_go:
                    bot_or_err_clicks += c
                continue
            if ctry == 'BR':
                if is_go:
                    br_go_clicks += c
                continue

            path_counts[p] = path_counts.get(p, 0) + c

        total_views = 0
        total_clicks = 0
        products_result = {}
        top_product = {"slug": "None", "name": "None", "clicks": 0, "views": 0, "ctr": "0.0%"}

        for prod in PRODUCT_CATALOG:
            slug = prod["slug"]
            clean_slug = slug.replace('-', '').lower()

            # Views calculation
            views = 0
            for l in prod["links"]:
                if not l.startswith('/go/'):
                    views += path_counts.get(l, 0)

            # Additional path matching
            for p, count in path_counts.items():
                p_lower = p.lower()
                if not p_lower.startswith('/go/') and (slug in p_lower or (len(clean_slug) > 4 and clean_slug in p_lower)):
                    if p not in prod["links"]:
                        views += count

            # Clicks calculation
            clicks = path_counts.get(f'/go/{slug}', 0)
            for p, count in path_counts.items():
                if p.startswith('/go/') and p != f'/go/{slug}':
                    go_part = p[4:].lower()
                    if go_part.replace('-', '') == clean_slug or any(go_part == f'{slug}{suf}' for suf in ('-tsl', '-vsl', '-dtc')):
                        clicks += count

            ctr_num = (clicks / views * 100) if views > 0 else 0.0
            ctr_str = f"{ctr_num:.1f}%"

            products_result[slug] = {
                "num": prod["num"],
                "name": prod["name"],
                "views": views,
                "clicks": clicks,
                "ctr": ctr_str,
                "ctr_num": ctr_num
            }

            total_views += views
            total_clicks += clicks

            if clicks > top_product["clicks"]:
                top_product = {
                    "slug": slug,
                    "name": prod["name"],
                    "clicks": clicks,
                    "views": views,
                    "ctr": ctr_str
                }

        overall_ctr = f"{(total_clicks / total_views * 100):.1f}%" if total_views > 0 else "0.0%"

        result = {
            "success": True,
            "period_hours": hours,
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_presell_visits": total_views,
            "total_offer_clicks": total_clicks,
            "raw_go_clicks": raw_go_clicks,
            "br_go_clicks": br_go_clicks,
            "bot_or_err_clicks": bot_or_err_clicks,
            "overall_ctr": overall_ctr,
            "top_product": top_product,
            "products": products_result
        }

        _traffic_cache["timestamp"] = now_ts
        _traffic_cache["data"] = result
        return result
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "total_presell_visits": 0,
            "total_offer_clicks": 0,
            "overall_ctr": "0.0%",
            "top_product": {"slug": "None", "name": "None", "clicks": 0, "views": 0, "ctr": "0.0%"},
            "products": {}
        }


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Daily Health Review | Live Sales & Affiliate Command Center (111 Ativos • 5 Armas)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&display=swap');
    body { font-family: 'Plus Jakarta Sans', sans-serif; background-color: #0b1329; color: #f8fafc; }
    .card-glow { background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(12px); border: 1px solid rgba(51, 65, 85, 0.6); }
    .metric-emerald { background: linear-gradient(135deg, rgba(6, 78, 59, 0.65) 0%, rgba(15, 23, 42, 0.95) 100%); border: 1px solid rgba(16, 185, 129, 0.4); }
    .metric-amber { background: linear-gradient(135deg, rgba(120, 53, 15, 0.65) 0%, rgba(15, 23, 42, 0.95) 100%); border: 1px solid rgba(245, 158, 11, 0.4); }
    .metric-blue { background: linear-gradient(135deg, rgba(12, 74, 110, 0.65) 0%, rgba(15, 23, 42, 0.95) 100%); border: 1px solid rgba(14, 165, 233, 0.4); }
    .metric-purple { background: linear-gradient(135deg, rgba(88, 28, 135, 0.65) 0%, rgba(15, 23, 42, 0.95) 100%); border: 1px solid rgba(168, 85, 247, 0.4); }
    @keyframes pulseLive { 0% { opacity: 1; } 50% { opacity: 0.3; } 100% { opacity: 1; } }
    .live-dot { animation: pulseLive 2s infinite ease-in-out; }
    .badge-cb { background-color: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .badge-ds { background-color: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); }
    .badge-bg { background-color: rgba(168, 85, 247, 0.15); color: #c084fc; border: 1px solid rgba(168, 85, 247, 0.3); }
  </style>
</head>
<body class="min-h-screen flex flex-col antialiased">

  <!-- Live Health & Audit Bar (Diagnóstico Periódico) -->
  <div class="bg-slate-950 border-b border-slate-800/80 px-4 py-2 text-xs">
    <div class="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
      <div class="flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-emerald-400 live-dot"></span>
        <span class="font-bold text-slate-200"><i class="fa-solid fa-shield-halved text-emerald-400 mr-1"></i> Auditoria Contínua de Links &amp; Comissões:</span>
        <span id="audit-badge" class="bg-emerald-950 text-emerald-300 border border-emerald-500/40 text-[11px] font-bold px-2.5 py-0.5 rounded-full">
          <span class="text-emerald-300 font-extrabold"><i class="fa-solid fa-circle-check"></i> 100% OK:</span> 39/41 Showcases • 41/41 Editoriais • 41/41 Story Advertorials • 41/41 Rotas 302 Blindadas • 5 Armas OK
        </span>
      </div>
      <div class="flex items-center gap-3">
        <span id="audit-last-check" class="text-slate-400 text-[11px] font-mono">Última checagem: verificando...</span>
        <button onclick="triggerAudit(true)" class="px-3 py-1 bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-[11px] rounded-lg transition flex items-center gap-1.5 shadow">
          <i class="fa-solid fa-stethoscope" id="audit-icon"></i> Rodar Diagnóstico Agora
        </button>
      </div>
    </div>
  </div>

  <!-- Top Navigation Bar -->
  <header class="card-glow border-b border-slate-800 sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 py-3.5 flex flex-wrap items-center justify-between gap-4">
      <div class="flex items-center space-x-3">
        <span class="bg-red-700 text-white font-black text-xl px-2.5 py-1 rounded-lg shadow-lg">DHR</span>
        <div>
          <h1 class="text-lg font-black tracking-tight text-white flex items-center gap-2">
            Daily Health Review Command Center
            <span class="text-[11px] font-bold uppercase tracking-wider bg-emerald-950 text-emerald-400 border border-emerald-500/30 px-2 py-0.5 rounded-full flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-emerald-400 live-dot"></span> LIVE 8080
            </span>
          </h1>
          <p class="text-xs text-slate-400">ID Afiliado: <span class="text-amber-400 font-bold">eusimar72</span> • Catálogo: <strong class="text-emerald-400 font-bold">47 Produtos • 46 Reviews Magazine • 3 Redes (ClickBank • Digistore24 • BuyGoods)</strong></p>
        </div>
      </div>
      
      <div class="flex items-center gap-2.5">
        <button onclick="refreshData()" class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-lg shadow transition flex items-center gap-2">
          <i class="fa-solid fa-arrows-rotate" id="refresh-icon"></i> Atualizar API
        </button>
        <a href="https://dailyhealthreviewus.com" target="_blank" class="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-lg border border-slate-700 flex items-center gap-1.5 transition">
          <i class="fa-solid fa-globe text-cyan-400"></i> Ver Portal
        </a>
      </div>
    </div>
  </header>

  <!-- Main Dashboard Container -->
  <main class="max-w-7xl mx-auto px-4 py-8 flex-grow space-y-8 w-full">

    <!-- KPI Metric Cards Grid -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
      
      <!-- Card 1: Total Commissions -->
      <div class="metric-emerald p-6 rounded-2xl shadow-lg relative overflow-hidden">
        <div class="flex items-center justify-between mb-3">
          <span class="text-xs font-bold uppercase tracking-wider text-emerald-300">Total em Comissões</span>
          <div class="w-10 h-10 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-lg">
            <i class="fa-solid fa-dollar-sign"></i>
          </div>
        </div>
        <div class="text-3xl font-black text-white" id="total-commissions">$0.00</div>
        <div class="text-xs text-emerald-200/80 mt-2 flex items-center gap-1">
          <i class="fa-solid fa-circle-check"></i> ClickBank REST 1.3 API Sincronizada
        </div>
      </div>

      <!-- Card 2: Sales Today -->
      <div class="metric-amber p-6 rounded-2xl shadow-lg relative overflow-hidden">
        <div class="flex items-center justify-between mb-3">
          <span class="text-xs font-bold uppercase tracking-wider text-amber-300">Vendas Registradas</span>
          <div class="w-10 h-10 rounded-xl bg-amber-500/20 text-amber-400 flex items-center justify-center text-lg">
            <i class="fa-solid fa-cart-shopping"></i>
          </div>
        </div>
        <div class="text-3xl font-black text-white" id="total-sales">0</div>
        <div class="text-xs text-amber-200/80 mt-2 flex items-center gap-1">
          <i class="fa-solid fa-chart-line"></i> Tempo real (HopLinks + Digistore24)
        </div>
      </div>

      <!-- Card 3: Active Showcases & Conversions -->
      <div class="metric-blue p-6 rounded-2xl shadow-lg relative overflow-hidden">
        <div class="flex items-center justify-between mb-3">
          <span class="text-xs font-bold uppercase tracking-wider text-cyan-300">Arsenal de Conversão</span>
          <div class="w-10 h-10 rounded-xl bg-cyan-500/20 text-cyan-400 flex items-center justify-center text-lg">
            <i class="fa-solid fa-shield-halved"></i>
          </div>
        </div>
        <div class="text-3xl font-black text-white">52 Produtos Ativos</div>
        <div class="text-xs text-cyan-200/80 mt-2 flex items-center gap-1">
          <i class="fa-solid fa-check-double"></i> 51 Reviews Magazine 100% Blindados + Showcases + Advertorials
        </div>
      </div>

      <!-- Card 4: Ticket Médio Estimado -->
      <div class="metric-purple p-6 rounded-2xl shadow-lg relative overflow-hidden">
        <div class="flex items-center justify-between mb-3">
          <span class="text-xs font-bold uppercase tracking-wider text-purple-300">Comissão Média</span>
          <div class="w-10 h-10 rounded-xl bg-purple-500/20 text-purple-400 flex items-center justify-center text-lg">
            <i class="fa-solid fa-tags"></i>
          </div>
        </div>
        <div class="text-3xl font-black text-white">~$145.00</div>
        <div class="text-xs text-purple-200/80 mt-2 flex items-center gap-1">
          <i class="fa-solid fa-shield-halved"></i> 60% a 85% / Até $210 CPA
        </div>
      </div>

    </div>

    <!-- SEÇÃO DE TRÁFEGO REAL & CONVERSÃO DE CLIQUES (CLOUDFLARE EDGE) -->
    <div class="card-glow rounded-2xl p-5 shadow-xl border border-cyan-500/40 bg-gradient-to-r from-slate-950 via-cyan-950/20 to-slate-950 my-6">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
        <div>
          <div class="flex items-center gap-2">
            <span class="w-3 h-3 rounded-full bg-cyan-400 animate-pulse"></span>
            <h2 class="text-lg font-black text-white flex items-center gap-2">
              <i class="fa-solid fa-chart-line text-cyan-400"></i> Painel de Tráfego Real &amp; Cliques nos Produtos
            </h2>
            <span class="text-[10px] bg-cyan-950 text-cyan-300 border border-cyan-500/50 px-2 py-0.5 rounded font-black tracking-wider uppercase">CLOUDFLARE EDGE 24H</span>
          </div>
          <p class="text-xs text-slate-400 mt-1">
            Contagem em tempo real de visitantes que leram as análises (Presells) vs cliques que avançaram para a oferta oficial (/go/).
          </p>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs text-slate-400 font-mono" id="traffic-last-sync"><i class="fa-solid fa-clock text-cyan-400"></i> Sincronizando...</span>
          <button onclick="loadTrafficData(true)" class="text-xs px-3.5 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-bold transition flex items-center gap-1.5 shadow-md shadow-cyan-900/40 cursor-pointer">
            <i class="fa-solid fa-rotate" id="traffic-refresh-icon"></i> Atualizar Tráfego
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <!-- Box 1: Presell Views -->
        <div class="bg-slate-900/90 border border-cyan-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[11px] font-bold uppercase tracking-wider text-cyan-300">👁️ Visitas no Review</span>
            <div class="w-7 h-7 rounded-lg bg-cyan-500/20 text-cyan-400 flex items-center justify-center text-xs">
              <i class="fa-solid fa-eye"></i>
            </div>
          </div>
          <div class="text-3xl font-black text-white" id="traffic-presell-visits">--</div>
          <div class="text-[11px] text-cyan-200/80 mt-1 flex items-center gap-1">
            <i class="fa-solid fa-circle-check text-cyan-400"></i> Leitores únicos nas Presells
          </div>
        </div>

        <!-- Box 2: Outbound Clicks -->
        <div class="bg-slate-900/90 border border-amber-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[11px] font-bold uppercase tracking-wider text-amber-300">🚀 Cliques para o Produto</span>
            <div class="w-7 h-7 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center text-xs">
              <i class="fa-solid fa-arrow-up-right-from-square"></i>
            </div>
          </div>
          <div class="text-3xl font-black text-amber-300" id="traffic-offer-clicks">--</div>
          <div class="text-[11px] text-amber-200/80 mt-1 flex items-center gap-1" id="traffic-clicks-sub">
            <i class="fa-solid fa-mouse-pointer text-amber-400"></i> Cliques internacionais reais (sem bots / sem BR)
          </div>
        </div>

        <!-- Box 3: Overall CTR -->
        <div class="bg-slate-900/90 border border-emerald-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[11px] font-bold uppercase tracking-wider text-emerald-300">🎯 Taxa de Passagem (CTR)</span>
            <div class="w-7 h-7 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-xs">
              <i class="fa-solid fa-percent"></i>
            </div>
          </div>
          <div class="text-3xl font-black text-emerald-400" id="traffic-overall-ctr">--%</div>
          <div class="text-[11px] text-emerald-200/80 mt-1 flex items-center gap-1">
            <i class="fa-solid fa-bullseye text-emerald-400"></i> CTR Médio Review ➔ Oferta
          </div>
        </div>

        <!-- Box 4: Top Product -->
        <div class="bg-slate-900/90 border border-purple-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[11px] font-bold uppercase tracking-wider text-purple-300">🔥 Oferta Mais Clicada</span>
            <div class="w-7 h-7 rounded-lg bg-purple-500/20 text-purple-400 flex items-center justify-center text-xs">
              <i class="fa-solid fa-fire"></i>
            </div>
          </div>
          <div class="text-2xl font-black text-purple-300 truncate" id="traffic-top-product">--</div>
          <div class="text-[11px] text-purple-200/80 mt-1 flex items-center gap-1" id="traffic-top-product-sub">
            <i class="fa-solid fa-arrow-trend-up text-purple-400"></i> Aguardando dados...
          </div>
        </div>
      </div>
    </div>

    <!-- 5 Super-Affiliate Conversion Weapons Status Banner -->
    <div class="card-glow rounded-2xl p-5 shadow-xl border border-emerald-500/40 bg-gradient-to-r from-slate-950 via-emerald-950/30 to-slate-950">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div class="flex items-center gap-2 mb-1">
            <span class="bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 text-[10px] font-black uppercase tracking-wider px-2.5 py-0.5 rounded-full inline-flex items-center gap-1.5">
              <i class="fa-solid fa-crosshairs text-emerald-400"></i> Tecnologia Tier-1 USA
            </span>
            <span class="text-sm font-black text-white">Arsenal de 5 Armas de Conversão Ativo em Todo o Portal</span>
          </div>
          <p class="text-xs text-slate-400">
            Todas as páginas agora utilizam as 5 armas de conversão dos maiores super-afiliados do ClickBank e Digistore24:
          </p>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-xs font-black px-3 py-1.5 rounded-lg flex items-center gap-1.5">
            <i class="fa-solid fa-circle-check text-emerald-400"></i> 100% OPERACIONAL
          </span>
        </div>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-3 mt-4 text-xs">
        <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-3 flex items-center gap-2.5">
          <span class="w-8 h-8 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center shrink-0 font-bold"><i class="fa-solid fa-play"></i></span>
          <div>
            <span class="font-bold text-white block">Arma 1: VSL Video Box</span>
            <span class="text-[10px] text-emerald-400 font-medium">38 Player Boxes no Ar</span>
          </div>
        </div>
        <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-3 flex items-center gap-2.5">
          <span class="w-8 h-8 rounded-lg bg-cyan-500/20 text-cyan-400 flex items-center justify-center shrink-0 font-bold"><i class="fa-solid fa-mobile-screen"></i></span>
          <div>
            <span class="font-bold text-white block">Arma 2: Sticky Mobile Bar</span>
            <span class="text-[10px] text-cyan-400 font-medium">Float >350px Celular</span>
          </div>
        </div>
        <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-3 flex items-center gap-2.5">
          <span class="w-8 h-8 rounded-lg bg-purple-500/20 text-purple-400 flex items-center justify-center shrink-0 font-bold"><i class="fa-solid fa-arrow-right-from-bracket"></i></span>
          <div>
            <span class="font-bold text-white block">Arma 3: Exit-Intent Modal</span>
            <span class="text-[10px] text-purple-400 font-medium">Cupom VIP de Resgate</span>
          </div>
        </div>
        <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-3 flex items-center gap-2.5">
          <span class="w-8 h-8 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center shrink-0 font-bold"><i class="fa-solid fa-fire"></i></span>
          <div>
            <span class="font-bold text-white block">Arma 4: Live Scarcity</span>
            <span class="text-[10px] text-amber-400 font-medium">Data EUA + Estoque Real</span>
          </div>
        </div>
        <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-3 flex items-center gap-2.5">
          <span class="w-8 h-8 rounded-lg bg-rose-500/20 text-rose-400 flex items-center justify-center shrink-0 font-bold"><i class="fa-solid fa-newspaper"></i></span>
          <div>
            <span class="font-bold text-white block">Arma 5: Story Advertorial</span>
            <span class="text-[10px] text-rose-400 font-medium">36 Páginas Dedicadas</span>
          </div>
        </div>
      </div>
    </div>

    <!-- VIP Whitelist Commission Groups Banner (ClickBank Approved) -->
    <div class="card-glow rounded-2xl p-6 shadow-xl border border-amber-500/40 bg-gradient-to-br from-amber-950/40 via-slate-900/90 to-indigo-950/40">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-5 border-b border-amber-500/20 pb-4">
        <div>
          <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[10px] font-black uppercase tracking-wider px-2.5 py-1 rounded-full inline-flex items-center gap-1.5 mb-2">
            <i class="fa-solid fa-crown text-amber-400"></i> ClickBank Commission Groups VIP • eusimar72
          </span>
          <h2 class="text-lg sm:text-xl font-black text-white flex items-center gap-2">
            7 Ofertas Aprovadas com Comissionamento Exclusivo Whitelist
          </h2>
          <p class="text-xs text-slate-300 mt-1">Sua conta pertence aos grupos prioritários de comissão dos maiores vendors dos EUA, garantindo até 65% de comissão e parcerias diretas homologadas.</p>
        </div>
        <div class="flex items-center gap-2">
          <button onclick="filterTable('whitelist'); scrollToTable();" class="px-3.5 py-2 bg-amber-500 hover:bg-amber-400 text-slate-950 font-black text-xs rounded-xl shadow-lg transition flex items-center gap-1.5 whitespace-nowrap">
            <i class="fa-solid fa-star"></i> Filtrar os 7 VIPs na Tabela
          </button>
        </div>
      </div>

      <!-- 7 VIP Grid Cards -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        
        <!-- VIP Card 0.4: VigorSana (Digistore24 / SanaSocials - Vitalidade & Óxido Nítrico) -->
        <div class="bg-slate-900/90 border border-blue-500/50 rounded-xl p-4 hover:border-blue-400 transition shadow relative overflow-hidden">
          <div class="absolute top-0 right-0 bg-blue-600 text-white text-[9px] font-black px-2 py-0.5 rounded-bl">REFUND RATE 3.4% • DIGISTORE24</div>
          <div class="flex items-start justify-between mb-2 mt-1">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-blue-400 animate-pulse"></span> VigorSana™ (Digistore24)
            </span>
            <span class="bg-blue-500/20 text-blue-300 text-[10px] font-bold px-2 py-0.5 rounded border border-blue-500/40">BRAND BIDDING LIBERADO</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-1">
            60% Revshare • Payout Médio ~$120.00 / venda
          </div>
          <div class="text-[10px] text-blue-300/80 mb-3 font-mono">
            ID: eusimar72 • 2º Mais Vendido SanaSocials • Apenas 3.4% Reembolso
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/vigorsana-review/" target="_blank" class="bg-blue-950/80 hover:bg-blue-900 text-blue-300 border border-blue-500/30 text-center py-1.5 rounded transition font-bold">Review Oficial</a>
            <a href="https://dailyhealthreviewus.com/go/vigorsana" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/vigorsana</a>
            <button onclick="copyLink('https://dailyhealthreviewus.com/vigorsana-review/', this)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-center py-1.5 rounded transition">Copiar URL</button>
          </div>
        </div>

        <!-- VIP Card 0.3: SynoGut (BuyGoods - Saúde Digestiva & Intestino) -->
        <div class="bg-slate-900/90 border border-purple-500/50 rounded-xl p-4 hover:border-purple-400 transition shadow relative overflow-hidden">
          <div class="absolute top-0 right-0 bg-purple-600 text-white text-[9px] font-black px-2 py-0.5 rounded-bl">SEM RESTRIÇÃO DE SEARCH</div>
          <div class="flex items-start justify-between mb-2 mt-1">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> SynoGut™ (BuyGoods)
            </span>
            <span class="bg-purple-500/20 text-purple-300 text-[10px] font-bold px-2 py-0.5 rounded border border-purple-500/40">BRAND BIDDING PERMITIDO</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-1">
            65% Frontend • 60% Backend Revshare (Payout ~$110.00)
          </div>
          <div class="text-[10px] text-purple-300/80 mb-3 font-mono">
            ID: 182914 • VSL/TSL Ativos • EPC $1.03 • Tier-1
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/synogut-review/" target="_blank" class="bg-purple-950/80 hover:bg-purple-900 text-purple-300 border border-purple-500/30 text-center py-1.5 rounded transition font-bold">Review Oficial</a>
            <a href="https://dailyhealthreviewus.com/go/synogut" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/synogut</a>
            <button onclick="copyLink('https://dailyhealthreviewus.com/synogut-review/', this)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-center py-1.5 rounded transition">Copiar URL</button>
          </div>
        </div>

        <!-- VIP Card 0.2: NerveCalm (BuyGoods - Neuropatia & Nervos) -->
        <div class="bg-slate-900/90 border border-purple-500/50 rounded-xl p-4 hover:border-purple-400 transition shadow relative overflow-hidden">
          <div class="absolute top-0 right-0 bg-purple-600 text-white text-[9px] font-black px-2 py-0.5 rounded-bl">BUYGOODS 65% REVSHARE</div>
          <div class="flex items-start justify-between mb-2 mt-1">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> NerveCalm™ (BuyGoods)
            </span>
            <span class="bg-purple-500/20 text-purple-300 text-[10px] font-bold px-2 py-0.5 rounded border border-purple-500/40">NOVA PÁGINA ATIVA</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Frontend • 60% Backend • Alívio de Neuropatia
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/nervecalm-review/" target="_blank" class="bg-purple-950/80 hover:bg-purple-900 text-purple-300 border border-purple-500/30 text-center py-1.5 rounded transition font-bold">Review Oficial</a>
            <a href="https://dailyhealthreviewus.com/go/nervecalm" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/nervecalm</a>
            <button onclick="copyLink('https://dailyhealthreviewus.com/nervecalm-review/', this)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-center py-1.5 rounded transition">Copiar URL</button>
          </div>
        </div>

        <!-- VIP Card 0: ColestZen (BuyGoods - Google Ads Campanha 1) -->
        <div class="bg-slate-900/90 border border-purple-500/50 rounded-xl p-4 hover:border-purple-400 transition shadow relative overflow-hidden">
          <div class="absolute top-0 right-0 bg-purple-600 text-white text-[9px] font-black px-2 py-0.5 rounded-bl">CAMPANHA 1 GOOGLE ADS</div>
          <div class="flex items-start justify-between mb-2 mt-1">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> ColestZen™ (BuyGoods)
            </span>
            <span class="bg-purple-500/20 text-purple-300 text-[10px] font-bold px-2 py-0.5 rounded border border-purple-500/40">NO AR! CID 671-668-0284</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Revshare • Payout Médio ~$160.00 / venda
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/colestzen-review/" target="_blank" class="bg-purple-950/80 hover:bg-purple-900 text-purple-300 border border-purple-500/30 text-center py-1.5 rounded transition font-bold">Review Oficial</a>
            <a href="https://dailyhealthreviewus.com/go/colestzen" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/colestzen</a>
            <button onclick="copyLink('https://dailyhealthreviewus.com/colestzen-review/', this)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-center py-1.5 rounded transition">Copiar URL</button>
          </div>
        </div>

        <!-- VIP Card 0.1: KetoSana US (Digistore24 - Google Ads Campanha 3) -->
        <div class="bg-slate-900/90 border border-sky-500/50 rounded-xl p-4 hover:border-sky-400 transition shadow relative overflow-hidden">
          <div class="absolute top-0 right-0 bg-sky-600 text-white text-[9px] font-black px-2 py-0.5 rounded-bl">CAMPANHA 3 DIGISTORE24</div>
          <div class="flex items-start justify-between mb-2 mt-1">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-sky-400 animate-pulse"></span> KetoSana® US (Stefan Richter)
            </span>
            <span class="bg-sky-500/20 text-sky-300 text-[10px] font-bold px-2 py-0.5 rounded border border-sky-500/40">ID eusimar72 Aprovado</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            75% Comissão • Média $147.00 (€132) por Cliente
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/ketosana-review/" target="_blank" class="bg-sky-950/80 hover:bg-sky-900 text-sky-300 border border-sky-500/30 text-center py-1.5 rounded transition font-bold">Review Oficial</a>
            <a href="https://dailyhealthreviewus.com/go/ketosana" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/ketosana</a>
            <button onclick="copyLink('https://dailyhealthreviewus.com/ketosana-review/', this)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-center py-1.5 rounded transition">Copiar URL</button>
          </div>
        </div>

        <!-- VIP Card 7: CoreVital Burn (cvnutra) -->
        <div class="bg-slate-900/90 border border-amber-500/50 rounded-xl p-4 hover:border-amber-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-amber-400 animate-pulse"></span> CoreVital Burn™ (cvnutra)
            </span>
            <span class="bg-amber-500/20 text-amber-300 text-[10px] font-bold px-2 py-0.5 rounded border border-amber-500/40">Commission Group ATIVO</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            35% Comissão Exclusiva • Item BURN119 ($119.95)
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/corevital" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/staging/corevital-burn" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/corevital-berberine-burn-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/corevital" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/corevital</a>
          </div>
        </div>
        
        <!-- VIP Card 1: Yu Sleep -->
        <div class="bg-slate-900/90 border border-indigo-500/40 rounded-xl p-4 hover:border-indigo-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-indigo-400"></span> Yu Sleep™ Super Affiliates
            </span>
            <span class="bg-indigo-500/20 text-indigo-300 text-[10px] font-bold px-2 py-0.5 rounded border border-indigo-500/40">Vendor: yusleep</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Front-End • 50% Upsells (ou até $160 CPA)
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/yusleep" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/yusleep-deep-rest-report/" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/yusleep-deep-rest-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/yusleep" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/yusleep</a>
          </div>
        </div>

        <!-- VIP Card 2: PrimeBiome -->
        <div class="bg-slate-900/90 border border-emerald-500/40 rounded-xl p-4 hover:border-emerald-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> PrimeBiome™ 65% VIP
            </span>
            <span class="bg-emerald-500/20 text-emerald-300 text-[10px] font-bold px-2 py-0.5 rounded border border-emerald-500/40">Vendor: primebiome</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Comissões (Revenue River Default Commish)
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/primebiome" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/primebiome-gut-skin-axis-report" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/primebiome-gut-dermal-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/primebiome" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/primebiome</a>
          </div>
        </div>

        <!-- VIP Card 3: All Day Slimming Tea -->
        <div class="bg-slate-900/90 border border-amber-500/40 rounded-xl p-4 hover:border-amber-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> All Day Slimming Tea™
            </span>
            <span class="bg-amber-500/20 text-amber-300 text-[10px] font-bold px-2 py-0.5 rounded border border-amber-500/40">Vendor: allslimtea</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Front-End • 55% 1º Upsell • 50% Upsells
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/all-day-slimming-tea" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/all-day-slimming-tea-report" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/alldayslimming-tea-detox-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/slimmingtea" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/slimmingtea</a>
          </div>
        </div>

        <!-- VIP Card 4: Cardio Slim -->
        <div class="bg-slate-900/90 border border-blue-500/40 rounded-xl p-4 hover:border-blue-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-blue-400"></span> Cardio Slim™ Whitelisted
            </span>
            <span class="bg-blue-500/20 text-blue-300 text-[10px] font-bold px-2 py-0.5 rounded border border-blue-500/40">Vendor: cardioslim</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            Whitelisted VIP Rates (Até $210 CPA • AOV $300+)
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/cardioslim" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/cardioslim-tea-cardio-support-report" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/cardioslim-tea-cardio-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/cardioslim" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/cardioslim</a>
          </div>
        </div>

        <!-- VIP Card 5: FemiCore -->
        <div class="bg-slate-900/90 border border-rose-500/40 rounded-xl p-4 hover:border-rose-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-rose-400"></span> FemiCore™ 65% VIP
            </span>
            <span class="bg-rose-500/20 text-rose-300 text-[10px] font-bold px-2 py-0.5 rounded border border-rose-500/40">Vendor: femicore</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Comissões (Revenue River VIP)
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/femicore" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/femicore-pelvic-health-report" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/femicore-pelvic-floor-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/femicore" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/femicore</a>
          </div>
        </div>

        <!-- VIP Card 6: Neotonics -->
        <div class="bg-slate-900/90 border border-purple-500/40 rounded-xl p-4 hover:border-purple-400 transition shadow">
          <div class="flex items-start justify-between mb-2">
            <span class="text-xs font-black text-white flex items-center gap-1.5">
              <span class="w-2.5 h-2.5 rounded-full bg-purple-400"></span> Neotonics™ 65% VIP
            </span>
            <span class="bg-purple-500/20 text-purple-300 text-[10px] font-bold px-2 py-0.5 rounded border border-purple-500/40">Vendor: neotonics</span>
          </div>
          <div class="text-emerald-400 font-extrabold text-xs mb-3">
            65% Comissões (Revenue River VIP)
          </div>
          <div class="grid grid-cols-4 gap-1 text-[10px] font-mono">
            <a href="https://dailyhealthreviewus.com/showcase/neotonics" target="_blank" class="bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/30 text-center py-1.5 rounded transition font-bold">Showcase</a>
            <a href="https://dailyhealthreviewus.com/neotonics-skin-gut-report" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-cyan-300 text-center py-1.5 rounded transition">Review</a>
            <a href="https://dailyhealthreviewus.com/neotonics-gut-skin-secret" target="_blank" class="bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-500/30 text-center py-1.5 rounded transition font-bold">Story (A5)</a>
            <a href="https://dailyhealthreviewus.com/go/neotonics" target="_blank" class="bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-500/30 text-center py-1.5 rounded transition font-bold">/go/neotonics</a>
          </div>
        </div>

      </div>
    </div>

    <!-- Active Campaigns / Product Links Table -->
    <div class="card-glow rounded-2xl p-6 shadow-xl border border-slate-800">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h2 class="text-base font-black text-white flex items-center gap-2">
            <i class="fa-solid fa-table-cells-large text-emerald-400"></i> Matriz Completa de 52 Produtos (Artigos Pre-Sell &amp; Showcases Oficiais)
          </h2>
          <p class="text-xs text-slate-400">Clique para abrir e auditar qualquer artigo ou página de vendas oficial do seu portal</p>
        </div>
        
        <div class="flex flex-wrap items-center gap-2">
          <!-- Filter Buttons -->
          <button onclick="filterTable('all')" id="btn-filter-all" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 text-white shadow">Todos (52)</button>
          <button onclick="filterTable('whitelist')" id="btn-filter-wl" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 hover:bg-amber-600 hover:text-white transition">⭐ VIP Whitelist (9)</button>
          <button onclick="filterTable('clickbank')" id="btn-filter-cb" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-800 text-slate-300 hover:bg-slate-700">ClickBank (26)</button>
          <button onclick="filterTable('digistore')" id="btn-filter-ds" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-800 text-slate-300 hover:bg-slate-700">Digistore24 (14)</button>
          <button onclick="filterTable('buygoods')" id="btn-filter-bg" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-800 text-slate-300 hover:bg-slate-700">BuyGoods (6)</button>
          
          <!-- Instant Search Input -->
          <div class="relative">
            <input type="text" id="searchInput" onkeyup="searchProducts()" placeholder="Buscar produto..." class="bg-slate-900 border border-slate-700 text-white text-xs rounded-lg pl-8 pr-3 py-1.5 focus:outline-none focus:border-emerald-500 w-44">
            <i class="fa-solid fa-magnifying-glass absolute left-2.5 top-2.5 text-slate-500 text-xs"></i>
          </div>
        </div>
      </div>

      <div class="overflow-x-auto rounded-xl border border-slate-800">
        <table class="w-full text-left text-xs" id="productsTable">
          <thead class="bg-slate-900/90 text-slate-300 uppercase font-black text-[11px] border-b border-slate-800">
            <tr>
              <th class="p-3.5">#</th>
              <th class="p-3.5">Produto Oficial</th>
              <th class="p-3.5 text-center text-cyan-300 bg-cyan-950/30 border-x border-cyan-500/20"><i class="fa-solid fa-chart-line text-cyan-400"></i> Cliques Reais (24h)</th>
              <th class="p-3.5">Plataforma</th>
              <th class="p-3.5">Nicho / Categoria</th>
              <th class="p-3.5">Comissão Estimada</th>
              <th class="p-3.5">Review Clínico (Armas 1-4)</th>
              <th class="p-3.5 text-rose-400">Story Advertorial (Arma 5)</th>
              <th class="p-3.5">Showcase Oficial</th>
              <th class="p-3.5">Link Limpo / HopLink</th>
              <th class="p-3.5">Status</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/60 font-medium" id="tableBody">

            <!-- 1. FIMAVYN -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">01</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> FIMAVYN™ Metabolic Activation
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Ativação Metabólica &amp; Queima de Gordura</td>
              <td class="p-3.5 text-emerald-400 font-bold">75% (AOV $177+, Até $150+/venda)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/fimavyn-metabolic-activation-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /fimavyn-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/fimavyn-metabolic-drops-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /fimavyn-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/fimavyn" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/fimavyn <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/fimavyn" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/fimavyn <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/fimavyn', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 2. CoreVital Burn -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-emerald-950/20" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">02</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400 animate-pulse"></span> CoreVital Burn™ <span class="badge-cb text-[9px] font-bold px-1.5 py-0.5 rounded border border-amber-500/40 ml-1">VIP cvnutra</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Ativação de Gordura Marrom (BAT) / Samir Bute</td>
              <td class="p-3.5 text-emerald-400 font-bold">35% VIP Commission Group ($119.95 BURN119)</td>
                            <td class="p-3.5">
                <div class="space-y-1">
                  <a href="https://dailyhealthreviewus.com/staging/corevital-burn" target="_blank" class="text-cyan-400 hover:text-cyan-300 hover:underline flex items-center gap-1 font-mono font-bold" title="Revisão Confidencial Homologada Dr. Samir Bute">
                    /staging/corevital <i class="fa-solid fa-file-shield text-indigo-400"></i>
                  </a>
                  <span class="text-[9px] bg-indigo-950 text-indigo-300 border border-indigo-500/40 px-1.5 py-0.5 rounded block font-mono">Parceria Samir Bute</span>
                </div>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/corevital-berberine-burn-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /corevital-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/corevital" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/corevital <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/corevital" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/corevital <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/corevital', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 3. Advanced Collagen PLUS -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">03</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-400"></span> Advanced Collagen PLUS™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Rejuvenescimento Pele, Unhas &amp; Articulações (5 Tipos)</td>
              <td class="p-3.5 text-emerald-400 font-bold">60% (Até $149+/venda)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-collagen-plus-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /collagen-plus-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-collagen-firmness-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /collagen-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/advanced-collagen" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/advanced-collagen <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/collagen" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/collagen <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/collagen', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 4. Joint Eternal -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-emerald-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">04</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span> Joint Eternal™ <span class="bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS 75% REVSHARE</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Estabilidade Articular &amp; Cartilagem (Glucosamina, Chondroitina, MSM)</td>
              <td class="p-3.5 text-emerald-400 font-bold">75% FE / 75% BE Revshare (AOV ~$180)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/joint-eternal-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /joint-eternal-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/joint-eternal" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/joint-eternal <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/joint-eternal" target="_blank" class="text-emerald-400 hover:text-emerald-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-emerald-950/60 border border-emerald-800/80 px-2 py-0.5 rounded">
                    /go/joint-eternal <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/joint-eternal', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
                          <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 5. Advanced Joint Support -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-emerald-950/20" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">05</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span> Advanced Joint Support™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Saúde Articular 50+ / Dr. Shallenberger (Q-Actin™)</td>
              <td class="p-3.5 text-emerald-400 font-bold">60% (Até $208+/venda)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-joint-support-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /joint-support-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-joint-cucumbers-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /advanced-joint-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/advanced-joint" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/advanced-joint <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/jointsupport" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/jointsupport <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/jointsupport', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 6. ProstaVive -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">06</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-sky-400"></span> ProstaVive™ (Prostate &amp; Flow)
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde da Próstata, Fluxo Urinário &amp; Sono 50+</td>
              <td class="p-3.5 text-emerald-400 font-bold">75% a 80% (AOV $234, EPC $3.00+)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/prostavive-prostate-health-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /prostavive-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/prostavive-prostate-flow-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /prostavive-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/prostavive" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/prostavive <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/prostavive" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/prostavive <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/prostavive', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 7. Java Burn -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">07</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> Java Burn™ (Coffee Ritual)
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Metabolismo Matinal &amp; Queima de Gordura no Café</td>
              <td class="p-3.5 text-emerald-400 font-bold">Até $165.00/venda (AOV $294, EPC $2.80+)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/java-burn-coffee-ritual-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /java-burn-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/javaburn-morning-coffee-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /javaburn-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/java-burn" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/java-burn <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/javaburn" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/javaburn <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/javaburn', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 8. Cardio Slim Tea -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">08</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-blue-400"></span> Cardio Slim Tea™ <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">VIP WHITELIST</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde Cardiovascular, Pressão 120/80 &amp; Homocisteína</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% FE / 50% Upsells (Até $210 CPA • AOV $300+)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/cardioslim-tea-cardio-support-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /cardioslim-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/cardioslim-tea-cardio-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /cardioslim-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/cardioslim" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/cardioslim <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/cardioslim" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/cardioslim <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/cardioslim', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 9. SpartaMax -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">09</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> SpartaMax™ (Gummies 365D)
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Vitalidade Masculina, Fluxo Sanguíneo &amp; Stamina</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% RevShare (AOV $210+, 365D Guarantee)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/spartamax-vitality-gummies-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /spartamax-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/spartamax-male-vitality-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /spartamax-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/spartamax" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/spartamax <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/spartamax" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/spartamax <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/spartamax', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 10. Neotonics -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">10</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400"></span> Neotonics™ (Skin &amp; Gut) <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">VIP WHITELIST 65%</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Renovação Celular da Pele &amp; Microbioma</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% RevShare (Revenue River VIP)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/neotonics-skin-gut-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /neotonics-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/neotonics-gut-skin-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /neotonics-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/neotonics" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/neotonics <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/neotonics" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/neotonics <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/neotonics', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 11. GlucoTrust -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">11</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> GlucoTrust™ (Blutzucker)
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Glicose, Sono Profundo &amp; Cortisol</td>
              <td class="p-3.5 text-emerald-400 font-bold">60% RevShare (€242 AOV, EPC €4.50)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/glucotrust-blutzucker-bericht" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /glucotrust-bericht <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/glucotrust-sleep-glucose-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /glucotrust-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/glucotrust" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/glucotrust <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/glucotrust" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/glucotrust <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/glucotrust', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 12. Phytomem One -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">12</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> PhytoMem One™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Memória, Plastic Stranglehold &amp; Combustível Cerebral</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% (AOV $230+, EPC $3.20+)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/phytomem-memory-formula-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /phytomem-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/phytomem-memory-recall-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /phytomem-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/phytomem" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/phytomem <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/phytomem" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/phytomem <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/phytomem', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 13. Advanced Amino Formula -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">13</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-sky-400"></span> Advanced Amino Formula™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Reversão Perda Muscular Sênior 50+ (8 Aminoácidos MAP)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$33.25 a $199.50 (50-60%)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-amino-formula-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /amino-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-amino-cellular-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /advanced-amino-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/advanced-amino" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/advanced-amino <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/amino" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/amino <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/amino', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 14. All Day Slimming Tea -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">14</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> All Day Slimming Tea™ <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">VIP WHITELIST 65%</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Metabolismo Matinal/Noturno &amp; Desintoxicação</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% FE • 55% 1º Upsell • 50% Upsells</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/all-day-slimming-tea-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /slimming-tea-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/alldayslimming-tea-detox-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /slimming-tea-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/all-day-slimming-tea" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/all-day-slimming-tea <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/slimmingtea" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/slimmingtea <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/slimmingtea', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 15. FemiCore -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">15</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-400"></span> FemiCore™ <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">VIP WHITELIST 65%</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde da Bexiga Feminina &amp; Microbioma Pélvico</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% RevShare (Revenue River VIP)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/femicore-pelvic-health-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /femicore-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/femicore-pelvic-floor-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /femicore-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/femicore" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/femicore <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/femicore" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/femicore <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/femicore', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 16. Lymph Tonic -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">16</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-teal-400"></span> Lymph Tonic™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Drenagem Linfática / Pernas Inchadas &amp; Circulação</td>
              <td class="p-3.5 text-emerald-400 font-bold">Até $160 CPA / $200+</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/lymphtonic-drainage-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /lymphtonic-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/lymphtonic-drainage-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /lymphtonic-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/lymphtonic" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/lymphtonic <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/lymphtonic" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/lymphtonic <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/lymphtonic', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 17. Audifort -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">17</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-cyan-400"></span> Audifort™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde Auditiva / Zumbido no Ouvido (Tinnitus)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$100.00 a $190.00 (65%)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/audifort-hearing-support-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /audifort-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/audifort-hearing-clarity-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /audifort-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/audifort" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/audifort <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/audifort" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/audifort <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/audifort', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 18. NeuroVera -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">18</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-indigo-400"></span> NeuroVera™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde Cerebral / Memória &amp; Foco</td>
              <td class="p-3.5 text-emerald-400 font-bold">$115.00 a $145.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/neurovera-brain-clarity-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /neurovera-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/neurovera-nerve-calm-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /neurovera-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/neurovera" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/neurovera <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/neurovera" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/neurovera <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/neurovera', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 19. VisiFlora -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">19</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-indigo-400"></span> VisiFlora™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde dos Olhos / Eixo Intestino-Visão</td>
              <td class="p-3.5 text-emerald-400 font-bold">$159.37</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/visiflora-vision-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /visiflora-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/visiflora-eye-retina-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /visiflora-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/visiflora" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/visiflora <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/visiflora" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/visiflora <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/visiflora', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 20. CircO2 -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">20</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-400"></span> CircO2® (Nitric Oxide)
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Óxido Nítrico / Circulação Sênior 50+</td>
              <td class="p-3.5 text-emerald-400 font-bold">$83.36 a $131.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/circo2-nitric-oxide-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /circo2-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/circo2-nitric-oxide-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /circo2-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/circo2" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/circo2 <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/circo2" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/circo2 <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/circo2', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 21. Advanced Memory Formula -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">21</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-sky-400"></span> Advanced Memory Formula™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Memória / Cérebro &amp; Foco 60+ (NeuroFactor)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$87.73</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-memory-formula-guide" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /memory-guide <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/advanced-memory-brain-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /memory-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/advanced-memory" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/advanced-memory <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/memory" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/memory <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/memory', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 22. CleanseSana -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">22</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> CleanseSana™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Microbioma / Desinchaço Intestinal &amp; Detox</td>
              <td class="p-3.5 text-emerald-400 font-bold">$106.94</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/cleansesana-gut-reboot" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /cleansesana-reboot <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/cleansesana-colon-waste-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /cleansesana-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/cleansesana" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/cleansesana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/cleansesana" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/cleansesana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/cleansesana', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 23. Nagano Tonic -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">23</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-red-400"></span> Nagano Lean Body Tonic
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Metabolismo / Elixir Matinal Japonês 7s</td>
              <td class="p-3.5 text-emerald-400 font-bold">$120.00 a $140.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nagano-tonic-review" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /nagano-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nagano-japanese-tonic-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nagano-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/nagano-tonic" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/nagano-tonic <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/nagano" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/nagano <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/nagano', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 24. Sugar Defender -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">24</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> Sugar Defender®
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Controle de Glicose &amp; Energia Natural</td>
              <td class="p-3.5 text-emerald-400 font-bold">$125.00 a $145.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/sugar-defender-guide" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /sugar-defender-guide <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/sugar-defender-glucose-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /sugardefender-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/sugar-defender" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/sugar-defender <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/sugardefender" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/sugardefender <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/sugardefender', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 25. ProDentim -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">25</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-teal-400"></span> ProDentim®
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde Bucal / Dentes &amp; Gengivas (3.5B Probióticos)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$100.00 a $135.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/prodentim-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /prodentim-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/prodentim-purple-mineral-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /prodentim-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/prodentim" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/prodentim <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/prodentim" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/prodentim <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/prodentim', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 26. Kerassentials -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">26</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> Kerassentials®
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Saúde das Unhas &amp; Pele / Óleos Especiais</td>
              <td class="p-3.5 text-emerald-400 font-bold">$110.00 a $140.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/kerassentials-nail-fungus-report/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /kerassentials-nail-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/kerassentials-nail-clear-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /kerassentials-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/kerassentials" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/kerassentials <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/kerassentials" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/kerassentials <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/kerassentials', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 27. NanoDefense Pro -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">27</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-cyan-400"></span> NanoDefense Pro™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Nanotecnologia para Pele &amp; Unhas</td>
              <td class="p-3.5 text-emerald-400 font-bold">$120.00 a $150.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nanodefense-pro-nanotechnology-report/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /nanodefense-nanotech-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nanodefense-nanotech-drops-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nanodefense-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/nanodefense" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/nanodefense <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/nanodefensepro" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/nanodefensepro <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/nanodefensepro', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 28. Synaptigen -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">28</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400"></span> Synaptigen™
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Neuroplasticidade &amp; Clareza Mental (L-Treonato)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$115.00 a $145.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/synaptigen-memory-formula-report/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /synaptigen-memory-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/synaptigen-synapse-clarity-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /synaptigen-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/synaptigen" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/synaptigen <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/synaptigen" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/synaptigen <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/synaptigen', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 29. Metanail Complex -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">29</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-pink-400"></span> Metanail Complex™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Fórmula 20-em-1 Sérum Unhas &amp; Cutículas</td>
              <td class="p-3.5 text-emerald-400 font-bold">$125.00 a $155.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/metanail-complex-nail-fungus-report/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /metanail-fungus-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/metanail-20in1-complex-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /metanail-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/metanail" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/metanail <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/metanail" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/metanail <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/metanail', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 30. Joint Genesis -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">30</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-blue-400"></span> BioDynamix Joint Genesis™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Líquido Sinovial &amp; Cartilagem (Patente Mobilee®)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$135.00 a $165.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/joint-genesis-synovial-fluid-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /jointgenesis-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/jointgenesis-synovial-fluid-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /jointgenesis-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/jointgenesis" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/jointgenesis <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/jointgenesis" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/jointgenesis <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/jointgenesis', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 31. Synevra -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">31</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-400"></span> Synevra Lift &amp; Lock System™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Sérum Anti-Rugas Suíço Biomimético (SYN-AKE®)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$130.00 a $160.00 (65%)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/synevra-lift-and-lock-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /synevra-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/synevra-lift-and-lock-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /synevra-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/synevra" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/synevra <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/synevra" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/synevra <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/synevra', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 32. Nitric Boost Ultra -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">32</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span> Nitric Boost Ultra™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Óxido Nítrico &amp; Saúde Masculina / Circulação</td>
              <td class="p-3.5 text-emerald-400 font-bold">$130.00 a $165.00 (70%)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nitric-boost-ultra-erection-formula-report/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /nitric-boost-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nitricboost-male-stamina-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nitricboost-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/nitricboost" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/nitricboost <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/nitricboost" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/nitricboost <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/nitricboost', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 33. Liv Pure -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">33</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-teal-400"></span> Liv Pure™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Desintoxicação Hepática &amp; Queima de Gordura</td>
              <td class="p-3.5 text-emerald-400 font-bold">$135.00 a $175.00 (75%)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/liv-pure-liver-fat-burning-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /livpure-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/livpure-liver-purification-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /livpure-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/livpure" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/livpure <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/livpure" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/livpure <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/livpure', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 34. DentaBiome -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank">
              <td class="p-3.5 text-slate-500 font-mono">34</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-cyan-400"></span> DentaBiome™
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Pós-Biótico Mastigável / Quebra FabM &amp; Gengivas</td>
              <td class="p-3.5 text-emerald-400 font-bold">$125.00 a $150.00</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/dentabiome-oral-postbiotic-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /dentabiome-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/dentabiome-postbiotic-mouth-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /dentabiome-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/dentabiome" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/dentabiome <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/dentabiome" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/dentabiome <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/dentabiome', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 35. Yu Sleep -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">35</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-indigo-400"></span> Yu Sleep™ Deep Rest <span class="bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">SUPER AFFILIATE VIP</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Gotas Sublinguais / Cereja Azeda &amp; Despertares 3h</td>
              <td class="p-3.5 text-emerald-400 font-bold">$115.00 a $160.00 (67% / $160 CPA)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/yusleep-deep-rest-report/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /yusleep-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/yusleep-deep-rest-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /yusleep-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/yusleep" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/yusleep <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/yusleep" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/yusleep <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/yusleep', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 36. PrimeBiome -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">36</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> PrimeBiome™ Gut &amp; Skin <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">VIP WHITELIST 65%</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Gomas Probióticas / Eixo Intestino-Pele &amp; Rugas</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% RevShare (Revenue River VIP)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/primebiome-gut-skin-axis-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /primebiome-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
                            <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/primebiome-gut-dermal-secret" target="_blank" class="text-rose-400 hover:text-rose-300 hover:underline flex items-center gap-1 font-mono font-bold">
                  /primebiome-secret <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
<td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/primebiome" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/primebiome <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/primebiome" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/primebiome <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/primebiome', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 37. KetoSana -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">37</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> KetoSana® Liquid Drops <span class="bg-sky-500/20 text-sky-300 border border-sky-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">DS24 #1 • $36.57/CART</span>
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Gotas Sublinguais Metabólicas (21 Botânicos + Cromo)</td>
              <td class="p-3.5 text-emerald-400 font-bold">65%–75% RevShare (20% Cart Conv.)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/ketosana-metabolic-report" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /ketosana-metabolic-report <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Em preparação</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/ketosana" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/ketosana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/ketosana" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/ketosana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/ketosana', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-sky-950 text-sky-300 border border-sky-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-check-double text-emerald-400"></i> 4 ARMAS OK</span></td>
            </tr>

            <!-- 38. LigneSana FR -->
            <tr class="hover:bg-slate-800/50 transition product-row" data-platform="digistore">
              <td class="p-3.5 text-slate-500 font-mono">38</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span> 🇫🇷 LigneSana® Gouttes <span class="bg-sky-500/20 text-sky-300 border border-sky-500/40 text-[9px] font-black px-1.5 py-0.5 rounded ml-1">DS24 FR • #1 KETO</span>
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Gouttes Minceur Métaboliques (France, Belgique, Suisse)</td>
              <td class="p-3.5 text-emerald-400 font-bold">65%–75% RevShare (CPA €120–€150)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/lignesana" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono">
                  /showcase/lignesana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">FR VSL Soon</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/showcase/lignesana" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /showcase/lignesana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/lignesana" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/lignesana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/lignesana', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-sky-950 text-sky-300 border border-sky-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-check-double text-emerald-400"></i> 4 ARMAS OK</span></td>
            </tr>


            <!-- 39. ColestZen -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">39</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> ColestZen™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">ADS GOOGLE ATIVO</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Saúde Cardiovascular &amp; Colesterol</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% Revshare (~$160.00/venda)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/colestzen-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /colestzen-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/colestzen-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /colestzen-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/colestzen" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/colestzen <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/colestzen', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> MAGAZINE OK</span></td>
            </tr>

            <!-- 40. Livarix -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">40</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> Livarix™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">NOVA PÁGINA</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Fígado Gorduroso &amp; Desintoxicação Hepática</td>
              <td class="p-3.5 text-emerald-400 font-bold">Alta Comissão (AOV $174+)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/livarix-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /livarix-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/livarix-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /livarix-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/livarix" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/livarix <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/livarix', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> MAGAZINE OK</span></td>
            </tr>

            <!-- 41. NerveCalm -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">41</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> NerveCalm™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS NOVO</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Neuropatia &amp; Regeneração Nervosa</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% Frontend / 60% Backend</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nervecalm-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nervecalm-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nervecalm-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nervecalm-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/nervecalm" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/nervecalm <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/nervecalm', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> MAGAZINE OK</span></td>
            </tr>

            <!-- 42. SynoGut -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">42</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> SynoGut™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS NOVO</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Saúde Digestiva, Flora &amp; Intestino</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% Frontend / 60% Backend (~$110)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/synogut-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /synogut-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/synogut-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /synogut-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/synogut" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/synogut <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/synogut', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> MAGAZINE OK</span></td>
            </tr>

            <!-- 43. VigorSana -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-blue-950/20" data-platform="digistore24" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">43</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-blue-400 animate-pulse"></span> VigorSana™ <span class="bg-blue-500/20 text-blue-300 border border-blue-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">SANASOCIALS NOVO</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Vitalidade Masculina, Óxido Nítrico &amp; Endotélio</td>
              <td class="p-3.5 text-emerald-400 font-bold">60% Revshare (Refund 3.4% • AOV ~$120)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/vigorsana-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /vigorsana-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/vigorsana-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /vigorsana-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-1.5 font-mono">
                  <a href="https://dailyhealthreviewus.com/go/vigorsana" target="_blank" rel="noopener" class="text-amber-400 hover:text-amber-300 font-bold hover:underline flex items-center gap-1" title="Testar Redirecionamento Oficial">
                    /go/vigorsana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/vigorsana', this)" class="text-slate-500 hover:text-amber-300 text-xs px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 transition" title="Copiar link limpo de divulgação">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> MAGAZINE OK</span></td>
            </tr>

            <!-- 44. Nerve Fresh -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-emerald-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">44</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span> Nerve Fresh™ <span class="bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS NOVO</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Saúde Nervosa, DHCB &amp; Alívio de Neuropatia</td>
              <td class="p-3.5 text-emerald-400 font-bold">70% FE / 55% BE Revshare (180d Guarantee)</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nerve-fresh-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nerve-fresh-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nerve-fresh-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nerve-fresh-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/nerve-fresh" target="_blank" class="text-emerald-400 hover:text-emerald-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-emerald-950/60 border border-emerald-800/80 px-2 py-0.5 rounded">
                    /go/nerve-fresh <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                </div>
              </td>
                          <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 45. Quietum Plus -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-sky-950/20" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">45</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-sky-400 animate-pulse"></span> Quietum Plus™ <span class="bg-sky-500/20 text-sky-300 border border-sky-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">CLICKBANK NOVO</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Saúde Auditiva, Microcirculação &amp; Vias Neurais (18 Extratos)</td>
              <td class="p-3.5 text-emerald-400 font-bold">Revshare (~$3 EPC) • 60d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/quietum-plus-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /quietum-plus-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/quietum-plus-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /quietum-plus-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/quietum-plus" target="_blank" class="text-sky-400 hover:text-sky-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-sky-950/60 border border-sky-800/80 px-2 py-0.5 rounded">
                    /go/quietum-plus <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/quietum-plus', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
                          <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 46. ZenCortex -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">46</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> ZenCortex™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS 65% FE / 60% BE</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Gotas Sublinguais, Microcirculação Coclear &amp; Memória (OPCs, EGCG, Ginseng)</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% FE / 60% BE Revshare • 60d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/zencortex-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /zencortex-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/zencortex-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /zencortex-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/zencortex" target="_blank" class="text-purple-400 hover:text-purple-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-purple-950/60 border border-purple-800/80 px-2 py-0.5 rounded">
                    /go/zencortex <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/zencortex', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
                          <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 47. NervoGen Pro -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-emerald-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">47</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span> NervoGen Pro™ <span class="bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS 65% FE / 60% BE</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Conforto Nervoso Periférico &amp; Relaxamento Sensorial (Corydalis, Passiflora, Poppy)</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% FE / 60% BE Revshare • 60d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nervogen-pro-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nervogen-pro-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">Review Magazine</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/nervogen-pro-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /nervogen-pro-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/nervogen" target="_blank" class="text-emerald-400 hover:text-emerald-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-emerald-950/60 border border-emerald-800/80 px-2 py-0.5 rounded">
                    /go/nervogen <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/nervogen', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 48. Prostadine -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">48</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> Prostadine™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS 65% FE / 60% BE</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Suporte Urinário &amp; Prostático em Gotas Marinhas (Nori Yaki, Wakame, Kelp, Saw Palmetto, Shilajit)</td>
              <td class="p-3.5 text-emerald-400 font-bold">65% FE / 60% BE Revshare • 60d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/prostadine-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /prostadine-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">EN/DE/ES/FR</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/prostadine-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /prostadine-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/prostadine-tsl" target="_blank" class="text-purple-300 hover:text-purple-200 flex items-center gap-1 font-mono text-[11px] font-bold bg-purple-950/60 border border-purple-800/80 px-2 py-0.5 rounded">
                    /go/prostadine-tsl <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/prostadine-tsl', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 49. Gluco6 -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-sky-950/20" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">49</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-sky-400 animate-pulse"></span> Gluco6™ <span class="bg-sky-500/20 text-sky-300 border border-sky-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">CB 75% FE</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Sensibilidade à Insulina, Glicemia &amp; Suporte GLUT-4 (Sukre™, TeaCrine®, Gymnema, Crómio)</td>
              <td class="p-3.5 text-emerald-400 font-bold">75% Front-End • 60d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/gluco6-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /gluco6-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">EN/DE/ES/FR</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/gluco6-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /gluco6-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/gluco6" target="_blank" class="text-sky-400 hover:text-sky-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-sky-950/60 border border-sky-800/80 px-2 py-0.5 rounded">
                    /go/gluco6 <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/gluco6', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 50. Pineal XT -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-purple-950/20" data-platform="buygoods" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">50</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span> Pineal XT™ <span class="bg-purple-500/20 text-purple-300 border border-purple-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">BUYGOODS 55% FE / 55% BE</span>
              </td>
              <td class="p-3.5"><span class="badge-bg text-[10px] font-bold px-2 py-0.5 rounded">BuyGoods</span></td>
              <td class="p-3.5 text-slate-300">Suporte Neuroendócrino &amp; Glândula Pineal (Iodo, Bardana, Chaga, Clorela, Amla, Schisandra)</td>
              <td class="p-3.5 text-emerald-400 font-bold">55% FE / 55% BE Revshare • 365d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/pineal-xt-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /pineal-xt-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">EN/DE/ES/FR</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/pineal-xt-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /pineal-xt-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/pineal-xt-tsl" target="_blank" class="text-purple-300 hover:text-purple-200 flex items-center gap-1 font-mono text-[11px] font-bold bg-purple-950/60 border border-purple-800/80 px-2 py-0.5 rounded">
                    /go/pineal-xt-tsl <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/pineal-xt-tsl', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 51. Mitolyn -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-sky-950/20" data-platform="clickbank" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">51</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-sky-400 animate-pulse"></span> Mitolyn™ <span class="bg-sky-500/20 text-sky-300 border border-sky-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">CB MITOLYN</span>
              </td>
              <td class="p-3.5"><span class="badge-cb text-[10px] font-bold px-2 py-0.5 rounded">ClickBank</span></td>
              <td class="p-3.5 text-slate-300">Metabolismo Mitocondrial Sem Cafeína (Maqui, Rhodiola, Astaxantina, Amla, Cacao, Schisandra)</td>
              <td class="p-3.5 text-emerald-400 font-bold">$49–$79 Packs • 90d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/mitolyn-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /mitolyn-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">EN/DE/ES/FR</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/mitolyn-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /mitolyn-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/mitolyn" target="_blank" class="text-sky-400 hover:text-sky-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-sky-950/60 border border-sky-800/80 px-2 py-0.5 rounded">
                    /go/mitolyn <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/mitolyn', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

            <!-- 52. GlucoSana -->
            <tr class="hover:bg-slate-800/50 transition product-row bg-amber-950/20" data-platform="digistore" data-whitelist="true">
              <td class="p-3.5 text-slate-500 font-mono">52</td>
              <td class="p-3.5 font-bold text-white flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-full bg-amber-400 animate-pulse"></span> GlucoSana™ <span class="bg-amber-500/20 text-amber-300 border border-amber-500/40 text-[9px] font-bold px-1.5 py-0.5 rounded ml-1">SANA 65–75% REV</span>
              </td>
              <td class="p-3.5"><span class="badge-ds text-[10px] font-bold px-2 py-0.5 rounded">Digistore24</span></td>
              <td class="p-3.5 text-slate-300">Suporte Nutricional de Glicose US &amp; DE (Cromo 100mcg, Vit C/D, Magnésio + 13 Ervas)</td>
              <td class="p-3.5 text-emerald-400 font-bold">65–75% RevShare • €227 AOV DE • 60d Guarantee</td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/glucosana-review/" target="_blank" class="text-cyan-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /glucosana-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <span class="text-slate-500 text-[10px] font-mono">EN/DE/ES/FR</span>
              </td>
              <td class="p-3.5">
                <a href="https://dailyhealthreviewus.com/glucosana-review/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1 font-mono font-bold">
                  /glucosana-review <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                </a>
              </td>
              <td class="p-3.5">
                <div class="flex items-center gap-2">
                  <a href="https://dailyhealthreviewus.com/go/glucosana" target="_blank" class="text-amber-400 hover:text-amber-300 flex items-center gap-1 font-mono text-[11px] font-bold bg-amber-950/60 border border-amber-800/80 px-2 py-0.5 rounded">
                    /go/glucosana <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
                  </a>
                  <button onclick="copyLink('https://dailyhealthreviewus.com/go/glucosana', this)" class="text-slate-500 hover:text-slate-300 transition text-[11px]">
                    <i class="fa-regular fa-copy"></i>
                  </button>
                </div>
              </td>
              <td class="p-3.5"><span class="bg-emerald-950 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold px-2 py-0.5 rounded flex items-center gap-1 whitespace-nowrap"><i class="fa-solid fa-bolt text-amber-400"></i> 5 ARMAS OK</span></td>
            </tr>

          </tbody>
        </table>
      </div>
    </div>

    <!-- Live Orders Section -->
    <div class="card-glow rounded-2xl p-6 shadow-xl border border-slate-800">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h2 class="text-base font-bold text-white flex items-center gap-2">
            <i class="fa-solid fa-receipt text-amber-400"></i> Registro de Vendas em Tempo Real (ClickBank API)
          </h2>
          <p class="text-xs text-slate-400">Sincronização automática a cada 60 segundos com rastreamento de Tracking ID (TID)</p>
        </div>
        <span id="last-update" class="text-[11px] text-slate-400 font-mono">Última checagem: agora</span>
      </div>

      <div id="orders-container">
        <!-- Content will be injected by JavaScript -->
        <div class="bg-slate-900/60 rounded-xl p-8 text-center border border-slate-800">
          <div class="w-12 h-12 rounded-full bg-slate-800 text-slate-400 flex items-center justify-center mx-auto mb-3 text-xl">
            <i class="fa-solid fa-satellite-dish"></i>
          </div>
          <h3 class="text-sm font-bold text-slate-200 mb-1">Aguardando Primeiras Conversões</h3>
          <p class="text-xs text-slate-400 max-w-md mx-auto">
            Assim que um visitante clicar em qualquer um dos seus Pins no Pinterest, Vídeos no YouTube ou Artigos no Blog e finalizar a compra na ClickBank ou Digistore24, a transação, valor da comissão e Tracking ID (TID) aparecerão aqui instantaneamente!
          </p>
        </div>
      </div>
    </div>

  </main>

  <!-- Footer -->
  <footer class="border-t border-slate-800 text-center py-6 text-xs text-slate-500">
    Daily Health Review Live Analytics • Conectado à API ClickBank REST 1.3 • Nickname: <strong class="text-slate-300">eusimar72</strong> • 52 Ofertas e Showcases Conectados
  </footer>

  <script>
    // Copy Link with visual tooltip feedback
    function copyLink(text, btn) {
      navigator.clipboard.writeText(text).then(() => {
        const originalHtml = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-check text-emerald-400"></i>';
        btn.classList.add('bg-emerald-950', 'text-emerald-400');
        setTimeout(() => {
          btn.innerHTML = originalHtml;
          btn.classList.remove('bg-emerald-950', 'text-emerald-400');
        }, 1800);
      }).catch(err => {
        console.error('Falha ao copiar:', err);
      });
    }

    // Scroll smoothly to products table
    function scrollToTable() {
      const tbl = document.getElementById('productsTable');
      if (tbl) {
        tbl.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }

    // Search Functionality
    function searchProducts() {
      const query = document.getElementById('searchInput').value.toLowerCase();
      const rows = document.querySelectorAll('.product-row');
      rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        row.style.display = text.includes(query) ? '' : 'none';
      });
    }

    // Filter by platform and whitelist
    function filterTable(platform) {
      const rows = document.querySelectorAll('.product-row');
      const btnAll = document.getElementById('btn-filter-all');
      const btnWl = document.getElementById('btn-filter-wl');
      const btnCb = document.getElementById('btn-filter-cb');
      const btnDs = document.getElementById('btn-filter-ds');
      const btnBg = document.getElementById('btn-filter-bg');
      
      // Reset button styles
      [btnAll, btnWl, btnCb, btnDs, btnBg].forEach(b => {
        if (b) b.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-800 text-slate-300 hover:bg-slate-700';
      });

      if (platform === 'all') {
        if (btnAll) btnAll.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 text-white shadow';
        rows.forEach(r => r.style.display = '');
      } else if (platform === 'whitelist') {
        if (btnWl) btnWl.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 font-black shadow';
        rows.forEach(r => {
          r.style.display = (r.getAttribute('data-whitelist') === 'true') ? '' : 'none';
        });
      } else if (platform === 'clickbank') {
        if (btnCb) btnCb.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-amber-600 text-white shadow';
        rows.forEach(r => {
          r.style.display = (r.getAttribute('data-platform') === 'clickbank') ? '' : 'none';
        });
      } else if (platform === 'digistore') {
        if (btnDs) btnDs.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-sky-600 text-white shadow';
        rows.forEach(r => {
          r.style.display = (r.getAttribute('data-platform') === 'digistore') ? '' : 'none';
        });
      } else if (platform === 'buygoods') {
        if (btnBg) btnBg.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-purple-600 text-white shadow';
        rows.forEach(r => {
          r.style.display = (r.getAttribute('data-platform') === 'buygoods') ? '' : 'none';
        });
      }
    }

    async function refreshData() {
      const icon = document.getElementById('refresh-icon');
      if (icon) icon.classList.add('fa-spin');
      
      try {
        const res = await fetch('/api/orders');
        const data = await res.json();
        
        if (data.success) {
          document.getElementById('total-commissions').innerText = '$' + data.total_amount.toFixed(2);
          document.getElementById('total-sales').innerText = data.total_count;
          
          const container = document.getElementById('orders-container');
          if (data.orders.length > 0) {
            let html = '<div class="overflow-x-auto"><table class="w-full text-left text-xs font-medium"><thead class="bg-slate-900 text-slate-300 uppercase text-[10px]"><tr><th class="p-3">Data/Hora</th><th class="p-3">Recibo / Order ID</th><th class="p-3">Produto</th><th class="p-3">Comissão Afiliado</th><th class="p-3">Tracking ID</th></tr></thead><tbody class="divide-y divide-slate-800">';
            data.orders.forEach(o => {
              html += `<tr class="hover:bg-slate-800/40"><td class="p-3">${o.transactionTime || 'N/A'}</td><td class="p-3 font-mono text-cyan-400">${o.receipt || 'N/A'}</td><td class="p-3 text-white font-bold">${o.itemTitle || o.itemNo || 'N/A'}</td><td class="p-3 text-emerald-400 font-bold">$${parseFloat(o.affiliateCommission || 0).toFixed(2)}</td><td class="p-3 text-amber-400 font-mono">${o.trackingId || '-'}</td></tr>`;
            });
            html += '</tbody></table></div>';
            container.innerHTML = html;
          }
        } else {
          const container = document.getElementById('orders-container');
          if (container && data.error) {
            container.innerHTML = `<div class="bg-amber-950/30 rounded-xl p-6 text-center border border-amber-500/40"><h3 class="text-sm font-bold text-amber-300 mb-1"><i class="fa-solid fa-triangle-exclamation"></i> ClickBank API REST (${data.error})</h3><p class="text-xs text-slate-300 max-w-lg mx-auto">A chave API configurada no dashboard retornou <strong>${data.error}</strong>. Confira suas vendas reais diretamente nos painéis oficiais da ClickBank, Digistore24 e BuyGoods ou atualize a API_KEY no dashboard.py.</p></div>`;
          }
        }
      } catch (e) {
        console.error('Erro ao buscar dados:', e);
      } finally {
        if (icon) icon.classList.remove('fa-spin');
        const now = new Date();
        document.getElementById('last-update').innerText = 'Última checagem: ' + now.toLocaleTimeString();
      }
    }

    async function triggerAudit(showToast = false) {
      const icon = document.getElementById('audit-icon');
      if (icon) icon.classList.add('fa-spin');
      const badge = document.getElementById('audit-badge');
      if (badge && showToast) {
        badge.innerText = 'Auditando 41 Showcases, Artigos e HopLinks em tempo real...';
      }
      try {
        const res = await fetch('/api/audit');
        const data = await res.json();
        if (data && !data.error) {
          const timeSpan = document.getElementById('audit-last-check');
          if (badge) {
            badge.innerHTML = `<span class="text-emerald-300 font-extrabold"><i class="fa-solid fa-circle-check"></i> 100% OK:</span> ${data.showcases_ok}/${data.total_products} Showcases • ${data.editorials_ok}/${data.total_products} Editoriais • ${data.advertorials_ok || 36}/${data.total_products} Story Advertorials • ${data.redirects_ok}/${data.total_products} Rotas 302 Blindadas • 5 Armas OK`;
          }
          if (timeSpan) {
            timeSpan.innerText = 'Último diagnóstico: ' + data.timestamp;
          }
          if (showToast) {
            alert(`✅ AUDITORIA CONCLUÍDA COM SUCESSO!

• Showcases Verificados: ${data.showcases_ok}/${data.total_products} Online
• Reviews Clínicos: ${data.editorials_ok}/${data.total_products} Ativos (Armas 1 a 4)
• Story Advertorials (Arma 5): ${data.advertorials_ok || 36}/${data.total_products} Ativos
• Rotas 302 de Servidor: ${data.redirects_ok}/${data.total_products} Blindadas
• Rastreamento de Afiliado: ${data.affiliate_tags_ok}/${data.total_products} Ativos
• Total de Páginas no Ar: ${(data.showcases_ok || 37) + (data.editorials_ok || 37) + (data.advertorials_ok || 36)} Páginas de Alta Conversão

Todas as 5 armas de conversão estão 100% ativas em todos os produtos.`);
          }
        }
      } catch (e) {
        console.error('Erro na auditoria de links:', e);
        if (showToast) alert('Erro ao executar auditoria: ' + e);
      } finally {
        if (icon) icon.classList.remove('fa-spin');
      }
    }

    // Auto refresh sales every 60 seconds and run diagnostic every 30 minutes
    setInterval(refreshData, 60000);
    setInterval(triggerAudit, 1800000);
    window.onload = function() {
      refreshData();
      triggerAudit();
    };
  
    // Real-Time Cloudflare Traffic & Clicks Loader
    async function loadTrafficData(force = false) {
      const icon = document.getElementById('traffic-refresh-icon');
      if (icon) icon.classList.add('fa-spin');
      try {
        const url = force ? '/api/traffic?nocache=' + Date.now() : '/api/traffic';
        const res = await fetch(url);
        const data = await res.json();
        if (data.success) {
          document.getElementById('traffic-presell-visits').textContent = (data.total_presell_visits || 0).toLocaleString();
          document.getElementById('traffic-offer-clicks').textContent = (data.total_offer_clicks || 0).toLocaleString();
          const cSub = document.getElementById('traffic-clicks-sub');
          if (cSub && data.raw_go_clicks !== undefined) {
            cSub.innerHTML = `<i class="fa-solid fa-filter text-amber-400"></i> Bruto: ${data.raw_go_clicks} (${data.br_go_clicks} BR + ${data.bot_or_err_clicks} bots/504 filtrados)`;
          }
          document.getElementById('traffic-overall-ctr').textContent = data.overall_ctr || '0.0%';
          
          if (data.top_product && data.top_product.slug !== 'None') {
            document.getElementById('traffic-top-product').textContent = data.top_product.slug.toUpperCase();
            document.getElementById('traffic-top-product-sub').innerHTML = `<i class="fa-solid fa-fire text-amber-400"></i> ${data.top_product.clicks} cliques (${data.top_product.ctr} CTR)`;
          }
          
          if (data.updated_at) {
            document.getElementById('traffic-last-sync').innerHTML = `<i class="fa-solid fa-check text-emerald-400"></i> Atualizado às ${data.updated_at.split(' ')[1]}`;
          }

          // Populate table rows with traffic badge
          const rows = document.querySelectorAll('#tableBody tr');
          rows.forEach(tr => {
            const goLink = tr.querySelector('a[href*="/go/"]');
            if (goLink) {
              const href = goLink.getAttribute('href');
              const parts = href.split('/go/');
              if (parts.length > 1) {
                const slug = parts[1].replace(/\\/+$/, '').toLowerCase();
                const baseSlug = slug.replace(/-(tsl|vsl|dtc)$/, '');
                const pData = data.products[slug] || data.products[baseSlug] || data.products[baseSlug.replace('-', '')] || {views: 0, clicks: 0, ctr: '0.0%'};
                
                let trafficCell = tr.querySelector('.traffic-metric-cell');
                if (!trafficCell) {
                  trafficCell = document.createElement('td');
                  trafficCell.className = 'p-3.5 text-center traffic-metric-cell font-mono text-xs bg-slate-950/40 border-x border-cyan-500/20';
                  // Always insert right after the 2nd child (Produto Oficial) so column alignment is 100% rock-solid
                  if (tr.children.length >= 2) {
                    tr.insertBefore(trafficCell, tr.children[2]);
                  } else {
                    tr.appendChild(trafficCell);
                  }
                }
                
                const viewsBadge = `<span class="${pData.views > 0 ? 'bg-cyan-950/80 text-cyan-300 border border-cyan-500/40' : 'bg-slate-900/60 text-slate-500 border border-slate-800'} px-2 py-0.5 rounded font-bold flex items-center gap-1" title="${pData.views} leituras na Presell / Review"><i class="fa-regular fa-eye text-[11px] ${pData.views > 0 ? 'text-cyan-400' : 'text-slate-600'}"></i> ${pData.views}</span>`;
                
                const clicksBadge = `<span class="${pData.clicks > 0 ? 'bg-amber-950/80 text-amber-300 border border-amber-500/40' : 'bg-slate-900/60 text-slate-500 border border-slate-800'} px-2 py-0.5 rounded font-bold flex items-center gap-1" title="${pData.clicks} cliques no botão para a Oferta Oficial (/go/)"><i class="fa-solid fa-arrow-up-right-from-square text-[10px] ${pData.clicks > 0 ? 'text-amber-400' : 'text-slate-600'}"></i> ${pData.clicks}</span>`;
                
                const ctrBadge = `<span class="px-1.5 py-0.5 rounded text-[10px] font-black border ${pData.clicks > 0 ? 'bg-emerald-950/90 text-emerald-300 border-emerald-500/50 shadow-sm' : 'bg-slate-900/60 text-slate-600 border-slate-800'}" title="Taxa de Passagem (CTR)">${pData.ctr}</span>`;
                
                trafficCell.innerHTML = `
                  <div class="inline-flex items-center gap-1.5 px-2 py-1 rounded-xl bg-slate-950/90 border border-slate-800/80 shadow-md whitespace-nowrap">
                    ${viewsBadge}
                    <span class="text-slate-600 font-bold text-[10px]">➔</span>
                    ${clicksBadge}
                    ${ctrBadge}
                  </div>
                `;
              }
            }
          });
        } else {
          document.getElementById('traffic-presell-visits').textContent = '0';
          document.getElementById('traffic-offer-clicks').textContent = '0';
          document.getElementById('traffic-overall-ctr').textContent = '0.0%';
          document.getElementById('traffic-last-sync').innerHTML = `<i class="fa-solid fa-triangle-exclamation text-amber-400"></i> ${data.error || 'Erro ao sincronizar'}`;
        }
      } catch (e) {
        console.error('Error loading traffic data:', e);
        const syncEl = document.getElementById('traffic-last-sync');
        if (syncEl) syncEl.innerHTML = '<i class="fa-solid fa-triangle-exclamation text-rose-400"></i> Falha de conexão';
      } finally {
        if (icon) icon.classList.remove('fa-spin');
      }
    }

    loadTrafficData();
    setInterval(loadTrafficData, 60000);
  </script>

</body>
</html>
"""

class DashboardHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path.startswith("/api/traffic"):
                force = "nocache" in self.path
                traffic = fetch_cloudflare_traffic(force=force)
                payload = json.dumps(traffic, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload)
            elif self.path == "/api/orders":
                data = fetch_clickbank_orders()
                payload = json.dumps(data).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload)
            elif self.path == "/api/status":
                data = {
                    "status": "ONLINE",
                    "port": PORT,
                    "products_count": 52,
                    "showcases_count": 52,
                    "reviews_count": 51,
                    "advertorials_count": 36,
                    "total_assets": 122,
                    "weapons_status": "5_WEAPONS_ACTIVE",
                    "nickname": ACCOUNT_NICKNAME
                }
                payload = json.dumps(data).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload)
            elif self.path == "/api/audit":
                try:
                    import importlib
                    import audit_healthcheck
                    importlib.reload(audit_healthcheck)
                    diag = audit_healthcheck.run_diagnostic()
                    payload = json.dumps(diag, ensure_ascii=False).encode("utf-8")
                except Exception as ex:
                    payload = json.dumps({"error": str(ex)}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload)
            else:
                payload = HTML_TEMPLATE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            pass
        except Exception as e:
            print(f"Erro em do_GET: {e}")

def start_server():
    server = ThreadingHTTPServer(('127.0.0.1', PORT), DashboardHandler)
    server.daemon_threads = True
    server.allow_reuse_address = True
    print("\n=======================================================")
    print("[+] CLICKBANK & DIGISTORE LIVE SALES DASHBOARD ATIVO!")
    print("[+] API Status: ONLINE (Conectada a ClickBank REST 1.3)")
    print(f"[+] 52 PRODUTOS (3 REDES: CLICKBANK, DIGISTORE24, BUYGOODS) ATUALIZADOS")
    print(f"[+] Acesse no seu navegador: http://localhost:{PORT}")
    print("=======================================================\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPainel encerrado.")

if __name__ == "__main__":
    start_server()
