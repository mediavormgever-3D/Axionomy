# SPDX-License-Identifier: GPL-3.0-or-later
"""Maakt docs/stemtest/index.html uit de meta.json-bestanden van de stemtest.

Alleen standaardbibliotheek; draait met elke Python 3.
"""

import html
import json
from pathlib import Path

HIER = Path(__file__).resolve().parent
DOCS = HIER.parents[2] / "docs" / "stemtest"
AUDIO = DOCS / "audio"

# Per (engine, stem): leesbare naam en kerngegevens voor de tabel.
STEMMEN = {
    ("piper", "nl_NL-alex-medium"): ("Piper · alex (NL)", "CC0, schone herkomst (op rdh getraind)", "CPU"),
    ("piper", "nl_NL-pim-medium"): ("Piper · pim (NL)", "CC0 (basis: Engelse lessac-stem)", "CPU"),
    ("piper", "nl_NL-ronnie-medium"): ("Piper · ronnie (NL)", "CC0 (basis: Engelse lessac-stem)", "CPU"),
    ("piper", "nl_BE-nathalie-medium"): ("Piper · nathalie (BE)", "CC0 (basis: Engelse lessac-stem)", "CPU"),
    ("piper", "nl_BE-rdh-medium"): ("Piper · rdh (BE)", "CC0, vanaf nul getraind", "CPU"),
    ("chatterbox", "standaardstem"): ("Chatterbox · standaardstem", "MIT + watermerk", "GPU"),
    ("chatterbox", "demo-nl-referentie"): ("Chatterbox · NL-demostem", "MIT; referentiestem alleen voor test", "GPU"),
    ("parkiet", "zonder-referentie"): ("Parkiet · zonder referentie", "code MIT, gewichten OpenRAIL-M", "GPU"),
}


def lees_meta():
    gevonden = []
    for (engine, stem), (naam, licentie, apparaat) in STEMMEN.items():
        pad = AUDIO / engine / stem / "meta.json"
        if pad.exists():
            meta = json.loads(pad.read_text(encoding="utf-8"))
            gevonden.append({"id": f"{engine}/{stem}", "naam": naam, "licentie": licentie,
                             "apparaat": apparaat, "meta": meta})
    return gevonden


def maak():
    stemmen = lees_meta()
    zinnen = {}
    for s in stemmen:
        for zin_id, m in s["meta"].items():
            zinnen.setdefault(zin_id, m["tekst"])

    rijen_metingen = []
    for s in stemmen:
        # Mediaan: het eerste fragment op de GPU bevat het opwarmen (bij Chatterbox ~30 s).
        rtf = sorted(m["realtime_factor"] for m in s["meta"].values() if m.get("realtime_factor"))
        snelheid = f"{1 / rtf[len(rtf) // 2]:.1f}× realtime" if rtf else "–"
        woorden = sum(len(m["tekst"].split()) for m in s["meta"].values())
        seconden = sum(m["duur_s"] for m in s["meta"].values())
        tempo = f"{woorden / seconden * 60:.0f} woorden/min" if seconden else "–"
        rijen_metingen.append(
            f'<tr><td data-naam="{html.escape(s["naam"])}" class="naam"></td><td>{s["apparaat"]}</td>'
            f'<td>{snelheid}</td><td>{tempo}</td><td>{html.escape(s["licentie"])}</td></tr>')

    blokken = []
    for zin_id, tekst in zinnen.items():
        kaarten = []
        for s in stemmen:
            if zin_id not in s["meta"]:
                continue
            kaarten.append(
                f'<div class="kaart" data-stem="{s["id"]}"><div class="label" data-naam="{html.escape(s["naam"])}"></div>'
                f'<audio controls preload="none" src="audio/{s["id"]}/{zin_id}.ogg"></audio></div>')
        hint = ' <span class="tag">uitspraakhint</span>' if zin_id.endswith("b") else ""
        blokken.append(f'<section class="zin"><h3>{zin_id}{hint}</h3><p class="tekst">“{html.escape(tekst)}”</p>'
                       f'<div class="raster">{"".join(kaarten)}</div></section>')

    stem_json = json.dumps([{"id": s["id"], "naam": s["naam"]} for s in stemmen], ensure_ascii=False)
    pagina = SJABLOON.replace("{{METINGEN}}", "".join(rijen_metingen)) \
                     .replace("{{ZINNEN}}", "".join(blokken)) \
                     .replace("{{STEMMEN}}", stem_json)
    (DOCS / "index.html").write_text(pagina, encoding="utf-8")
    print(f"Geschreven: {DOCS / 'index.html'} ({len(stemmen)} stemmen, {len(zinnen)} zinnen)")


