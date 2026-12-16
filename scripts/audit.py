#!/usr/bin/env python3
"""Audit phx.fan dist/ and worker against the domain-for-sale cleanup standard. Run after npm run build."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DIST = os.path.join(ROOT, "dist")
MAILTO = "mailto:sales@desertrich.com?subject=Offer%3A%20phx.fan"
FAIL = []


def fail(msg):
    FAIL.append(msg)


def rd(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


pages = sorted(
    os.path.relpath(os.path.join(r, f), DIST)
    for r, _, fs in os.walk(DIST)
    for f in fs
    if f.endswith(".html")
)

REQUIRED = [
    "Serious offers considered",
    "illustrative concept preview",
    "not an operating business",
    "offers no services",
    "unaffiliated with",
    "domain-only sale",
    "an escrow provider chosen by buyer and seller",
    "© 2026 phx.fan. All rights reserved.",
]

BANNED = [
    (r"\$\s?\d|\bUSD\b|asking (price|\$)|100,000|100000|\bprice[ds]?\b|\bpricing\b|budget range", "price language"),
    (r"escrow\.com", "Escrow.com"),
    (r"most valuable|five[- ]star|certified|award[- ]winning|#1\b|top[- ]rated|best in|\bultimate\b|world's largest|unmatched", "banned superlative"),
    (r"desertrich\.properties|desert rich|gutierrez|\beric\b", "personal/brand name"),
    (r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b", "phone"),
    (
        r"cactus league|\bmlb\b|\bnba\b|\bnfl\b|\bwnba\b|phoenix suns|diamondbacks|cardinals|mercury|sun devils|arizona state|state farm stadium|chase field|footprint center",
        "third-party team/league/venue/university mark",
    ),
    (r"testimonial|aggregateRating|\"review\"|FAQPage", "fake proof/banned schema"),
    (r"imagedelivery\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|font-awesome", "external CDN/image dependency"),
    (r'name="keywords"', "meta keywords"),
    (r"\{\{|TODO|lorem ipsum|example\.com", "placeholder"),
]

PRICE_KEYS = {
    "price",
    "pricespecification",
    "pricecurrency",
    "pricevaliduntil",
    "lowprice",
    "highprice",
    "shippingdetails",
    "aggregaterating",
    "review",
}


def walk(obj, hits):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in PRICE_KEYS:
                hits.append(k)
            walk(v, hits)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, hits)


want = ["index.html", "404.html", "legal/index.html"]
for w in want:
    if w not in pages:
        fail(f"missing {w}")

for rel in pages:
    h = rd(os.path.join(DIST, rel))
    flat = re.sub(r"\s+", " ", h)
    for need in REQUIRED:
        if need.lower() not in flat.lower():
            fail(f"{rel}: missing {need!r}")
    for pat, label in BANNED:
        m = re.search(pat, flat, re.I)
        if m:
            fail(f"{rel}: {label} -> {m.group(0)!r}")
    mt = {x.replace("&amp;", "&") for x in re.findall(r'mailto:[^"\'\s>]*', h)}
    if mt != {MAILTO}:
        fail(f"{rel}: mailto set {mt}")
    if re.search(r"<(form|input|select|textarea)\b", h, re.I):
        fail(f"{rel}: form control")
    for tag in re.findall(r"<script\b[^>]*>", h, re.I):
        if "application/ld+json" not in tag and "src=" not in tag:
            fail(f"{rel}: inline script {tag}")
        m = re.search(r'src="([^"]+)"', tag)
        if m and not m.group(1).startswith("/"):
            fail(f"{rel}: external script {m.group(1)}")
    if re.search(r"<link[^>]+stylesheet[^>]+https?://", h):
        fail(f"{rel}: external stylesheet")
    ok = False
    for b in re.findall(r'<script type="application/ld\+json">(.*?)<\/script>', h, re.S):
        d = json.loads(b)
        hits = []
        walk(d, hits)
        if hits:
            fail(f"{rel}: JSON-LD keys {hits}")
        if d.get("@type") == "Product" and d.get("offers", {}).get("@type") == "Offer":
            ok = True
    if not ok:
        fail(f"{rel}: Product/Offer JSON-LD missing")
    if 'property="og:image"' not in h:
        fail(f"{rel}: og:image missing")
    if 'href="/favicon.svg"' not in h:
        fail(f"{rel}: favicon link missing")

home = rd(os.path.join(DIST, "index.html"))
if "/logo-phx-fan.svg" not in home:
    fail("home: logo image missing")
if "pulse-arc" not in home:
    fail("home: animated signal band missing")

llms = rd(os.path.join(DIST, "llms.txt"))
for pat, label in BANNED[:7]:
    if re.search(pat, llms, re.I):
        fail(f"llms.txt: {label}")
if "Serious offers considered" not in llms:
    fail("llms.txt: offer line missing")

manifest = rd(os.path.join(DIST, "manifest.webmanifest"))
for pat, label in BANNED[:2]:
    if re.search(pat, manifest, re.I):
        fail(f"manifest.webmanifest: {label}")

if "Sitemap:" not in rd(os.path.join(DIST, "robots.txt")):
    fail("robots.txt: Sitemap missing")
if not os.path.exists(os.path.join(DIST, "sitemap-index.xml")):
    fail("sitemap-index.xml missing")
if not os.path.exists(os.path.join(DIST, "og.png")):
    fail("og.png missing")
if not os.path.exists(os.path.join(DIST, "apple-touch-icon.png")):
    fail("apple-touch-icon.png missing")

wk = rd(os.path.join(ROOT, "src", "worker.ts"))
for s in [
    "'X-Frame-Options': 'DENY'",
    "'X-Content-Type-Options': 'nosniff'",
    "'Referrer-Policy': 'strict-origin-when-cross-origin'",
    "max-age=31536000; includeSubDomains",
    "default-src 'self'",
    "frame-ancestors 'none'",
    "form-action 'none'",
    "object-src 'none'",
]:
    if s not in wk:
        fail(f"worker missing {s}")
if "preload" in wk.replace('rel="preload"', ""):
    fail("worker: HSTS preload present")
for p in ["/privacy", "/terms", "/glossary", "/about", "/contact"]:
    if f"'{p}'" not in wk:
        fail(f"worker: redirect {p} missing")

hdrs = rd(os.path.join(DIST, "_headers"))
if "preload" in hdrs:
    fail("_headers: HSTS preload present")

print(f"Audited {len(pages)} pages")
for f in FAIL:
    print("FAIL:", f)
print(f"{len(FAIL)} failures")
sys.exit(1 if FAIL else 0)
