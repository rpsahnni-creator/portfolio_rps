"""Builds the Facebook / WhatsApp creatives as HTML and renders each one to PNG with headless Edge.

Run:  python marketing/social/build_creatives.py
Output: marketing/social/out/*.png  (HTML sources in marketing/social/src/)
"""
import io
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "out")
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", "frontend", "public", "projects")).replace("\\", "/")
ASSETS = os.path.abspath(os.path.join(HERE, "..", "assets")).replace("\\", "/")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

WA = "+91 90396 93335"
SITE = "rpsahnni.dev"

FONTS = ("https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700"
         "&family=JetBrains+Mono:wght@500;600&family=Hind:wght@500;600;700&display=swap")

LOGO = """<svg viewBox="0 0 64 64" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#047857"/></linearGradient></defs><rect x="2" y="2" width="60" height="60" rx="17" fill="url(#g)"/><g transform="translate(32 32) scale(.92) translate(-32 -32)"><g fill="none" stroke="#04120d" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"><path d="M13 46V18h7.5a7 7 0 0 1 0 14H13"/><path d="M20 32l7.5 14"/><path d="M34 46V18h7.5a7 7 0 0 1 0 14H34"/></g><circle cx="51" cy="44.5" r="4" fill="#fbbf24"/></g></svg>"""

