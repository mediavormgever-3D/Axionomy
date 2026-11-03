# SPDX-License-Identifier: GPL-3.0-or-later
"""Controle van het UI-register en de lessen, inclusief de didactische regels (D-16, D-22).

Geeft een lijst foutmeldingen terug; een lege lijst betekent: alles in orde.
"""

from . import creatief_data, schema, verdieping


def _valideer_register(register, fouten):
    if not isinstance(register, dict):
        fouten.append("_ui_register.yaml: verwacht een lijst van UI-ID's")
        return
    for ui_id, item in register.items():
        plek = f"_ui_register.yaml › {ui_id}"
        if "." not in ui_id:
            fouten.append(f"{plek}: een UI-ID heeft de vorm soort.naam")
        if not isinstance(item, dict):
            fouten.append(f"{plek}: verwacht velden")
            continue
        mechanisme = item.get("mechanisme")
        if mechanisme not in schema.MECHANISMEN:
            fouten.append(f"{plek}: onbekend mechanisme {mechanisme!r}")
            continue
        for veld in schema.MECHANISMEN[mechanisme]:
            if veld not in item:
                fouten.append(f"{plek}: veld {veld!r} ontbreekt")
        if mechanisme == "header" and item.get("element") not in schema.HEADER_ELEMENTEN:
            fouten.append(f"{plek}: onbekend header-element {item.get('element')!r}")
        for element in item.get("header_elementen", []) or []:
            if element not in schema.HEADER_ELEMENTEN:
                fouten.append(f"{plek}: onbekend header-element {element!r}")
        for tab in item.get("tabs", []) or []:
            if tab not in schema.PROPERTIES_TABS:
                fouten.append(f"{plek}: onbekende Properties-tab {tab!r}")
        if mechanisme == "voorkeur" and item.get("pad") not in schema.VOORKEUREN:
            fouten.append(f"{plek}: onbekende voorkeur {item.get('pad')!r}")
        if mechanisme == "editor" and item.get("soort") not in schema.EDITORS:
            fouten.append(f"{plek}: onbekende editor {item.get('soort')!r}")
        for les_id in item.get("alleen_in", []) or []:
            if not isinstance(les_id, str) or "-" not in les_id:
                fouten.append(f"{plek}: alleen_in bevat hoofdstuk-ID's, bijv. h21-normalen")
        if mechanisme == "menu" and not all(isinstance(i, dict) and i.get("operator") and i.get("tekst")
                                            for i in item.get("items", []) or []):
            fouten.append(f"{plek}: elk menu-item heeft operator en tekst")
        if mechanisme == "leerpadknop" and item.get("knop") not in schema.LEERPADKNOPPEN:
            fouten.append(f"{plek}: onbekende leerpadknop {item.get('knop')!r}")
        for i, toets in enumerate(item.get("toetsen", []) or []):
            if not isinstance(toets, dict) or "keymap" not in toets or "operator" not in toets:
                fouten.append(f"{plek} › toetsen[{i}]: keymap en operator zijn verplicht")
                continue
            onbekend = set(toets) - schema.TOETSVELDEN
            if onbekend:
                fouten.append(f"{plek} › toetsen[{i}]: onbekende velden {sorted(onbekend)}")


def _valideer_predicaat(pred, plek, fouten):
    if not isinstance(pred, dict) or len(pred) != 1:
        fouten.append(f"{plek}: een predicaat is precies één sleutel, bijv. {{geselecteerd: {{object: Cube}}}}")
        return
    naam, arg = next(iter(pred.items()))
    vorm = schema.PREDICATEN.get(naam)
    if vorm is None:
        fouten.append(f"{plek}: onbekend predicaat {naam!r}")
    elif vorm == "tekst":
        if not isinstance(arg, str):
            fouten.append(f"{plek} › {naam}: verwacht één woord")
    elif vorm == "vlag":
        if arg is not True:
            fouten.append(f"{plek} › {naam}: verwacht true")
    elif vorm == "lijst":
        if not isinstance(arg, list) or not arg:
            fouten.append(f"{plek} › {naam}: verwacht een lijst predicaten")
        else:
            for i, deel in enumerate(arg):
                _valideer_predicaat(deel, f"{plek} › {naam}[{i}]", fouten)
    elif vorm == "predicaat":
        _valideer_predicaat(arg, f"{plek} › {naam}", fouten)
    else:
        arg = arg or {}
        if not isinstance(arg, dict):
            fouten.append(f"{plek} › {naam}: verwacht velden")
            return
        for veld in vorm["verplicht"] - set(arg):
            fouten.append(f"{plek} › {naam}: veld {veld!r} ontbreekt")
        for veld in set(arg) - vorm["verplicht"] - vorm["optioneel"]:
            fouten.append(f"{plek} › {naam}: onbekend veld {veld!r}")
        if "as" in arg and arg["as"] not in ("X", "Y", "Z"):
            fouten.append(f"{plek} › {naam}: as is X, Y of Z")


