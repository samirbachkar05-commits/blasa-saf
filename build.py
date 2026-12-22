#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds the static بلا صف site from data.json (verified content)."""
import json, os, shutil, html, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))

AR_MONTHS = {1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل", 5: "ماي", 6: "يونيو",
             7: "يوليوز", 8: "غشت", 9: "شتنبر", 10: "أكتوبر", 11: "نونبر", 12: "دجنبر"}


def ar_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {AR_MONTHS[int(m)]} {y}"


VERIFIED = ar_date(DATA["meta"]["verifiedOn"])
CHANNEL = DATA["meta"]["channel"]
DISCLAIMER = DATA["meta"]["disclaimer"]

DOCS = DATA["documents"]
PROCS = DATA.get("procedures", [])

PRICE_CHIP = {
    "casier": "من فابور",
    "acte-naissance": "2 دراهم",
    "deces": "فابور",
    "livret-famille": "50 درهم",
    "passeport": "500 درهم",
    "cnie": "75 درهم",
}

FORMS = [
    {
        "file": "talab",
        "name": "طلب",
        "desc": "طلب عام موجه لإدارة: كتكتب شنو بغيت فجوج سطور، وكتعمر المعلومات ديالك.",
    },
    {
        "file": "tazallum-idari",
        "name": "تظلم إداري",
        "desc": "تظلم على قرار ولا وضع إداري: الوقائع، السبب، والطلب ديالك.",
    },
    {
        "file": "talab-watiqa",
        "name": "طلب الحصول على وثيقة",
        "desc": "طلب وثيقة من الإدارة، مع المعلومات المتعلقة بيها وطريقة التسليم.",
    },
    {
        "file": "tasrih-sharafi",
        "name": "تصريح شرفي",
        "desc": "تصريح بالشرف على معلومة، مع تحديد الشخص والغرض من التصريح.",
    },
    {
        "file": "istirjaa-mablagh",
        "name": "طلب استرجاع مبلغ",
        "desc": "طلب استرجاع مبلغ مؤدى، مع مرجع وصل الأداء وطريقة الاسترجاع.",
    },
]

HEAD = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#091220">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="بلا صف">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="stylesheet" href="{root}assets/style.css">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="192x192" href="{root}assets/icons/icon-192.png">
<link rel="apple-touch-icon" href="{root}assets/icons/apple-touch-icon-180.png">
</head>
<body>
<div class="wrap">
"""

FOOT = """</div>
<script>
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  });
}
</script>
</body>
</html>
"""


def footer(root, with_sources=True):
    src = f'<a href="{root}sources.html">المصادر</a>' if with_sources else '<a href="sources.html">المصادر</a>'
    return f"""
<footer class="site">
  <nav class="footlinks">
    {src}
    <a href="{root}privacy.html">سياسة الخصوصية</a>
    <a href="{CHANNEL}" target="_blank" rel="noopener">قناة يوتيوب</a>
  </nav>
  <p class="footnote">بلا صف · ماشي تابع لأي إدارة · الأثمنة والمدد كتبدل، تأكد من البوابة الرسمية قبل ما تخلص.</p>
  <p class="footnote dim">آخر تحقق: {VERIFIED}</p>
</footer>
"""


# ---------------------------------------------------------------- index
def build_index():
    cards = []
    for d in DOCS:
        online = d["online"]["available"]
        partial = bool(d["online"].get("partial"))
        if online:
            chip_chan = '<span class="chip gold">أونلاين</span>'
        elif partial:
            chip_chan = '<span class="chip gold">تحضير أونلاين</span>'
        else:
            chip_chan = '<span class="chip grey">' + d.get("offlineLabel", "غير فالجماعة") + '</span>'
        key = " ".join([d["name"], d["tagline"], d["what"],
                        "أونلاين" if (online or partial) else "فالجماعة"])
        key = html.escape(key, quote=True)
        cards.append(f"""
    <a class="card" href="{d['id']}.html" data-online="{'1' if online else '0'}" data-key="{key}">
      <h2>{d['name']}</h2>
      <p class="tag">{d['tagline']}</p>
      <div class="chips">
        <span class="chip price">{PRICE_CHIP.get(d['id'], '')}</span>
        {chip_chan}
      </div>
    </a>""")

    for p in PROCS:
        key = html.escape(" ".join([p["name"], p["tagline"], "مسطرة", "محامي", "طلاق"]), quote=True)
        cards.append(f"""
    <a class="card" href="{p['id']}.html" data-online="0" data-key="{key}">
      <h2>{p['name']}</h2>
      <p class="tag">{p['tagline']}</p>
      <div class="chips">
        <span class="chip price">مسطرة قضائية</span>
        <span class="chip grey">خاصك محامي</span>
      </div>
    </a>""")

    soon = "".join(f'\n      <li>{c["name"]}</li>' for c in DATA["comingSoon"])

    form_rows = []
    for f in FORMS:
        form_rows.append(f"""
    <div class="form-row">
      <div class="form-head">
        <h3>{f['name']}</h3>
        <p>{f['desc']}</p>
      </div>
      <div class="dl">
        <a class="btn" href="assets/forms/{f['file']}.docx" download>تحميل Word</a>
        <a class="btn ghost" href="assets/forms/{f['file']}.pdf" download>تحميل PDF</a>
      </div>
    </div>""")

    body = f"""
