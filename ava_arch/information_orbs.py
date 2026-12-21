"""Local persistence and dashboard for editable information orbs."""

from __future__ import annotations

import html
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from typing import Iterable

from pydantic import BaseModel, Field


SERIAL_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
MAX_ORB_DATA_SIZE = 20_000


class OrbCreate(BaseModel):
    serial: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    module: str = Field(default="AVA", max_length=120)
    content: str = Field(default="", max_length=20_000)
    tags: list[str] = Field(default_factory=list, max_length=50)
    links: list[str] = Field(default_factory=list, max_length=100)


class OrbMerge(BaseModel):
    source_serial: str = Field(min_length=1, max_length=64)


class LiveOrbUpdate(BaseModel):
    sn: str = Field(min_length=1, max_length=64)
    newData: dict[str, object]
    linkTo: str | None = Field(default=None, max_length=64)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_seed() -> list[dict]:
    modules = [
        ("01610-0001", "AVA", "🧮"),
        ("01610-0002", "AVE", "🔐"),
        ("01610-0003", "LEA", "🧬"),
        ("01610-0004", "NEURO", "🧠"),
        ("01610-0005", "JARVIS", "🤖"),
        ("01610-0006", "SOPHIA", "💬"),
        ("01610-0007", "QUANTUM", "⚛️"),
        ("01610-0008", "GHZ-37D", "♾️"),
        ("01610-0009", "TANGLE", "🕸️"),
        ("01610-0010", "VIV", "🌐"),
    ]
    created = utc_now()
    return [
        {
            "serial": serial,
            "name": f"{symbol} {name}",
            "module": name,
            "content": "Lokaler Vorschlagsdatensatz; kein Live-Systemstatus.",
            "tags": ["vorschlag"],
            "links": [],
            "created_at": created,
            "updated_at": created,
        }
        for serial, name, symbol in modules
    ]