def _predicaatnamen(pred):
    if not isinstance(pred, dict):
        return set()
    namen = set()
    for naam, arg in pred.items():
        namen.add(naam)
        if isinstance(arg, list):
            for deel in arg:
                namen |= _predicaatnamen(deel)
        elif naam == "niet":
            namen |= _predicaatnamen(arg)
    return namen


def _valideer_tekst(les, sleutel, plek, fouten, moet_hoe):
    teksten = les.get("_teksten", {})
    if sleutel not in teksten:
        fouten.append(f"{plek}: tekst {sleutel!r} ontbreekt in teksten.nl.yaml")
        return
    tekst = teksten[sleutel]
    if isinstance(tekst, dict):
        if list(tekst)[:1] != ["waarom"]:
            fouten.append(f"{plek}: tekst {sleutel!r} begint met 'waarom' (eerst waarom, dan hoe)")
        onbekend = set(tekst) - {"waarom", "hoe"}
        if onbekend:
            fouten.append(f"{plek}: tekst {sleutel!r} heeft onbekende delen {sorted(onbekend)}")
        for deel in ("waarom", "hoe"):
            if deel in tekst and not (isinstance(tekst[deel], list) and all(isinstance(z, str) and z.strip() for z in tekst[deel])):
                fouten.append(f"{plek}: tekst {sleutel!r} › {deel} is een lijst zinnen")
        if moet_hoe and not tekst.get("hoe"):
            fouten.append(f"{plek}: tekst {sleutel!r} mist 'hoe': wie iets nieuws leert, krijgt ook uitleg hoe")
    elif isinstance(tekst, list):
        if not tekst or not all(isinstance(z, str) and z.strip() for z in tekst):
            fouten.append(f"{plek}: tekst {sleutel!r} is een lijst zinnen")
        if moet_hoe:
            fouten.append(f"{plek}: tekst {sleutel!r} heeft 'waarom' en 'hoe' nodig")
    else:
        fouten.append(f"{plek}: tekst {sleutel!r} is een lijst zinnen of waarom/hoe")