BASE_CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
:root { --dark:#0A0F16; --panel:#121C26; --line:#22313D; --on:#F1F5F2; --muted:#A7B7AF; --em:#34D399; --em-fill:#10B981; --em-deep:#047857; --amber:#FBBF24; --ink:#04120D; --light:#ECF2EE; }
html, body { width:%(w)dpx; height:%(h)dpx; overflow:hidden; }
body { background:var(--dark); color:var(--on); font-family:'Plus Jakarta Sans', Arial, sans-serif; position:relative; }
.grid { position:absolute; inset:0; background-image:radial-gradient(rgba(255,255,255,0.07) 1.5px, transparent 1.5px); background-size:36px 36px; }
.glow { position:absolute; width:900px; height:900px; border-radius:50%%; background:radial-gradient(circle, rgba(16,185,129,0.22), transparent 65%%); }
.mono { font-family:'JetBrains Mono', monospace; letter-spacing:3px; text-transform:uppercase; }
.display { font-family:'Syne', sans-serif; font-weight:800; letter-spacing:-1.5px; line-height:1.0; }
.hi { font-family:'Hind', sans-serif; font-weight:600; }
.hl { color:var(--amber); }
.em { color:var(--em); }
.shot-wrap { position:relative; }
.shot-wrap::before { content:""; position:absolute; inset:0; transform:translate(18px,18px); background:var(--amber); border-radius:26px; }
.shot { position:relative; display:block; width:100%%; border-radius:26px; border:2px solid var(--line); background:var(--panel); object-fit:contain; box-shadow:0 30px 60px rgba(0,0,0,0.45); }
.band { position:absolute; left:0; right:0; bottom:0; background:var(--em-fill); color:var(--ink); display:flex; justify-content:space-between; align-items:center; padding:0 64px; }
.band p { white-space:nowrap; }
.band b { font-family:'Plus Jakarta Sans', sans-serif; font-weight:800; letter-spacing:0.5px; }
.num { font-family:'Plus Jakarta Sans', sans-serif; font-weight:800; white-space:nowrap; }
.pill { font-family:'JetBrains Mono', monospace; font-size:24px; padding:10px 20px; border:2px solid var(--line); border-radius:999px; color:var(--muted); }
.ba { border:2px solid var(--line); border-radius:18px; overflow:hidden; }
.ba div { display:flex; gap:20px; padding:16px 24px; font-size:27px; line-height:1.35; align-items:baseline; }
.ba div + div { background:var(--panel); border-top:2px solid var(--line); }
.ba span { font-family:'JetBrains Mono', monospace; font-size:22px; width:96px; flex:none; color:var(--muted); }
.ba div + div span { color:var(--em); }
"""


def page(w, h, body, extra_css=""):
    return ("<!doctype html><html><head><meta charset='utf-8'><link rel='stylesheet' href='%s'><style>%s%s</style></head><body>%s</body></html>"
            % (FONTS, BASE_CSS % {"w": w, "h": h}, extra_css, body))


def img(name):
    return "file:///%s/%s" % (PROJ, name)


# ---------- 1080 x 1350 feed posts (Facebook feed, WhatsApp chats & groups) ----------

def product_post(eyebrow, headline, hindi, shot, shot_h, before, after, pills):
    pills_html = "".join("<p class='pill'>%s</p>" % p for p in pills)
    body = f"""
<div class="grid"></div><div class="glow" style="left:-300px; top:-380px;"></div>
<div style="position:absolute; left:64px; top:60px; right:64px; display:flex; justify-content:space-between; align-items:center;">
  <p class="mono em" style="font-size:26px;">// {eyebrow}</p>{LOGO.format(s=64)}
</div>
<div style="position:absolute; left:64px; right:64px; top:150px; bottom:140px; display:flex; flex-direction:column; gap:30px;">
  <div style="display:flex; flex-direction:column; gap:18px;">
    <h1 class="display" style="font-size:82px;">{headline}</h1>
    <p class="hi em" style="font-size:42px; line-height:1.3;">{hindi}</p>
  </div>
  <div class="shot-wrap" style="flex:1; min-height:0; width:930px;">
    <img class="shot" style="height:100%;" src="{img(shot)}">
  </div>
  <div class="ba"><div><span>Before</span>{before}</div><div><span>After</span>{after}</div></div>
  <div style="display:flex; gap:12px; flex-wrap:wrap;">{pills_html}</div>
</div>
<div class="band" style="height:104px;"><p style="font-size:34px;"><b>WhatsApp {WA}</b></p><p class="mono" style="font-size:26px; font-weight:600;">{SITE}</p></div>
"""
    return page(1080, 1350, body)


def brand_post():
    body = f"""
<div class="grid"></div><div class="glow" style="right:-360px; top:-300px;"></div>
<div style="position:absolute; left:72px; top:72px; display:flex; align-items:center; gap:24px;">{LOGO.format(s=96)}
  <p class="mono" style="font-size:24px; line-height:1.5; color:var(--em);">Ram Pravesh Sahni<br>Full-stack · Mobile · AI</p></div>
<div style="position:absolute; left:72px; right:72px; top:230px; bottom:170px; display:flex; flex-direction:column; justify-content:space-between;">
<div>
  <h1 class="display" style="font-size:112px;">Registers<br>out.<br><span class="em">Real-time</span> in.</h1>
  <p class="hi" style="font-size:46px; line-height:1.35; margin-top:30px; color:var(--on);">रजिस्टर और Excel का काम, अब <span class="hl">मोबाइल ऐप</span> पर।</p>
</div>
<div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
  <p class="pill" style="font-size:28px; color:var(--on);">School &amp; College ERP</p>
  <p class="pill" style="font-size:28px; color:var(--on);">Society app</p>
  <p class="pill" style="font-size:28px; color:var(--on);">Coaching &amp; exam apps</p>
  <p class="pill" style="font-size:28px; color:var(--on);">GST billing</p>
  <p class="pill" style="font-size:28px; color:var(--on);">Websites</p>
  <p class="pill" style="font-size:28px; color:var(--on);">AI WhatsApp bots</p>
</div></div>
<div class="band" style="height:120px;"><p style="font-size:38px;"><b>WhatsApp {WA}</b></p><p class="mono" style="font-size:28px; font-weight:600;">{SITE}</p></div>
"""
    return page(1080, 1350, body)


def ai_post():
    steps = [("TRIGGER", "Lead आया", "Form, FB ad, WhatsApp"), ("AI", "AI ने पढ़ा", "Lead score + जवाब"),
             ("DATA", "Save हुआ", "Sheet / CRM"), ("ACTION", "Reply गया", "WhatsApp पर, तुरंत")]
    rows = ""
    for i, (k, t, v) in enumerate(steps):
        last = i == len(steps) - 1
        bg = "var(--em-fill)" if last else "var(--panel)"
        fg = "var(--ink)" if last else "var(--on)"
        kc = "var(--ink)" if last else "var(--amber)"
        rows += f"""<div style="display:flex; align-items:center; gap:28px; background:{bg}; color:{fg}; border:2px solid var(--line); border-radius:22px; padding:16px 28px;">
<p class="mono" style="font-size:24px; width:150px; color:{kc}; font-weight:600;">{k}</p>
<div><p class="hi" style="font-size:40px; line-height:1.1;">{t}</p><p style="font-size:25px; opacity:.8; margin-top:4px;">{v}</p></div></div>"""
        if not last:
            rows += "<p style='font-size:30px; color:var(--em); margin:-4px 0 -4px 70px; line-height:1;'>↓</p>"
    body = f"""
<div class="grid"></div><div class="glow" style="left:-300px; bottom:-300px;"></div>
<div style="position:absolute; left:64px; top:60px; right:64px; display:flex; justify-content:space-between; align-items:center;">
  <p class="mono em" style="font-size:26px;">// AI automation</p>{LOGO.format(s=64)}</div>
<div style="position:absolute; left:64px; right:64px; top:150px; bottom:140px; display:flex; flex-direction:column; justify-content:space-between;">
<div>
  <h1 class="display" style="font-size:76px;">Every enquiry answered on <span class="hl">WhatsApp</span> in seconds.</h1>
  <p class="hi em" style="font-size:42px; margin-top:18px;">रात 12 बजे भी, हर ग्राहक को तुरंत जवाब।</p>
</div>
<div style="display:flex; flex-direction:column; gap:10px;">{rows}</div></div>
<div class="band" style="height:104px;"><p style="font-size:34px;"><b>WhatsApp {WA}</b></p><p class="mono" style="font-size:26px; font-weight:600;">{SITE}</p></div>
"""
    return page(1080, 1350, body)


# ---------- 1080 x 1920 WhatsApp Status / FB Story ----------

def status_hook():
    body = f"""
<div class="grid"></div><div class="glow" style="left:-200px; top:-200px;"></div>
<div style="position:absolute; left:80px; top:140px; display:flex; align-items:center; gap:24px;">{LOGO.format(s=96)}
  <p class="mono em" style="font-size:26px; line-height:1.5;">Ram Pravesh Sahni<br>Software developer · Deoghar</p></div>
<div style="position:absolute; left:80px; right:80px; top:380px;">
  <p class="hi" style="font-size:96px; line-height:1.2;">आपका काम अभी भी <span class="hl">रजिस्टर</span> पर चलता है?</p>
  <p class="display" style="font-size:74px; margin-top:56px; color:var(--em);">Registers out.<br>Real-time in.</p>
  <p style="font-size:36px; line-height:1.45; margin-top:40px; color:var(--muted);">School, college, society, coaching or shop: I build the app and website that runs it.</p>
</div>
<div style="position:absolute; left:80px; right:80px; bottom:150px; display:flex; align-items:center; gap:40px; background:var(--light); color:var(--ink); border-radius:32px; padding:32px;">
  <img src="file:///{ASSETS}/qr-whatsapp.png" style="width:260px; height:260px;">
  <div><p class="hi" style="font-size:48px; line-height:1.2;">Scan करें या<br>Reply करें</p><p class="num" style="font-size:46px; margin-top:16px;">{WA}</p></div>
</div>
"""
    return page(1080, 1920, body)


def status_menu():
    items = [("1", "School ERP", "फीस, अटेंडेंस, रिज़ल्ट"), ("2", "College ERP", "एडमिशन से अल्युमनाई तक"),
             ("3", "Society app", "UPI से मेंटेनेंस"), ("4", "Coaching / exam app", "ऑनलाइन टेस्ट और नोट्स"),
             ("5", "GST billing", "बिल, स्टॉक, GST"), ("6", "Website", "Google और WhatsApp लीड"),
             ("7", "AI WhatsApp bot", "24x7 ऑटो रिप्लाई")]
    rows = "".join(f"""<div style="display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--line); padding:22px 0;">
<p class="display" style="font-size:72px; width:80px; color:var(--amber);">{n}</p>
<div><p style="font-family:'Syne'; font-weight:800; font-size:46px;">{t}</p><p class="hi" style="font-size:34px; color:var(--muted);">{h}</p></div></div>""" for n, t, h in items)
    body = f"""
<div class="grid"></div>
<div style="position:absolute; left:80px; right:80px; top:130px;">
  <p class="mono em" style="font-size:28px;">// Reply with a number</p>
  <p class="hi" style="font-size:80px; line-height:1.15; margin-top:24px;">आपको क्या चाहिए?<br><span class="em">बस नंबर भेजिए।</span></p>
  <div style="margin-top:50px; border-top:2px solid var(--line);">{rows}</div>
</div>
<div class="band" style="height:150px;"><p style="font-size:40px;"><b>{WA}</b></p><p class="hi" style="font-size:36px;">Demo फ्री में देखें</p></div>
"""
    return page(1080, 1920, body)


def status_proof():
    body = f"""
<div class="grid"></div><div class="glow" style="right:-300px; top:300px;"></div>
<div style="position:absolute; left:80px; right:80px; top:130px;">
  <p class="mono em" style="font-size:28px;">// Proof</p>
  <p class="display" style="font-size:96px; margin-top:24px;">10 products.<br><span class="em">4 live sites.</span></p>
  <p class="hi" style="font-size:44px; margin-top:28px; color:var(--muted);">सिर्फ़ बातें नहीं, खुद खोलकर देखिए:</p>
  <div style="margin-top:28px; display:flex; flex-direction:column; gap:14px;">
    <p class="mono" style="font-size:34px; letter-spacing:0; text-transform:none; color:var(--amber);">srtc.ac.in</p>
    <p class="mono" style="font-size:34px; letter-spacing:0; text-transform:none; color:var(--amber);">nsnv.kijitechnology.in</p>
    <p class="mono" style="font-size:34px; letter-spacing:0; text-transform:none; color:var(--amber);">kijibestiee.kijitechnology.in</p>
    <p class="mono" style="font-size:34px; letter-spacing:0; text-transform:none; color:var(--amber);">kijitechnology.in</p>
  </div>
</div>
<img src="{img('srtapp.webp')}" style="position:absolute; left:120px; top:1050px; width:620px; border-radius:22px; transform:rotate(-6deg); box-shadow:0 30px 60px rgba(0,0,0,.5); border:2px solid var(--line);">
<img src="{img('edunest.webp')}" style="position:absolute; left:360px; top:1180px; width:620px; border-radius:22px; transform:rotate(5deg); box-shadow:0 30px 60px rgba(0,0,0,.5); border:2px solid var(--line);">
<div class="band" style="height:150px;"><p style="font-size:40px;"><b>WhatsApp {WA}</b></p><p class="mono" style="font-size:30px; font-weight:600;">{SITE}</p></div>
"""
    return page(1080, 1920, body)


# ---------- Facebook cover 1640 x 624 and profile picture ----------

def fb_cover():
    body = f"""
<div class="grid"></div><div class="glow" style="left:500px; top:-500px;"></div>
<div style="position:absolute; left:300px; top:140px; width:720px;">
  <p class="mono em" style="font-size:22px;">// Full-stack · Mobile · AI developer</p>
  <h1 class="display" style="font-size:68px; margin-top:18px; white-space:nowrap;">Registers out.<br><span class="em">Real-time</span> in.</h1>
  <p class="hi" style="font-size:30px; margin-top:22px; color:var(--muted);">School · College · Society · Coaching · Business</p>
</div>
<div style="position:absolute; left:1030px; top:150px; width:380px; display:flex; flex-direction:column; gap:18px;">
  <div style="background:var(--em-fill); color:var(--ink); border-radius:24px; padding:28px 30px;">
    <p class="mono" style="font-size:22px; font-weight:600;">WhatsApp</p>
    <p class="num" style="font-size:38px; margin-top:6px;">{WA}</p>
  </div>
  <p class="mono" style="font-size:28px; color:var(--amber); padding-left:6px;">{SITE}</p>
  <p style="font-size:24px; color:var(--muted); padding-left:6px;">Web · Android · iOS · AI</p>
</div>
"""
    return page(1640, 624, body)


def profile_pic():
    body = f"""<div style="position:absolute; inset:0; background:var(--dark); display:flex; align-items:center; justify-content:center;">{LOGO.format(s=460)}</div>"""
    return page(640, 640, body)


CREATIVES = [
    ("post-01-brand", 1080, 1350, brand_post),
    ("post-02-school", 1080, 1350, lambda: product_post(
        "For schools", "School fees, straight to <span class='hl'>your bank.</span>", "फीस सीधे स्कूल के बैंक में, पेरेंट्स को हर अपडेट फोन पर।",
        "edunest.webp", 400, "Fee register, cash queues, calls to the office", "Online fees, auto reminders, WhatsApp alerts",
        ["Web + Android", "English + हिंदी", "Bus tracking"])),
    ("post-03-college", 1080, 1350, lambda: product_post(
        "For colleges", "Admission to alumni. <span class='hl'>One app.</span>", "पूरा कॉलेज एक ऐप में: अटेंडेंस, फीस, लाइब्रेरी, NAAC.",
        "srtapp.webp", 400, "Registers, Excel sheets, NAAC files every year", "Live data on web, Android and iOS",
        ["170+ screens", "NEP 2020 ready", "srtc.ac.in live"])),
    ("post-04-society", 1080, 1350, lambda: product_post(
        "For housing societies", "Bills on the 1st. <span class='hl'>Paid by UPI.</span>", "मेंटेनेंस के लिए अब घर-घर जाना नहीं पड़ेगा।",
        "navya-society-manager.webp", 400, "Chasing dues door to door, gate diary", "Auto bills, UPI in a tap, PDF receipts",
        ["Live in Deoghar", "Guard app", "SOS alerts"])),
    ("post-05-coaching", 1080, 1350, lambda: product_post(
        "For coaching & teachers", "Turn your notes into a <span class='hl'>paid app.</span>", "आपके नोट्स और सवाल, आपका अपना ऐप।",
        "kijibestiee.webp", 400, "PDFs shared free on WhatsApp groups", "Students pay by UPI and practise MCQs",
        ["4,235+ MCQs live", "Online tests", "Razorpay + UPI"])),
    ("post-06-business", 1080, 1350, lambda: product_post(
        "For shops & businesses", "Bills, stock and GST, <span class='hl'>sorted.</span>", "बिलिंग, स्टॉक और GST, सब एक ऐप में।",
        "kijibooks.webp", 400, "Bill books, stock diary, month-end rush", "Bill from the phone, GST sheets for the CA",
        ["GSTR-1 / 3B", "Tally export", "Mobile billing"])),
    ("post-07-ai", 1080, 1350, ai_post),
    ("post-08-website", 1080, 1350, lambda: product_post(
        "Websites", "A website that brings <span class='hl'>WhatsApp enquiries.</span>", "आपकी वेबसाइट, सीधे WhatsApp पर ग्राहक।",
        "kiji-technology-website.webp", 400, "Customers can’t find you online", "Fast site, Google-ready, one-tap WhatsApp",
        ["Mobile-first", "SEO built in", "Your own domain"])),
    ("status-01-hook", 1080, 1920, status_hook),
    ("status-02-menu", 1080, 1920, status_menu),
    ("status-03-proof", 1080, 1920, status_proof),
    ("fb-cover", 1640, 624, fb_cover),
    ("profile-picture", 640, 640, profile_pic),
]


def main():
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, w, h, fn in CREATIVES:
        src = os.path.join(SRC, name + ".html")
        io.open(src, "w", encoding="utf-8").write(fn())
        png = os.path.join(OUT, name + ".png")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--virtual-time-budget=5000", "--force-device-scale-factor=1", f"--window-size={w},{h}",
                        f"--screenshot={png}", "file:///" + src.replace("\\", "/")],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        print(name, "ok" if os.path.exists(png) else "FAILED")


if __name__ == "__main__":
    main()