<header class="top">
  <div class="brand">
    <h1>بلا صف</h1>
    <p>شنو هي الوثيقة، بشحال، وفين كتتعمر. بلا ما تقف فالطابور.</p>
  </div>
  <span class="verified">آخر تحقق: {VERIFIED}</span>
</header>

<div class="search">
  <input type="search" id="q" placeholder="قلب على وثيقة" aria-label="قلب على وثيقة" autocomplete="off">
  <button type="button" class="chip toggle" id="only-online" aria-pressed="false">أونلاين فقط</button>
</div>

<main>
  <div id="cards">{"".join(cards)}
  </div>
  <p id="none" hidden class="empty">ما لقيناش وثيقة بهاد الاسم. جرب كلمة أخرى.</p>

  <section class="soon">
    <h2>قريبا</h2>
    <p class="note">هاد الوثائق مازال ما تحققاتش، غادي تزاد من بعد.</p>
    <ul class="soonlist">{soon}
    </ul>
  </section>

  <section id="forms" class="forms">
    <h2>نماذج جاهزة للتحميل</h2>
    <p class="note">نماذج بسيطة، كل واحدة فـ Word و PDF. عمّر ما بين الأقواس، وبدّل حسب الحالة ديالك.</p>
    {"".join(form_rows)}
  </section>
</main>
{footer('', with_sources=False)}
<script>
(function () {{
  var q = document.getElementById('q');
  var only = document.getElementById('only-online');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
  var none = document.getElementById('none');
  function apply() {{
    var v = (q.value || '').trim().toLowerCase();
    var on = only.getAttribute('aria-pressed') === 'true';
    var shown = 0;
    cards.forEach(function (c) {{
      var t = (c.getAttribute('data-key') || '').toLowerCase();
      var isOn = c.getAttribute('data-online') === '1';
      var ok = (!v || t.indexOf(v) !== -1) && (!on || isOn);
      c.hidden = !ok;
      if (ok) shown++;
    }});
    none.hidden = shown > 0;
  }}
  q.addEventListener('input', apply);
  only.addEventListener('click', function () {{
    var on = only.getAttribute('aria-pressed') === 'true';
    only.setAttribute('aria-pressed', on ? 'false' : 'true');
    apply();
  }});
}})();
</script>
"""
    return HEAD.format(title="بلا صف · وثائق إدارية بلا طابور",
                       desc="شنو هي الوثيقة الإدارية، بشحال، وفين كتتعمر أونلاين. مع نماذج جاهزة للتحميل.",
                       root="") + body + FOOT


# ---------------------------------------------------------------- document page
def build_doc(d):
    prices = "".join(
        f"""
      <div class="row">
        <div class="rowmain"><span class="k">{p['label']}</span><span class="v">{p['value']}</span></div>
        {f'<p class="pnote">{p["note"]}</p>' if p.get("note") else ''}
      </div>""" for p in d["price"])

    on = d["online"]
    if on["available"]:
        online_block = f"""
    <p class="answer yes">نعم، كتتعمر أونلاين</p>
    <p class="portal" dir="ltr">{on['portal']}</p>
    <a class="btn wide" href="{on['url']}" target="_blank" rel="noopener">حل البوابة الرسمية</a>
    <ul class="notes">{''.join(f'<li>{n}</li>' for n in on['notes'])}</ul>"""
    elif on.get("partial"):
        online_block = f"""
    <p class="answer yes">شوية أونلاين: التحضير أونلاين، والإيداع حضوري</p>
    <p class="portal" dir="ltr">{on['portal']}</p>
    <a class="btn wide" href="{on['url']}" target="_blank" rel="noopener">{on.get('linkLabel', 'حل البوابة الرسمية')}</a>
    <ul class="notes">{''.join(f'<li>{n}</li>' for n in on['notes'])}</ul>"""
    else:
        online_block = f"""
    <p class="answer no">لا، ما كتتعمرش أونلاين</p>
    <ul class="notes">{''.join(f'<li>{n}</li>' for n in on['notes'])}</ul>"""

    tips = ""
    if d["tips"]:
        tips = f"""
  <section>
    <h2>نصائح باش ما يترفضش الطلب</h2>
    <ul class="tips">{''.join(f'<li>{t}</li>' for t in d['tips'])}</ul>
  </section>"""

    if d.get("video"):
        video = f"""
  <section>
    <h2>الفيديو</h2>
    <p class="note">{d['video']['title']}</p>
    <a class="btn" href="{d['video']['url']}" target="_blank" rel="noopener">شوف الحلقة</a>
  </section>"""
    else:
        video = f"""
  <section>
    <h2>الفيديو</h2>
    <p class="note">الحلقة مازال ما تنشرتش.</p>
    <a class="btn ghost" href="{CHANNEL}" target="_blank" rel="noopener">تبع القناة</a>
  </section>"""

    caveat = "" if ("ما كتنشرش" in d["duration"] or "بوابة" in d["duration"]) else '<p class="pnote">المدة كتبدل حسب الإدارة والمدينة، تأكد قبل ما تعمر.</p>'

    srcs = " · ".join(f'<a href="{s}" target="_blank" rel="noopener" dir="ltr">{s.replace("https://", "")}</a>'
                      for s in d["sources"])

    body = f"""
