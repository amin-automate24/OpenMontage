# Kit YouTube — LE CARNET DE LA LIBERTÉ, CINÉMA v6 — notice d'importation
**Préparé, non publié.** Rien n'a été envoyé sur YouTube.

## ⚠ Deux points à lever avant tout envoi
1. **Droits de diffusion — POINT BLOQUANT DISTINCT, non levé.** Les preuves de licence commerciale **ElevenLabs** (forfait payant couvrant le 17/11/2026) et **Magnific** (forfait payant couvrant les 16–17/11/2026) ne sont **pas archivées** ; l'autorisation explicite d'envoi du propriétaire n'est pas enregistrée. Ce kit ne vaut pas autorisation de diffusion. (Déjà réglés et archivés : musique Mixkit n° 599, bruitages Mixkit dont n° 2369, portraits Anefo CC0, polices OFL ; plus aucun élément BnF dans la version CINÉMA.)
2. **Master CINÉMA v6 non accessible depuis cette session.** Le photogramme de la miniature et les contrôles du SRT ont été faits sur le **master FINAL** (flux vidéo = CINÉMA v5, SHA-256 `0f72fc9a…c029d`) et sur sa piste de voix. Si l'image ou le calage des voix diffèrent dans la v6, refaire en 2 commandes (voir § 4).

## 1. Contenu
| Fichier | Rôle |
|---|---|
| `LE_CARNET_DE_LA_LIBERTE_MINIATURE_YOUTUBE_1280x720.jpg` | miniature 1280×720, JPEG 246 Ko (< 2 Mo), titre « LE CARNET DE LA LIBERTÉ », aucun nom |
| `LE_CARNET_DE_LA_LIBERTE_FR.srt` | sous-titres français, UTF-8 sans BOM, 32 répliques |
| `_sources/photogramme_146.20s_brut_1920x1080.png` | photogramme brut (image n° 3655, plan SH24 : Amina écrit à la lampe) |
| `_controles/` | `verifier_srt.py`, `CONTROLE_SRT_FR.json` |
| `SHA256SUMS_KIT.txt` | empreintes |
Sous-titres **arabes ou anglais : aucun fichier validé n'existe** (ni dans le projet ni sur Dropbox) ; aucune traduction n'a été créée. Les sous-titres FR sont donc les seuls disponibles.

## 2. Import dans YouTube Studio (à faire par vous, après levée du point 1)
1. *Contenu → Importer* le master v6 ; réglages déjà décidés : **conçue pour les enfants : OUI** ; **divulgation de contenu modifié/synthétique : OUI** ; langue : français ; titre, description et crédits : `deliverables/FINAL_CINEMA/PAQUET_PUBLICATION_YOUTUBE_FINAL.md`.
2. **Miniature** : *Détails → Miniature → Importer un fichier* → le JPG du kit (1280×720, < 2 Mo : conforme).
3. **Sous-titres** : *Sous-titres → Ajouter une langue : français → Importer un fichier → « Avec minutage » → LE_CARNET_DE_LA_LIBERTE_FR.srt* → vérifier l'aperçu → *Publier* les sous-titres. Ne pas utiliser les sous-titres automatiques.

## 3. Contrôles faits (mesurés)
**SRT (compatibilité YouTube) :** UTF-8 valide, sans BOM, fins de ligne LF ; 32 blocs numérotés 1→32 ; minutages `HH:MM:SS,mmm` valides, croissants, **sans chevauchement** ; durées 1,05–6,00 s ; **2 lignes au plus** ; 44 caractères maximum par ligne (la règle usuelle est 42 : informatif, YouTube ne l'impose pas) ; vitesse de lecture médiane 14,6 / maximale 17,0 car/s ; aucune balise ; dernière réplique à 269,0 s (< 299 s) ; caractères accentués et espaces insécables (U+00A0) typographiques présents, valides en UTF-8. Fichier **identique octet pour octet** au SRT public du FINAL et des versions v3, v4, v5 (SHA-256 `2d9b2afa…c01c22d`) : aucun fichier nommé « v6 » n'existe.
**Synchronisation avec la voix du master (FINAL) :** l'attaque de parole suit l'apparition du sous-titre de **0,11 s en médiane** (de −0,01 à +0,23 s ; 28 cues mesurées sur 32 ; seule la **cue 10 : +0,44 s**) ; 4 cues sont des suites de réplique coupée en deux (13, 17, 29, 32). La parole s'achève en médiane 0,55 s **avant** la fin du sous-titre (jusqu'à 1,13 s) : persistance normale. Aucun sous-titre sans parole.
**Miniature :** photogramme réel (aucune génération), 1920×1080 → 1280×720 (Lanczos) ; légère courbe en S, vignettage et voile sombre à gauche ; titre en Cinzel (OFL) or, 3 lignes, sans nom ; **le titre ne touche pas le personnage** (bord droit du titre à ≈ 490 px, début du foulard à ≈ 545 px) ; aucun élément historique ajouté (ni drapeau, ni portrait, ni date).
**Non vérifié (écoute / visionnage humain) :** lisibilité de la miniature en petit format ; confirmation que la cue 10 (+0,44 s) vous convient.

## 4. Refaire avec le master v6
```
python scripts/build_miniature_v6.py <chemin_v6.mp4> 146.20 exports/KIT_YOUTUBE_CINEMA_V6_v6reel
python exports/KIT_YOUTUBE_CINEMA_V6/_controles/verifier_srt.py exports/KIT_YOUTUBE_CINEMA_V6/LE_CARNET_DE_LA_LIBERTE_FR.srt <chemin_v6.mp4>
```
(La première commande refuse d'écraser ; le second contrôle lit la piste audio du fichier indiqué — pour un fichier de 299 s, les 23 s du générique ne contiennent pas de voix.)