def _valideer_les(les, register, alle_ids, fouten):
    map_naam = les["_map"].name if "_map" in les else "?"
    mini = "_hoofdstuk" in les  # een verdieping (D-74): dezelfde vorm, zonder eindopdracht en terugblik
    plek = f"{les.get('id')}/les.yaml" if mini else f"{map_naam}/les.yaml"
    if mini:
        verdieping.valideer(les, plek, fouten)
    elif les.get("id") != map_naam:
        fouten.append(f"{plek}: id {les.get('id')!r} hoort gelijk te zijn aan de mapnaam")
    for veld in ("id", "nummer", "titel", "leerdoel", "stappen"):
        if not les.get(veld):
            fouten.append(f"{plek}: veld {veld!r} ontbreekt")
    for veld in set(les) - schema.LESVELDEN - {"_map", "_teksten", "_audio", "_namen_vertaald", "_creatief", "_verdiepingen", "_hoofdstuk"} - (verdieping.VELDEN if mini else set()):
        fouten.append(f"{plek}: onbekend veld {veld!r}")
    for nodig in les.get("vereist", []) or []:
        if nodig not in alle_ids:
            fouten.append(f"{plek}: vereist onbekend hoofdstuk {nodig!r}")
    if les.get("demo") and not (les["_map"] / les["demo"]).exists():
        fouten.append(f"{plek}: demo {les['demo']!r} bestaat niet")
    if les.get("demo") and "demo" not in les.get("_teksten", {}):
        fouten.append(f"{plek}: een demo heeft een tekst 'demo' nodig")
    for ui_id in les.get("uit", []) or []:
        if ui_id not in register:
            fouten.append(f"{plek}: uit noemt onbekend UI-ID {ui_id!r}")
    if les.get("weergave", "SOLID") not in schema.WEERGAVEN:
        fouten.append(f"{plek}: weergave is een van {', '.join(sorted(schema.WEERGAVEN))}")
    for i, obj in enumerate(les.get("beginscene", []) or []):
        if not isinstance(obj, dict) or obj.get("soort") not in schema.BEGINSCENE_SOORTEN or not obj.get("naam"):
            fouten.append(f"{plek} › beginscene[{i}]: verwacht soort ({', '.join(sorted(schema.BEGINSCENE_SOORTEN))}) en naam")
        elif "materiaal" in obj:
            materiaal = obj["materiaal"]
            if not isinstance(materiaal, dict) or set(materiaal) - schema.MATERIAALVELDEN:
                fouten.append(f"{plek} › beginscene[{i}]: materiaal kent alleen {', '.join(sorted(schema.MATERIAALVELDEN))}")
            elif "kleur" in materiaal and len(materiaal["kleur"]) != 3:
                fouten.append(f"{plek} › beginscene[{i}]: kleur is [r, g, b]")

    stappen = les.get("stappen") or []
    stap_ids = [s.get("id") for s in stappen if isinstance(s, dict)]
    if len(stap_ids) != len(set(stap_ids)):
        fouten.append(f"{plek}: stap-id's zijn niet uniek")
    soorten = [s.get("soort", "gewoon") for s in stappen if isinstance(s, dict)]
    if not mini and "eindopdracht" not in soorten:
        fouten.append(f"{plek}: een hoofdstuk heeft een eindopdracht (soort: eindopdracht)")
    if mini:
        pass
    elif not soorten or soorten[-1] != "terugblik":
        fouten.append(f"{plek}: de laatste stap is de terugblik (soort: terugblik)")
    elif "eindopdracht" in soorten and soorten.index("eindopdracht") > soorten.index("terugblik"):
        fouten.append(f"{plek}: de eindopdracht komt vóór de terugblik")

    for i, stap in enumerate(stappen):
        splek = f"{plek} › stap {i + 1} ({stap.get('id', '?') if isinstance(stap, dict) else '?'})"
        if not isinstance(stap, dict):
            fouten.append(f"{splek}: verwacht velden")
            continue
        for veld in set(stap) - schema.STAPVELDEN:
            fouten.append(f"{splek}: onbekend veld {veld!r}")
        for veld in ("id", "tekst", "klaar_als"):
            if veld not in stap:
                fouten.append(f"{splek}: veld {veld!r} ontbreekt")
        if stap.get("nieuwe_scene") not in (None, True, False, "leeg"):
            fouten.append(f"{splek}: nieuwe_scene is true of leeg")
        if stap.get("soort", "gewoon") not in schema.STAPSOORTEN:
            fouten.append(f"{splek}: onbekende soort {stap.get('soort')!r}")
        nieuw = stap.get("nieuw")
        if isinstance(nieuw, list):
            fouten.append(f"{splek}: hoogstens één nieuw element per stap")
        elif nieuw is not None and nieuw not in register:
            fouten.append(f"{splek}: onbekend UI-ID {nieuw!r}")
        for ui_id in stap.get("tijdelijk_uit", []) or []:
            if ui_id not in register:
                fouten.append(f"{splek}: tijdelijk_uit bevat onbekend UI-ID {ui_id!r}")
        if "klaar_als" in stap:
            _valideer_predicaat(stap["klaar_als"], f"{splek} › klaar_als", fouten)
            namen = _predicaatnamen(stap["klaar_als"])
            if "knop" in namen and nieuw:
                fouten.append(f"{splek}: 'knop: verder' mag alleen zonder nieuw element (D-22)")
        if "vereist_scene" in stap:
            _valideer_predicaat(stap["vereist_scene"], f"{splek} › vereist_scene", fouten)
        if "tekst" in stap:
            _valideer_tekst(les, stap["tekst"], splek, fouten, moet_hoe=bool(nieuw))
        hint = stap.get("hint")
        if hint is not None:
            if not isinstance(hint, dict) or "tekst" not in hint:
                fouten.append(f"{splek} › hint: verwacht tekst (en optioneel na_seconden)")
            else:
                _valideer_tekst(les, hint["tekst"], f"{splek} › hint", fouten, moet_hoe=False)
        for sleutel in set(stap.get("aanwijzen", {}) or {}) - schema.AANWIJZEN:
            fouten.append(f"{splek} › aanwijzen: onbekend {sleutel!r}")
        for j, item in enumerate(stap.get("herhaling", []) or []):
            if not isinstance(item, dict) or not item.get("titel") or item.get("hoofdstuk") not in alle_ids:
                fouten.append(f"{splek} › herhaling[{j}]: verwacht titel en een bestaand hoofdstuk")
        for j, item in enumerate(stap.get("verdieping", []) or []):
            if not isinstance(item, dict) or not item.get("titel") or not str(item.get("url", "")).startswith("https://"):
                fouten.append(f"{splek} › verdieping[{j}]: verwacht titel en een https-link")