<header class="top">
  <div class="brand">
    <a class="back" href="index.html">→ رجع للفهرس</a>
    <h1>{d['name']}</h1>
  </div>
  <span class="verified">آخر تحقق: {VERIFIED}</span>
</header>

<main>
  <p class="what">{d['what']}</p>

  <section>
    <h2>الثمن</h2>
    <div class="rows">{prices}
    </div>
  </section>

  <section>
    <h2>واش كتتعمر أونلاين؟</h2>{online_block}
  </section>

  <section>
    <h2>المدة</h2>
    <p class="duration">{d['duration']}</p>{caveat}
  </section>{tips}{video}
</main>
<footer class="site">
  <p class="footnote">المصادر: {srcs}</p>
  <p class="footnote">{DISCLAIMER}</p>
  <nav class="footlinks">
    <a href="index.html">الفهرس</a>
    <a href="sources.html">المصادر</a>
    <a href="privacy.html">سياسة الخصوصية</a>
    <a href="{CHANNEL}" target="_blank" rel="noopener">قناة يوتيوب</a>
  </nav>
  <p class="footnote dim">آخر تحقق ديال هاد الوثيقة: {ar_date(d['verifiedOn'])}</p>
</footer>
"""
    return HEAD.format(title=f"{d['name']} · بلا صف", desc=d["tagline"], root="") + body + FOOT


# ---------------------------------------------------------------- sources
def build_sources():
    portals = "".join(
        f'\n    <li><a href="{s["url"]}" target="_blank" rel="noopener">{s["name"]}</a>'
        f'<span class="dom" dir="ltr">{s["url"].replace("https://", "")}</span></li>'
        for s in DATA["meta"]["sources"])
    body = f"""
<header class="top">
  <div class="brand">
    <a class="back" href="index.html">→ رجع للفهرس</a>
    <h1>المصادر</h1>
  </div>
  <span class="verified">آخر تحقق: {VERIFIED}</span>
</header>

<main>
  <p class="what">كل معلومة فهاد الموقع كتجي من هاد المصادر الرسمية، ومن الحلقات ديال القناة.</p>

  <section>
    <h2>البوابات الرسمية</h2>
    <ul class="portals">{portals}
    </ul>
  </section>

  <section>
    <h2>القناة</h2>
    <p class="note">الحلقات كتشرح كل وثيقة خطوة بخطوة.</p>
    <a class="btn" href="{CHANNEL}" target="_blank" rel="noopener">قناة بلا صف على يوتيوب</a>
  </section>

  <section>
    <h2>تنبيه</h2>
    <p class="what">{DISCLAIMER}</p>
    <p class="what">هاد الموقع ماشي تابع لأي إدارة، ولا لأي جهة رسمية. هو دليل ديال القناة، وكتلقى فيه غير المعلومات اللي تحققات.</p>
    <p class="what">الموقع ما كيديرش الطلبات عليك، وما كيخلصش عليك، وما كيرسلش معلوماتك لأي جهة.</p>
  </section>

  <p class="footnote dim">آخر تحقق: {VERIFIED}</p>
</main>
{footer('')}
"""
    return HEAD.format(title="المصادر · بلا صف", desc="المصادر الرسمية والقناة.", root="") + body + FOOT


# ---------------------------------------------------------------- privacy
def build_privacy():
    body = f"""
<header class="top">
  <div class="brand">
    <a class="back" href="index.html">→ رجع للفهرس</a>
    <h1>سياسة الخصوصية</h1>
  </div>
  <span class="verified">آخر تحديث: {VERIFIED}</span>
</header>

