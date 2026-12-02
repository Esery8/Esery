import os
import hashlib, os, ssl, time, urllib.request, urllib.parse, http.cookiejar, gzip, zlib
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
S = (os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
_ca = os.environ.get("SSL_CERT_FILE")
_ctx = ssl.create_default_context(cafile=_ca if _ca and os.path.exists(_ca) else None)
def opener(jar=None):
    hs = [urllib.request.HTTPSHandler(context=_ctx)]
    if jar is not None:
        hs.append(urllib.request.HTTPCookieProcessor(jar))
    return urllib.request.build_opener(*hs)
_default = opener()
def fetch(url, cache_dir, data=None, op=None, delay=0.35, retries=4, force=False, headers=None, key=None, enc=None):
    os.makedirs(cache_dir, exist_ok=True)
    k = key or hashlib.sha1((url + "|" + (data.decode() if isinstance(data, bytes) else str(data))).encode()).hexdigest()[:20]
    p = os.path.join(cache_dir, k + ".html")
    if os.path.exists(p) and not force:
        return open(p, encoding="utf-8", errors="replace").read()
    last = None
    for a in range(retries):
        try:
            h = {"User-Agent": UA, "Accept-Language": "ja,en;q=0.8", "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8"}
            if headers: h.update(headers)
            req = urllib.request.Request(url, data=data, headers=h)
            with (op or _default).open(req, timeout=60) as r:
                raw = r.read()
                ce = r.headers.get("Content-Encoding", "")
                if ce == "gzip": raw = gzip.decompress(raw)
                elif ce == "deflate": raw = zlib.decompress(raw)
                ct = r.headers.get("Content-Type", "")
            e = enc
            if not e:
                e = "utf-8"
                low = ct.lower()
                for cand in ("shift_jis", "shift-jis", "euc-jp", "windows-31j", "cp932"):
                    if cand in low: e = "cp932" if "euc" not in cand else "euc-jp"
                head = raw[:3000].lower()
                if b"shift_jis" in head or b"shift-jis" in head or b"windows-31j" in head: e = "cp932"
                elif b"euc-jp" in head: e = "euc-jp"
            txt = raw.decode(e, errors="replace")
            with open(p, "w", encoding="utf-8") as f: f.write(txt)
            time.sleep(delay)
            return txt
        except Exception as ex:
            last = ex
            time.sleep(1.5 * (a + 1))
    raise RuntimeError(f"fetch failed {url}: {last}")