def valideer(register, lessen):
    fouten = []
    _valideer_register(register, fouten)
    alle_ids = {les.get("id") for les in lessen}
    nummers = [les.get("nummer") for les in lessen]
    if len(nummers) != len(set(nummers)):
        fouten.append("lessen: hoofdstuknummers zijn niet uniek")
    for les in lessen:
        _valideer_les(les, register if isinstance(register, dict) else {}, alle_ids, fouten)
        creatief_data.valideer_les(les, fouten)
        for v in les.get("_verdiepingen") or []:
            _valideer_les(v, register if isinstance(register, dict) else {}, alle_ids, fouten)
    return fouten


def valideer_vertaling(lessen, taal="en"):
    """Elk hoofdstuk heeft teksten.<taal>.yaml met dezelfde sleutels en vorm als het Nederlands.

    `lessen` zijn de Nederlandse lessen. Aantallen zinnen mogen verschillen; een vertaling hoeft niet
    zin voor zin gelijk op te lopen, maar elke tekst moet er zijn, met dezelfde waarom/hoe-indeling.
    """
    from . import lesloader
    fouten = []
    for les in [x for les in lessen for x in [les, *(les.get("_verdiepingen") or [])]]:
        plek = les.get("id", "?")
        pad = les["_map"] / f"teksten.{taal}.yaml"
        if not pad.exists():
            fouten.append(f"{plek}: teksten.{taal}.yaml ontbreekt")
            continue
        vertaling = lesloader.laad_yaml(pad)
        meta = vertaling.get("_les") or {}
        for veld in ("titel", "leerdoel"):
            if not meta.get(veld):
                fouten.append(f"{plek}: _les.{veld} ontbreekt in teksten.{taal}.yaml")
        links = vertaling.get("_links") or {}
        for stap in les.get("stappen") or []:
            for soort in ("herhaling", "verdieping"):
                for item in stap.get(soort) or []:
                    if item.get("titel") not in links:
                        fouten.append(f"{plek}: _links mist {item.get('titel')!r}")
        for sleutel, nl in les["_teksten"].items():
            if sleutel not in vertaling:
                fouten.append(f"{plek}: tekst {sleutel!r} ontbreekt in teksten.{taal}.yaml")
            elif isinstance(nl, dict):
                ander = vertaling[sleutel]
                if not isinstance(ander, dict) or set(ander) != set(nl) or not all(ander[k] for k in ander):
                    fouten.append(f"{plek}: tekst {sleutel!r} heeft niet dezelfde waarom/hoe als het Nederlands")
            elif not (isinstance(vertaling[sleutel], list) and vertaling[sleutel]):
                fouten.append(f"{plek}: tekst {sleutel!r} moet een lijst met zinnen zijn")
        for sleutel in vertaling:
            if not sleutel.startswith("_") and sleutel not in les["_teksten"]:
                fouten.append(f"{plek}: tekst {sleutel!r} staat niet in het Nederlands")
    return fouten