<main>
  <p class="lead">باختصار: موقع «بلا صف» لا يجمع أي بيانات شخصية، ولا يضع أي كوكيز، ولا يستعمل أي إحصائيات ولا إعلانات. كل ما يظهر في الموقع يأتي معه.</p>

  <h2>1. ما نجمعه</h2>
  <p>لا شيء. لا حساب، ولا اسم، ولا بريد إلكتروني، ولا رقم هاتف، ولا موقع جغرافي، ولا جهات اتصال، ولا معرّف الجهاز، ولا معرّف الإعلانات، ولا إحصائيات استعمال، ولا تقارير أعطال.</p>

  <h2>2. ما يُخزَّن على جهازك</h2>
  <p>الموقع لا يحفظ سجل بحث، ولا مفضلات، ولا أي ملف شخصي، ولا يضع كوكيز. محتوى الدليل (أسماء الوثائق، الأثمان، المدد، النصائح، والروابط الرسمية) جزء من صفحات الموقع وليس معطيات عنك. إذا مسحت بيانات المتصفح، ما كاين شي حاجة ديالك كتزول، حيت ما كاين شي حاجة محفوظة.</p>

  <h2>3. الاستضافة والروابط الخارجية</h2>
  <p>الموقع صفحات ثابتة، مستضافة على GitHub Pages. بحال أي استضافة، الخادم كيقدر يسجل معطيات تقنية ديال الاتصال (بحال عنوان IP ونوع المتصفح) فسجلاته، وهادشي خارج عن الموقع وخاضع لسياسة GitHub.</p>
  <p>الموقع ما كيديرش اتصال بأي خدمة أخرى من تلقاء نفسه. عندما تضغط على رابط (بوابة رسمية أو حلقة على يوتيوب)، يُفتح الرابط في متصفحك أو في تطبيق يوتيوب. تلك الخدمات لها سياسات خصوصية خاصة بها، وقد تجمع بيانات وفق شروطها. الموقع لا يعرّفك لديها ولا يمرّر لها أي معطى عنك.</p>

  <h2>4. الملفات اللي كتحمل</h2>
  <p>نماذج الطلبات كتتحمل مباشرة من الموقع إلى جهازك. الموقع ما كيعرفش واش حملتي شي نموذج، وما كيوصلو حتى معلومة على الملفات اللي كتحمل.</p>

  <h2>5. الأطفال</h2>
  <p>بما أن الموقع لا يجمع أي بيانات، فهو مناسب لجميع الأعمار.</p>

  <h2>6. التغييرات</h2>
  <p>إذا تغيّر شيء في المستقبل (مثلاً إضافة إحصائيات استعمال)، سنحدّث هذه السياسة ونغيّر تاريخ آخر تحديث قبل نشر التغيير.</p>

  <h2>7. التواصل</h2>
  <p>لأي سؤال حول هذه السياسة، كتب لنا فتعليقات القناة: <a href="{CHANNEL}" target="_blank" rel="noopener">قناة بلا صف على يوتيوب</a>.</p>

  <hr class="sep">

  <section class="fr" lang="fr" dir="ltr">
    <h2>Politique de confidentialité · Bla Saf</h2>
    <p class="lead">En bref : le site Bla Saf ne collecte aucune donnée personnelle, n'utilise aucun cookie et n'intègre ni statistiques ni publicité.</p>
    <h2>1. Ce que nous collectons</h2>
    <p>Rien. Pas de compte, pas de nom, pas d'adresse e-mail, pas de numéro de téléphone, pas de position géographique, pas de contacts, pas d'identifiant d'appareil, pas d'identifiant publicitaire, pas de statistiques d'usage, pas de rapports de plantage.</p>
    <h2>2. Ce qui est stocké sur votre appareil</h2>
    <p>Le site ne conserve aucun historique de recherche, aucun favori, aucun profil et ne dépose aucun cookie. Le contenu du guide fait partie des pages et ne constitue pas des données vous concernant.</p>
    <h2>3. Hébergement et liens externes</h2>
    <p>Le site est composé de pages statiques hébergées sur GitHub Pages. Comme tout hébergeur, le serveur peut enregistrer des données techniques de connexion (adresse IP, type de navigateur) dans ses journaux ; cela échappe au site et relève de la politique de GitHub.</p>
    <p>Le site n'appelle aucun autre service de lui-même. Lorsque vous touchez un lien (portail officiel ou épisode YouTube), il s'ouvre dans votre navigateur ou dans l'application YouTube. Ces services ont leurs propres politiques de confidentialité. Le site ne vous identifie pas auprès d'eux et ne leur transmet aucune donnée vous concernant.</p>
    <h2>4. Fichiers téléchargés</h2>
    <p>Les modèles de demandes se téléchargent directement depuis le site vers votre appareil. Le site ne sait pas si vous avez téléchargé un modèle et ne reçoit aucune information à ce sujet.</p>
    <h2>5. Enfants</h2>
    <p>Le site ne collectant aucune donnée, il convient à tous les âges.</p>
    <h2>6. Modifications</h2>
    <p>Si quelque chose change à l'avenir, cette politique sera mise à jour et la date de dernière mise à jour changée avant la publication du changement.</p>
    <h2>7. Contact</h2>
    <p>Pour toute question sur cette politique, écrivez-nous dans les commentaires de la chaîne : <a href="{CHANNEL}" target="_blank" rel="noopener">chaîne Bla Saf sur YouTube</a>.</p>
  </section>

  <p class="footnote dim">بلا صف · Bla Saf · 2026</p>
