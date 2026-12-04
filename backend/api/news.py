"""农事新闻：抓取公开列表页并缓存，失败时回退到已核对的静态稿件。"""
import json
import re
import time
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

from fastapi import APIRouter

router = APIRouter()

STATIC_FILE = Path(__file__).resolve().parents[2] / "frontend" / "src" / "data" / "agriNews.json"
CACHE_SECONDS = 6 * 60 * 60
TIMEOUT = 8

LIST_PAGES = (
    ("https://www.moa.gov.cn/xw/zwdt/", "农业农村部"),
    ("https://www.agri.cn/sc/zxjc/zwbch/", "中国农业农村信息网"),
)

ANCHOR_RE = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
DATE_RE = re.compile(r"t(20\d{2})(\d{2})(\d{2})_")
TOPIC_RE = re.compile(r"病虫|植保|防治|小麦|水稻|玉米|稻|田管|油菜|监测|预报|防控")

_cache = {"at": 0.0, "items": None}


def load_static_items():
    try:
        data = json.loads(STATIC_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    items = data.get("items") if isinstance(data, dict) else data
    if not isinstance(items, list):
        return []
    cleaned = []
    for item in items:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        url = str(item.get("url") or "").strip()
        if not title or not url.startswith("http"):
            continue
        cleaned.append({
            "title": title,
            "date": str(item.get("date") or "").strip(),
            "source": str(item.get("source") or "").strip(),
            "url": url,
        })
    return cleaned


def parse_list_html(html: str, page_url: str, source: str):
    items = []
    seen = set()
    for href, inner in ANCHOR_RE.findall(html or ""):
        title = re.sub(r"<[^>]+>", "", inner)
        title = re.sub(r"\s+", " ", title).replace("&gt;", "").replace("&amp;", "&").strip()
        title = re.sub(r"^中国农业农村信息网_", "", title)
        if len(title) < 8 or title.startswith("更多"):
            continue
        url = urljoin(page_url, href).split("#")[0]
        matched = DATE_RE.search(url)
        if not matched:
            continue
        if "moa.gov.cn/xw/" not in url and "agri.cn/" not in url:
            continue
        if url in seen:
            continue
        seen.add(url)
        items.append({
            "title": title,
            "date": f"{matched.group(1)}-{matched.group(2)}-{matched.group(3)}",
            "source": source,
            "url": url,
        })
    return items


def _fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; TiananNews/1.0)",
        "Accept": "text/html",
    })
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read(400_000)
        charset = resp.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="ignore")


def fetch_live_items():
    found = []
    for page_url, source in LIST_PAGES:
        try:
            html = _fetch(page_url)
        except Exception:
            continue
        found.extend(parse_list_html(html, page_url, source))
    topical = [item for item in found if TOPIC_RE.search(item["title"])]
    chosen = topical or found
    chosen.sort(key=lambda item: item["date"], reverse=True)
    deduped = []
    seen = set()
    for item in chosen:
        if item["url"] in seen:
            continue
        seen.add(item["url"])
        deduped.append(item)
        if len(deduped) >= 8:
            break
    return deduped


def news_payload(now=None):
    now = time.time() if now is None else now
    cached = _cache["items"]
    if cached and now - _cache["at"] < CACHE_SECONDS:
        return {"origin": "live", "items": cached}
    live = fetch_live_items()
    if len(live) >= 3:
        _cache["at"] = now
        _cache["items"] = live
        return {"origin": "live", "items": live}
    return {"origin": "static", "items": load_static_items()}


@router.get("/api/news")
async def get_news():
    payload = news_payload()
    return {"code": 200, "data": payload}