SJABLOON = """<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stemtest Blenama4D</title>
<style>
:root { --bg:#f7f7f5; --kaart:#fff; --tekst:#1d1d1b; --zacht:#6b6b66; --rand:#e2e2dc; --accent:#2f6fde; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#1b1b1d; --kaart:#26262a; --tekst:#ececea; --zacht:#a3a39d; --rand:#3a3a40; --accent:#7aa7ff; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--tekst); font:16px/1.5 system-ui, "Segoe UI", sans-serif; }
main { max-width:1100px; margin:0 auto; padding:24px 16px 64px; }
h1 { font-size:1.6rem; margin:0 0 4px; } h2 { margin-top:40px; font-size:1.2rem; } h3 { margin:0; font-size:1rem; }
p.lead { color:var(--zacht); margin-top:0; }
.balk { display:flex; gap:12px; flex-wrap:wrap; align-items:center; margin:16px 0; }
button { font:inherit; padding:6px 14px; border-radius:6px; border:1px solid var(--rand); background:var(--kaart); color:var(--tekst); cursor:pointer; }
button.hoofd { background:var(--accent); color:#fff; border-color:var(--accent); }
.zin { background:var(--kaart); border:1px solid var(--rand); border-radius:10px; padding:16px; margin:12px 0; }
.tekst { margin:4px 0 12px; }
.tag { font-size:.75rem; background:var(--accent); color:#fff; border-radius:4px; padding:1px 6px; margin-left:6px; }
.raster { display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:10px; }
.kaart { border:1px solid var(--rand); border-radius:8px; padding:8px; }
.label { font-size:.85rem; color:var(--zacht); margin-bottom:4px; font-weight:600; }
audio { width:100%; height:36px; }
table { width:100%; border-collapse:collapse; background:var(--kaart); border-radius:10px; overflow:hidden; }
th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--rand); vertical-align:top; }
th { font-size:.85rem; color:var(--zacht); }
select, textarea { font:inherit; background:var(--bg); color:var(--tekst); border:1px solid var(--rand); border-radius:6px; padding:3px; }
textarea { width:100%; min-height:38px; }
.tabelwrap { overflow-x:auto; }
#melding { color:var(--accent); }
</style>
</head>
<body>
<main>
<h1>Stemtest Blenama4D</h1>
<p class="lead">Dezelfde negen zinnen, ingesproken door acht lokale stemmen. Alles draait offline; er is niets naar een clouddienst gestuurd.</p>

<div class="balk">
  <label><input type="checkbox" id="blind" checked> Blind luisteren (namen verborgen, vaste geschudde volgorde)</label>
  <button class="hoofd" id="kopieer">Kopieer mijn beoordeling</button>
  <span id="melding"></span>
</div>

<h2>Zo beoordeel je</h2>
<p>Luister per zin naar alle stemmen. Geef daarna onderaan elke stem een cijfer van 1 (slecht) tot 5 (uitstekend) op vier punten. Let vooral op <b>Engelse termen</b> (Edit Mode, Properties, Shader Editor, vertices) en of je er <b>een uur naar zou willen luisteren</b>. Zin s2b is s2 met een uitspraakhint (“Eddit Mood”), zo werkt het lexicon later.</p>

<h2>Zinnen</h2>
{{ZINNEN}}

<h2>Jouw beoordeling</h2>
<div class="tabelwrap"><table id="beoordeling">
<thead><tr><th>Stem</th><th>Natuurlijk</th><th>Engelse termen</th><th>Tempo en duidelijkheid</th><th>Een uur naar luisteren</th><th>Opmerking</th></tr></thead>
<tbody></tbody>
</table></div>

<h2>Metingen</h2>
<p id="metingen-verborgen">Verborgen zolang blind luisteren aan staat: de licentie verraadt welke stem het is.</p>
<div class="tabelwrap" id="metingenblok"><table id="metingen">
<thead><tr><th>Stem</th><th>Draait op</th><th>Rekensnelheid (mediaan)</th><th>Spreektempo</th><th>Licentie</th></tr></thead>
<tbody>{{METINGEN}}</tbody>
</table></div>
</main>

<script>
const STEMMEN = {{STEMMEN}};
const CRITERIA = ["natuurlijk", "engels", "tempo", "uur"];
const SLEUTEL = "blenama4d-stemtest";
let opgeslagen = {};
try { opgeslagen = JSON.parse(localStorage.getItem(SLEUTEL) || "{}"); } catch (e) { opgeslagen = {}; }
function bewaar() { try { localStorage.setItem(SLEUTEL, JSON.stringify(opgeslagen)); } catch (e) {} }

// Vaste geschudde volgorde, zodat "Stem C" bij elke zin dezelfde stem is.
const volgorde = STEMMEN.map((s, i) => ({ s, k: Math.sin(i * 12.9898 + 4.1414) })).sort((a, b) => a.k - b.k).map(x => x.s);
const letter = {}; volgorde.forEach((s, i) => letter[s.id] = "Stem " + String.fromCharCode(65 + i));

function naamVoor(id, echteNaam) { return document.getElementById("blind").checked ? letter[id] : echteNaam; }

function teken() {
  const blind = document.getElementById("blind").checked;
  document.querySelectorAll(".raster").forEach(raster => {
    const kaarten = [...raster.children];
    const lijst = blind ? volgorde.map(s => kaarten.find(k => k.dataset.stem === s.id)).filter(Boolean)
                        : STEMMEN.map(s => kaarten.find(k => k.dataset.stem === s.id)).filter(Boolean);
    lijst.forEach(k => raster.appendChild(k));
  });
  document.querySelectorAll(".kaart").forEach(k => {
    const l = k.querySelector(".label"); l.textContent = naamVoor(k.dataset.stem, l.dataset.naam);
  });
  document.querySelectorAll("#metingen td.naam").forEach(td => td.textContent = td.dataset.naam);
  document.getElementById("metingenblok").hidden = blind;
  document.getElementById("metingen-verborgen").hidden = !blind;

  const tbody = document.querySelector("#beoordeling tbody"); tbody.innerHTML = "";
  (blind ? volgorde : STEMMEN).forEach(s => {
    const rij = document.createElement("tr");
    const cel = document.createElement("td"); cel.textContent = naamVoor(s.id, s.naam); rij.appendChild(cel);
    const huidig = opgeslagen[s.id] || {};
    CRITERIA.forEach(c => {
      const td = document.createElement("td"); const sel = document.createElement("select");
      ["–", "1", "2", "3", "4", "5"].forEach(v => { const o = document.createElement("option"); o.textContent = v; sel.appendChild(o); });
      sel.value = huidig[c] || "–";
      sel.onchange = () => { (opgeslagen[s.id] ||= {})[c] = sel.value; bewaar(); };
      td.appendChild(sel); rij.appendChild(td);
    });
    const td = document.createElement("td"); const ta = document.createElement("textarea");
    ta.value = huidig.opmerking || "";
    ta.oninput = () => { (opgeslagen[s.id] ||= {}).opmerking = ta.value; bewaar(); };
    td.appendChild(ta); rij.appendChild(td); tbody.appendChild(rij);
  });
}

document.getElementById("blind").onchange = teken;
document.getElementById("kopieer").onclick = async () => {
  const regels = ["Stemtest Blenama4D, beoordeling (1-5): natuurlijk / Engelse termen / tempo / een uur luisteren"];
  STEMMEN.forEach(s => {
    const b = opgeslagen[s.id] || {};
    regels.push(`${letter[s.id]} = ${s.naam}: ${CRITERIA.map(c => b[c] || "–").join(" / ")}${b.opmerking ? " — " + b.opmerking : ""}`);
  });
  const tekst = regels.join("\\n");
  try { await navigator.clipboard.writeText(tekst); document.getElementById("melding").textContent = "Gekopieerd. Plak het in de chat."; }
  catch (e) { prompt("Kopieer deze tekst:", tekst); }
};
teken();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    maak()
