#!/usr/bin/env python3
"""Contrôle du SRT français : format/encodage (compatibilité YouTube) et synchronisation avec la parole du master (stem dialogue, même ligne de temps). Mesures uniquement ; lit sans rien modifier.
Usage : python verifier_srt.py fichier.srt [stem_dialogue.wav|master.mp4]"""
import re, sys, subprocess, json
import numpy as np
p = sys.argv[1]; raw = open(p, "rb").read(); out = {"fichier": p, "octets": len(raw)}
out["BOM_UTF8"] = raw.startswith(b"\xef\xbb\xbf")
try: txt = raw.decode("utf-8"); out["UTF8_valide"] = True
except UnicodeDecodeError: txt = raw.decode("latin-1"); out["UTF8_valide"] = False
out["fins_de_ligne"] = "CRLF" if b"\r\n" in raw else "LF"; out["finit_par_saut_de_ligne"] = raw.endswith(b"\n")
blocks = [b for b in re.split(r"\r?\n\r?\n", txt.strip()) if b.strip()]; cues = []; erreurs = []
T = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})$")
for i, b in enumerate(blocks, 1):
    L = b.splitlines()
    if not L[0].strip().isdigit() or int(L[0]) != i: erreurs.append(f"bloc {i} : numéro {L[0]!r}")
    m = T.match(L[1].strip()) if len(L) > 1 else None
    if not m: erreurs.append(f"bloc {i} : minutage invalide {L[1:2]}"); continue
    g = [int(x) for x in m.groups()]; s = g[0]*3600+g[1]*60+g[2]+g[3]/1000; e = g[4]*3600+g[5]*60+g[6]+g[7]/1000; tx = L[2:]
    cues.append({"n": i, "s": s, "e": e, "lignes": tx, "texte": " ".join(tx)})
out["blocs"] = len(blocks); out["erreurs_de_syntaxe"] = erreurs
ov = [(c["n"], n["n"]) for c, n in zip(cues, cues[1:]) if n["s"] < c["e"]-1e-9]; out["chevauchements"] = ov
out["debut_croissant"] = all(a["s"] < b["s"] for a, b in zip(cues, cues[1:]))
out["durée_min_max_s"] = [round(min(c["e"]-c["s"] for c in cues), 2), round(max(c["e"]-c["s"] for c in cues), 2)]
out["max_lignes_par_bloc"] = max(len(c["lignes"]) for c in cues); out["max_caractères_par_ligne"] = max(len(l) for c in cues for l in c["lignes"])
cps = [len(c["texte"])/(c["e"]-c["s"]) for c in cues]; out["vitesse_lecture_car_par_s_médiane_max"] = [round(float(np.median(cps)), 1), round(max(cps), 1)]
out["balises_ou_caractères_de_contrôle"] = [c["n"] for c in cues if re.search(r"<[^>]+>|[\x00-\x08\x0b-\x1f]|\{\\", c["texte"])]
out["fin_dernière_réplique_s"] = round(cues[-1]["e"], 3); out["caractères_non_ASCII_présents"] = sorted(set(re.findall(r"[^\x00-\x7f]", txt)))
if len(sys.argv) > 2:
    SR = 48000; x = np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-i",sys.argv[2],"-t","276","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout, "<f4").astype(np.float64)
    w = int(0.02*SR); env = 20*np.log10(np.sqrt(np.convolve(x**2, np.ones(w)/w, "same"))+1e-9); act = env > -45.0
    # transitions silence→parole (attaques) et parole→silence (fins), pauses < 0,15 s ignorées
    GAP = int(0.15*SR); act2 = act.copy(); i = 0
    while i < len(act2):
        if not act2[i]:
            j = i
            while j < len(act2) and not act2[j]: j += 1
            if j-i < GAP and i > 0 and j < len(act2): act2[i:j] = True
            i = j
        else: i += 1
    d2 = np.diff(act2.astype(int)); ons = (np.nonzero(d2 == 1)[0]+1)/SR; offs = (np.nonzero(d2 == -1)[0]+1)/SR
    def nearest(arr, v, tol): 
        if len(arr) == 0: return None
        k = int(np.argmin(np.abs(arr-v))); return float(arr[k]) if abs(arr[k]-v) <= tol else None
    rows = []
    for c in cues:
        if c["s"] > 276: rows.append({"n": c["n"], "note": "hors stem (> 276 s)"}); continue
        o = nearest(ons, c["s"], 0.8); f = nearest(offs, c["e"], 1.2)
        rows.append({"n": c["n"], "début_sous-titre": round(c["s"],2), "attaque_parole_la_plus_proche": None if o is None else round(o,2), "décalage_début_s": None if o is None else round(o-c["s"],2), "fin_sous-titre": round(c["e"],2), "fin_parole_la_plus_proche": None if f is None else round(f,2), "décalage_fin_s": None if f is None else round(f-c["e"],2)})
    d = [r["décalage_début_s"] for r in rows if r.get("décalage_début_s") is not None]; e2 = [r["décalage_fin_s"] for r in rows if r.get("décalage_fin_s") is not None]
    out["synchro_début : attaque de parole − début de sous-titre, s (min médiane max)"] = [min(d), round(float(np.median(d)), 2), max(d)]; out["synchro_début_nb_cues_avec_attaque_trouvée"] = f"{len(d)}/{len(rows)}"; out["synchro_fin : fin de parole − fin de sous-titre, s (min médiane max)"] = [min(e2), round(float(np.median(e2)), 2), max(e2)]
    out["cues_sans_attaque_de_parole_proche (suite d'une réplique coupée en 2 sous-titres)"] = [r["n"] for r in rows if r.get("décalage_début_s", 0) is None and "note" not in r]; out["détail_synchro"] = rows
print(json.dumps(out, indent=1, ensure_ascii=False))