</main>
{footer('')}
"""
    return HEAD.format(title="سياسة الخصوصية · بلا صف", desc="سياسة الخصوصية لموقع بلا صف.", root="") + body + FOOT


CSS = r"""
:root{
  --navy:#091220; --navy2:#0e1c2f; --navy3:#14273f;
  --gold:#f5b942; --ink:#e9edf3; --dim:#a9b4c4;
  --line:rgba(245,185,66,.22);
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--navy); color:var(--ink);
  font-family:"Noto Sans Arabic","SF Arabic","Geeza Pro","Segoe UI",Tahoma,system-ui,-apple-system,sans-serif;
  font-size:17px; line-height:1.8; overflow-wrap:break-word;
}
[hidden]{display:none!important}
a{color:var(--gold); text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:720px; margin:0 auto; padding:16px 16px 36px}

header.top{
  display:flex; flex-direction:column; gap:10px;
  padding:6px 0 16px; border-bottom:1px solid var(--line); margin-bottom:18px;
}
.brand h1{
  font-family:"Noto Kufi Arabic","Noto Sans Arabic",system-ui,sans-serif;
  font-size:26px; line-height:1.4; margin:0; color:var(--gold); font-weight:700;
}
.brand p{margin:4px 0 0; color:var(--dim); font-size:15px}
.back{display:inline-block; font-size:14px; color:var(--dim); margin-bottom:6px}
.back:hover{color:var(--gold); text-decoration:none}
.verified{
  align-self:flex-start; font-size:13px; color:var(--gold);
  border:1px solid var(--line); border-radius:999px; padding:3px 12px;
  background:rgba(245,185,66,.07); white-space:nowrap;
}