class OrbStore:
    def __init__(self, path: str | Path | None = None) -> None:
        if path is None:
            path = os.environ.get("AVA_ARCH_ORB_DATA", "~/.local/share/ava-arch/information-orbs.json")
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        if not self.path.exists():
            self._write(default_seed())

    def _read(self) -> list[dict]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
        return data if isinstance(data, list) else []

    def _write(self, items: Iterable[dict]) -> None:
        payload = list(items)
        fd, temporary = tempfile.mkstemp(prefix=".orbs-", suffix=".json", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
        except Exception:
            Path(temporary).unlink(missing_ok=True)
            raise

    @staticmethod
    def _validate_serial(serial: str) -> None:
        if not SERIAL_PATTERN.fullmatch(serial):
            raise ValueError("Ungültige Seriennummer")

    def list(self, query: str = "", tag: str = "") -> list[dict]:
        needle = query.strip().lower()
        tag = tag.strip().lower()
        items = self._read()
        return [
            item for item in items
            if (not needle or needle in json.dumps(item, ensure_ascii=False).lower())
            and (not tag or tag in [value.lower() for value in item.get("tags", [])])
        ]

    def get(self, serial: str) -> dict | None:
        return next((item for item in self._read() if item["serial"] == serial), None)

    def create(self, request: OrbCreate) -> dict:
        self._validate_serial(request.serial)
        with self._lock:
            items = self._read()
            if any(item["serial"] == request.serial for item in items):
                raise ValueError("Seriennummer ist bereits vorhanden")
            now = utc_now()
            orb = {
                "serial": request.serial,
                "name": request.name,
                "module": request.module,
                "content": request.content,
                "data": {},
                "tags": sorted(set(request.tags)),
                "links": sorted(set(request.links)),
                "created_at": now,
                "updated_at": now,
            }
            items.append(orb)
            self._write(items)
            return orb

    def update(self, serial: str, request: OrbCreate) -> dict:
        self._validate_serial(request.serial)
        with self._lock:
            items = self._read()
            index = next((i for i, item in enumerate(items) if item["serial"] == serial), None)
            if index is None:
                raise KeyError(serial)
            if request.serial != serial and any(item["serial"] == request.serial for item in items):
                raise ValueError("Seriennummer ist bereits vorhanden")
            existing = items[index]
            updated = {
                **existing,
                "serial": request.serial,
                "name": request.name,
                "module": request.module,
                "content": request.content,
                "tags": sorted(set(request.tags)),
                "links": sorted(set(request.links)),
                "updated_at": utc_now(),
            }
            items[index] = updated
            self._write(items)
            return updated

    def update_live(self, update: LiveOrbUpdate) -> dict:
        self._validate_serial(update.sn)
        if update.linkTo:
            self._validate_serial(update.linkTo)
        if len(json.dumps(update.newData, ensure_ascii=False)) > MAX_ORB_DATA_SIZE:
            raise ValueError("Live-Daten überschreiten die zulässige Größe")
        with self._lock:
            items = self._read()
            orb = next((item for item in items if item["serial"] == update.sn), None)
            if orb is None:
                raise KeyError(update.sn)
            if update.linkTo and not any(item["serial"] == update.linkTo for item in items):
                raise LookupError(update.linkTo)
            orb["data"] = {**orb.get("data", {}), **update.newData}
            if update.linkTo and update.linkTo not in orb.get("links", []):
                orb.setdefault("links", []).append(update.linkTo)
            orb["updated_at"] = utc_now()
            self._write(items)
            return orb

    def delete(self, serial: str) -> None:
        with self._lock:
            items = self._read()
            kept = [item for item in items if item["serial"] != serial]
            if len(kept) == len(items):
                raise KeyError(serial)
            self._write(kept)

    def merge(self, serial: str, request: OrbMerge) -> dict:
        with self._lock:
            items = self._read()
            target = next((item for item in items if item["serial"] == serial), None)
            source = next((item for item in items if item["serial"] == request.source_serial), None)
            if target is None or source is None:
                raise KeyError(request.source_serial)
            target["content"] = "\n\n".join(part for part in (
                target.get("content", "").strip(),
                f"[Zusammengeführt aus {source['serial']}]\n{source.get('content', '').strip()}",
            ) if part)
            target["tags"] = sorted(set(target.get("tags", []) + source.get("tags", [])))
            target["links"] = sorted(set(target.get("links", []) + source.get("links", []) + [source["serial"]]))
            target["updated_at"] = utc_now()
            self._write(items)
            return target

    def export(self) -> dict:
        return {
            "schema": "ava-arch/information-orbs/v1",
            "exported_at": utc_now(),
            "count": len(self._read()),
            "items": self._read(),
        }


def render_dashboard(items: list[dict]) -> str:
    cards = []
    for item in items:
        cards.append(
            "<article class=\"orb\" data-tags=\"{tags}\" data-search=\"{search}\">"
            "<div class=\"serial\">{serial}</div>"
            "<h2>{name}</h2><p>{content}</p>"
            "<details><summary>Live-Daten</summary><pre>{data}</pre></details>"
            "<div class=\"meta\"><span>{module}</span><span>{updated}</span></div>"
            "</article>".format(
                tags=html.escape(",".join(item.get("tags", []))),
                search=html.escape(json.dumps(item, ensure_ascii=False).lower()),
                serial=html.escape(item["serial"]),
                name=html.escape(item["name"]),
                content=html.escape(item.get("content", "")),
                data=html.escape(json.dumps(item.get("data", {}), ensure_ascii=False, indent=2)),
                module=html.escape(item.get("module", "")),
                updated=html.escape(item.get("updated_at", "")[:19].replace("T", " ")),
            )
        )
    cards_html = "".join(cards)
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AVA Informationskugeln</title>
<style>
:root{{color-scheme:dark;font-family:system-ui,sans-serif;background:#07111f;color:#e8f1ff}}
body{{margin:0}}header{{padding:1rem 1.25rem;border-bottom:1px solid #18304d;display:flex;gap:1rem;align-items:center}}
h1{{font-size:1.1rem;margin:0}}.toolbar{{display:flex;gap:.6rem;margin-left:auto}}input,textarea,button{{box-sizing:border-box;border:1px solid #315171;border-radius:.55rem;background:#0d1b2d;color:inherit;padding:.65rem}}
input{{width:min(18rem,40vw)}}button{{cursor:pointer}}main{{padding:1.25rem}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:1rem}}
.orb{{position:relative;min-height:150px;padding:1rem;border:1px solid #203a59;border-radius:1rem;background:radial-gradient(circle at 50% 20%,#16395e,#0b1728 62%);box-shadow:0 12px 35px #020711}}
.orb h2{{font-size:1rem;margin:.7rem 0 .5rem}}.orb p{{white-space:pre-wrap;font-size:.85rem;opacity:.88;max-height:8rem;overflow:auto}}.serial{{font-family:monospace;color:#71d7ff}}
.meta{{display:flex;justify-content:space-between;gap:.5rem;font-size:.72rem;opacity:.65}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:.75rem}}dialog{{border:1px solid #315171;border-radius:.8rem;background:#0d1b2d;color:inherit;width:min(32rem,calc(100vw - 2rem)}}dialog form{{display:grid;gap:.7rem}}dialog textarea{{min-height:8rem}}
</style></head><body><header><h1>AVA Informationskugeln</h1><div class="toolbar"><input id="search" placeholder="Seriennummer oder Inhalt suchen"><button id="add">+ Kugel</button><a href="/orbs/export/json"><button>JSON exportieren</button></a></div></header>
<main><div id="grid" class="grid">{cards_html}</div></main>
<dialog id="editor"><form method="dialog" id="form"><h2>Informationskugel</h2><input name="serial" placeholder="Seriennummer" required maxlength="64"><input name="name" placeholder="Name" required maxlength="120"><input name="module" value="AVA" maxlength="120"><input name="tags" placeholder="Tags (kommagetrennt)"><input name="links" placeholder="Verknüpfte Seriennummern (kommagetrennt)"><textarea name="content" placeholder="Informationen" maxlength="20000"></textarea><div><button value="cancel">Abbrechen</button> <button id="save" value="save">Speichern</button></div></form></dialog>
<script>
const search=document.querySelector('#search');search.addEventListener('input',()=>{{const q=search.value.toLowerCase();document.querySelectorAll('.orb').forEach(c=>c.hidden=!c.dataset.search.includes(q))}});
const dialog=document.querySelector('#editor'),form=document.querySelector('#form');document.querySelector('#add').onclick=()=>dialog.showModal();
form.addEventListener('submit',async event=>{{event.preventDefault();if(event.submitter?.id!=='save'){{dialog.close();return}}const d=new FormData(form);const data={{serial:d.get('serial'),name:d.get('name'),module:d.get('module'),tags:d.get('tags').split(',').map(x=>x.trim()).filter(Boolean),links:d.get('links').split(',').map(x=>x.trim()).filter(Boolean),content:d.get('content')}};const r=await fetch('/orbs',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(data)}});if(!r.ok){{alert(await r.text());return}}dialog.close();location.reload();}});
const events=new EventSource('/interconnect/events');events.addEventListener('kugel-changed',()=>location.reload());
</script></body></html>"""