/* search */
.search{display:flex; gap:8px; align-items:center; margin-bottom:18px}
.search input{
  flex:1 1 auto; min-width:0; width:100%;
  background:var(--navy2); color:var(--ink);
  border:1px solid rgba(169,180,196,.25); border-radius:12px;
  padding:12px 14px; font-size:16px; font-family:inherit;
}
.search input::placeholder{color:#7d8899}
.search input:focus{outline:none; border-color:var(--gold)}

/* cards */
#cards{display:flex; flex-direction:column; gap:12px}
.card{
  display:block; background:var(--navy2); color:inherit;
  border:1px solid rgba(169,180,196,.16); border-radius:14px;
  padding:16px; transition:border-color .15s;
}
.card:hover{border-color:var(--gold); text-decoration:none}
.card h2{font-size:19px; margin:0 0 6px; color:#fff; font-weight:700; line-height:1.5}
.card .tag{margin:0 0 12px; color:var(--dim); font-size:15px}
.chips{display:flex; flex-wrap:wrap; gap:8px}
.chip{
  display:inline-block; font-size:13px; line-height:1;
  padding:7px 11px; border-radius:999px; white-space:nowrap;
  border:1px solid rgba(169,180,196,.22); color:var(--ink);
}
.chip.price{background:rgba(245,185,66,.13); border-color:rgba(245,185,66,.4); color:var(--gold)}
.chip.gold{background:var(--gold); border-color:var(--gold); color:#091220; font-weight:700}
.chip.grey{background:rgba(169,180,196,.12); color:var(--dim)}
.chip.toggle{
  cursor:pointer; font-family:inherit; background:var(--navy2);
  border:1px solid rgba(169,180,196,.25); color:var(--dim); flex:0 0 auto;
  padding:11px 13px; font-size:14px;
}
.chip.toggle[aria-pressed="true"]{background:var(--gold); border-color:var(--gold); color:#091220; font-weight:700}
.empty{color:var(--dim); font-size:15px; margin:14px 0}

/* sections */
section{margin:26px 0}
h2{font-size:19px; margin:0 0 10px; color:var(--gold); font-weight:700; line-height:1.5}
.note{color:var(--dim); font-size:15px; margin:0 0 12px}
.what{font-size:16px; margin:0 0 8px}

/* coming soon */
.soonlist{list-style:none; margin:0; padding:0; display:flex; flex-wrap:wrap; gap:8px}
.soonlist li{
  color:var(--dim); font-size:14px; padding:7px 12px; border-radius:999px;
  background:rgba(169,180,196,.07); border:1px dashed rgba(169,180,196,.22);
}

/* forms */
.forms{border-top:1px solid var(--line); padding-top:22px}
.form-row{
  background:var(--navy2); border:1px solid rgba(169,180,196,.16);
  border-radius:14px; padding:14px; margin-bottom:12px;
}
.form-head h3{font-size:17px; margin:0 0 4px; color:#fff; font-weight:700}
.form-head p{margin:0 0 12px; color:var(--dim); font-size:14px}
.dl{display:flex; gap:8px; flex-wrap:wrap}
.dl .btn{flex:1 1 130px; justify-content:center}

/* buttons */
.btn{
  display:inline-flex; align-items:center; justify-content:center;
  background:var(--gold); color:#091220; font-weight:700; font-size:15px;
  padding:12px 18px; border-radius:12px; border:1px solid var(--gold);
  min-height:46px;
}
.btn:hover{text-decoration:none; filter:brightness(1.07)}
.btn.ghost{background:transparent; color:var(--gold); border-color:rgba(245,185,66,.55)}
.btn.wide{display:flex; width:100%; margin:10px 0 4px}

/* document page */
.rows{display:flex; flex-direction:column; gap:10px}
.row{background:var(--navy2); border:1px solid rgba(169,180,196,.14); border-radius:12px; padding:12px 14px}
.rowmain{display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap}
.rowmain .k{color:var(--dim); font-size:15px}
.rowmain .v{font-weight:700; color:#fff; font-size:16px}
.pnote{margin:8px 0 0; color:var(--dim); font-size:14px; line-height:1.7}
.answer{font-weight:700; margin:0 0 8px; font-size:17px}
.answer.yes{color:#5fd08a}
.answer.no{color:var(--dim)}
.portal{
  font-size:14px; color:var(--gold); background:rgba(245,185,66,.08);
  border:1px solid var(--line); border-radius:10px; padding:8px 12px;
  margin:0 0 6px; text-align:left; overflow-wrap:anywhere;
}
ul.notes, ul.tips{margin:12px 0 0; padding-inline-start:20px; color:var(--ink); font-size:15px}
ul.notes li, ul.tips li{margin-bottom:8px}
.duration{font-size:16px; margin:0}

/* sources */
ul.portals{list-style:none; margin:0; padding:0}
ul.portals li{
  background:var(--navy2); border:1px solid rgba(169,180,196,.14); border-radius:12px;
  padding:12px 14px; margin-bottom:10px; display:flex; flex-direction:column; gap:2px;
}
ul.portals .dom{font-size:13px; color:var(--dim); text-align:left; overflow-wrap:anywhere}

/* privacy */
.lead{
  background:var(--navy2); border-inline-start:4px solid var(--gold);
  padding:14px 16px; border-radius:10px; margin:0 0 18px; font-size:16px;
}
main h2{margin-top:24px}
main p{font-size:16px}
.sep{border:0; border-top:1px solid var(--line); margin:32px 0}
section.fr{direction:ltr; text-align:left}
section.fr h2{color:var(--gold)}

/* footer */
footer.site{
  border-top:1px solid var(--line); margin-top:30px; padding-top:18px;
}
.footlinks{display:flex; flex-wrap:wrap; gap:8px 18px; margin-bottom:12px}
.footlinks a{font-size:15px}
.footnote{color:var(--dim); font-size:13px; line-height:1.7; margin:6px 0; overflow-wrap:anywhere}
.footnote.dim{color:#7d8899}

/* procedure page */
.notice{
  background:rgba(245,185,66,.08); border:1px solid var(--line);
  border-inline-start:4px solid var(--gold); border-radius:12px;
  padding:14px 16px; margin:0 0 20px; font-size:15px; line-height:1.8;
}
.steps{list-style:none; margin:0; padding:0; counter-reset:s}
.steps li{
  position:relative; padding-inline-start:36px; margin:0 0 14px;
  counter-increment:s; font-size:15px; line-height:1.8;
}
.steps li::before{
  content:counter(s); position:absolute; inset-inline-start:0; top:2px;
  width:24px; height:24px; border-radius:50%; line-height:1;
  background:rgba(245,185,66,.14); border:1px solid var(--line); color:var(--gold);
  font-size:13px; font-weight:700; display:flex; align-items:center; justify-content:center;
}
.steps li b{color:#fff; font-weight:700}
.steps li .ref{display:block; font-size:13px; color:var(--dim); margin-top:3px}
.model{
  background:var(--navy2); border:1px solid rgba(169,180,196,.16); border-radius:14px;
  padding:16px; margin:0; white-space:pre-wrap; overflow-wrap:break-word;
  font-family:inherit; font-size:15px; line-height:1.95; color:var(--ink);
}

@media (min-width:560px){
  .wrap{padding:26px 24px 48px}
  .brand h1{font-size:30px}
  header.top{flex-direction:row; align-items:flex-start; justify-content:space-between}
  .verified{align-self:flex-start; margin-top:6px}
  .card{padding:18px}
}
"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#091220"/>
<rect x="14" y="16" width="36" height="5" rx="2.5" fill="#f5b942"/>
<rect x="14" y="28" width="36" height="5" rx="2.5" fill="#f5b942" opacity=".65"/>
<rect x="14" y="40" width="22" height="5" rx="2.5" fill="#f5b942" opacity=".4"/>
</svg>
"""

README = """# بلا صف · Bla Saf (beta)

Site statique du guide « بلا صف » : documents administratifs marocains, prix, délais, et modèles de demandes à télécharger (Word + PDF).

- HTML/CSS/JS pur, aucune dépendance, aucun appel réseau à l'exécution.
- Contenu vérifié le 22 décembre 2026 (`data.json`).
- Formulaires : `assets/forms/` (.docx et .pdf).

Publié avec GitHub Pages depuis la branche `main`.
"""


# ---------------------------------------------------------------- procedure page
def build_procedure(p):
    def ul(items, cls="notes"):
        out = []
        for it in items:
            if isinstance(it, dict):
                body = f"<b>{it['t']}</b>" + (f" {it['d']}" if it.get("d") else "")
                if it.get("ref"):
                    body += f'<span class="ref">{it["ref"]}</span>'
                out.append(f"<li>{body}</li>")
            else:
                out.append(f"<li>{it}</li>")
        return f'<ul class="{cls}">' + "".join(out) + "</ul>"

    what = "".join(f'<p class="what">{w}</p>' for w in p["what"])

    docs = p["documents"]
    doc_block = f"""
  <section>
    <h2>الوثائق اللي كتحضر قبل ما تودع</h2>
    <p class="note">{docs['intro']}</p>
    {ul(docs['items'])}
    <p class="pnote">{docs['note']}</p>
  </section>"""

    where = p["where"]
    where_items = "".join(f"<li>{o}</li>" for o in where["order"])
    where_block = f"""
  <section>
    <h2>فين كتودع الطلب</h2>
    <p class="note">{where['text']}</p>
    <ol class="steps wherelist">{where_items}</ol>
  </section>"""

    m = p["model"]
    model_body = "\n".join(m["body"])
    model_block = f"""
  <section>
    <h2>{m['title']}</h2>
    <p class="note">{m['intro']}</p>
    <pre class="model">{model_body}</pre>
    <p class="pnote">{m['note']}</p>
  </section>"""

    steps_block = f"""
  <section>
    <h2>شنو كيوقع من بعد، بالترتيب</h2>
    {ul(p['steps'], 'steps')}
  </section>"""

    routes = p["routes"]
    routes_block = f"""
  <section>
    <h2>{routes['title']}</h2>
    <p class="note">{routes['intro']}</p>
    {ul(routes['items'])}
  </section>"""

    dur = p["duration"]
    dur_block = f"""
  <section>
    <h2>{dur['title']}</h2>
    <p class="note">{dur['text']}</p>
    {ul(dur['items'])}
  </section>"""

    miss = p["missing"]
    miss_block = f"""
  <section>
    <h2>{miss['title']}</h2>
    <p class="what">{miss['text']}</p>
  </section>"""

    srcs = "".join(
        f'<li><a href="{s["url"]}" target="_blank" rel="noopener">{s["name"]}</a>'
        f'<span class="dom" dir="ltr">{s["url"].split("//")[1].split("/")[0]}</span></li>'
        for s in p["sources"])

    body = f"""
<header class="top">
  <div class="brand">
    <a class="back" href="index.html">→ رجع للفهرس</a>
    <h1>{p['name']}</h1>
  </div>
  <span class="verified">آخر تحقق: {VERIFIED}</span>
</header>

<main>
  <p class="notice">{p['notice']}</p>

  {what}
  {doc_block}
  {where_block}
  {model_block}
  {steps_block}
  {routes_block}
  {dur_block}
  {miss_block}

  <section>
    <h2>المصادر</h2>
    <ul class="portals">{srcs}</ul>
    <p class="pnote">{p['legal']}</p>
  </section>
</main>
<footer class="site">
  <p class="footnote">{DISCLAIMER}</p>
  <nav class="footlinks">
    <a href="index.html">الفهرس</a>
    <a href="sources.html">المصادر</a>
    <a href="privacy.html">سياسة الخصوصية</a>
    <a href="{CHANNEL}" target="_blank" rel="noopener">قناة يوتيوب</a>
  </nav>
  <p class="footnote dim">آخر تحقق ديال هاد الصفحة: {ar_date(p['verifiedOn'])}</p>
</footer>
"""
    return HEAD.format(title=f"{p['name']} · بلا صف", desc=p["tagline"], root="") + body + FOOT


def pwa_assets():
    """Everything the service worker must hold so the site opens offline."""
    pages = (["index.html"] + [d["id"] + ".html" for d in DOCS]
             + [p["id"] + ".html" for p in PROCS] + ["sources.html", "privacy.html"])
    forms = []
    fdir = os.path.join(ROOT, "assets", "forms")
    if os.path.isdir(fdir):
        forms = sorted("assets/forms/" + f for f in os.listdir(fdir) if not f.startswith("."))
    return (
        ["./"]
        + pages
        + [
            "manifest.webmanifest",
            "assets/style.css",
            "assets/favicon.svg",
            "assets/data.json",
            "assets/icons/icon-192.png",
            "assets/icons/icon-512.png",
            "assets/icons/maskable-512.png",
            "assets/icons/apple-touch-icon-180.png",
        ]
        + forms
    )


def build_manifest():
    manifest = {
        "id": "./",
        "name": "بلا صف",
        "short_name": "بلا صف",
        "description": "شنو هي الوثيقة الإدارية، بشحال، وفين كتتعمر أونلاين. مع نماذج جاهزة للتحميل.",
        "lang": "ar",
        "dir": "rtl",
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#091220",
        "theme_color": "#091220",
        "categories": ["productivity", "education"],
        "icons": [
            {"src": "assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "assets/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def build_sw(cache_name, assets):
    listing = ",\n  ".join(json.dumps(a, ensure_ascii=False) for a in assets)
    return f'''// بلا صف · service worker. Only same-origin requests; nothing external.
const CACHE = {json.dumps(cache_name)};
const ASSETS = [
  {listing}
];

self.addEventListener('install', (event) => {{
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
}});

self.addEventListener('activate', (event) => {{
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
}});

self.addEventListener('fetch', (event) => {{
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  event.respondWith((async () => {{
    const cache = await caches.open(CACHE);
    const cached = await cache.match(req, {{ ignoreSearch: true }});
    if (cached) return cached;
    try {{
      const res = await fetch(req);
      if (res && res.status === 200 && res.type === 'basic') cache.put(req, res.clone());
      return res;
    }} catch (err) {{
      if (req.mode === 'navigate') {{
        const fallback = await cache.match('./index.html');
        if (fallback) return fallback;
      }}
      return new Response('', {{ status: 504, statusText: 'offline' }});
    }}
  }})());
}});
'''


def main():
    os.makedirs(os.path.join(ROOT, "assets", "forms"), exist_ok=True)
    open(os.path.join(ROOT, "assets", "style.css"), "w", encoding="utf-8").write(CSS)
    open(os.path.join(ROOT, "assets", "favicon.svg"), "w", encoding="utf-8").write(FAVICON)
    shutil.copyfile(os.path.join(ROOT, "data.json"), os.path.join(ROOT, "assets", "data.json"))
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(build_index())
    for d in DOCS:
        open(os.path.join(ROOT, d["id"] + ".html"), "w", encoding="utf-8").write(build_doc(d))
    for p in PROCS:
        open(os.path.join(ROOT, p["id"] + ".html"), "w", encoding="utf-8").write(build_procedure(p))
    open(os.path.join(ROOT, "sources.html"), "w", encoding="utf-8").write(build_sources())
    open(os.path.join(ROOT, "privacy.html"), "w", encoding="utf-8").write(build_privacy())
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(README)
    open(os.path.join(ROOT, ".nojekyll"), "w", encoding="utf-8").write("")

    # PWA: manifest, icons, service worker. The cache name follows the content,
    # so every rebuild makes browsers pick up the new version.
    assets = pwa_assets()
    manifest = build_manifest()
    open(os.path.join(ROOT, "manifest.webmanifest"), "w", encoding="utf-8").write(manifest)
    h = hashlib.sha256()
    for rel in assets:
        p = os.path.join(ROOT, rel.lstrip("./"))
        if os.path.isfile(p):
            h.update(open(p, "rb").read())
    h.update(manifest.encode("utf-8"))
    cache_name = "bla-saf-" + h.hexdigest()[:10]
    open(os.path.join(ROOT, "sw.js"), "w", encoding="utf-8").write(build_sw(cache_name, assets))
    print("cache:", cache_name, "| precached:", len(assets))
    print("built:", sorted(os.listdir(ROOT)))


if __name__ == "__main__":
    main()
