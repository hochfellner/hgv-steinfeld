#!/usr/bin/env bash
# Erzeugt die optimierten Webbilder (WebP) aus den Originalfotos.
# Aufruf:  bash _werkzeuge/bilder-erzeugen.sh   (aus dem Ordner neue-website)
# Benötigt: ImageMagick 7 (magick)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="assets/img"
B="$(cd .. && pwd)"
W="$B/hgv-steinfeld website"
D="$B/Fotos/Drohnen-Luftbilder 2026/Drohnenfotos 11042026"
mkdir -p "$OUT"

# Sanfte Dunst-Entfernung + Farbe für die Luftbilder
GRADE=(-level 5%,100%,0.9 -modulate 100,128,100 -color-matrix '1.03 0 0 0 1 0 0 0 0.96' -unsharp 0x1+0.5+0)

find_src() { # $1 = Ordner, $2 = Dateiname ohne Endung
  local f; f=$(find "$1" -maxdepth 1 -type f -iname "$2.*" | head -1)
  [[ -n "$f" ]] || { echo "FEHLT: $1/$2" >&2; exit 1; }
  printf '%s' "$f"
}

# name  quelle  breiten...  [grade]
img() {
  local name="$1" src="$2" grade="$3"; shift 3
  for w in "$@"; do
    local dst="$OUT/$name-$w.webp"
    [[ -f "$dst" && "$dst" -nt "$src" ]] && continue
    if [[ "$grade" == 1 ]]; then
      magick "$src" -auto-orient "${GRADE[@]}" -resize "${w}x>" -strip -quality 74 "$dst"
    else
      magick "$src" -auto-orient -resize "${w}x>" -strip -quality 76 "$dst"
    fi
    echo "  $dst"
  done
}

echo "Luftbilder …"
img hero-1   "$D/DJI_0061.JPG" 1 2400 1200
img hero-2   "$D/DJI_0093.JPG" 1 2400 1200
img hero-3   "$D/DJI_0078.JPG" 1 2400 1200
img hero-4   "$D/DJI_0124.JPG" 1 2400 1200
img luft-raster "$D/DJI_0044.JPG" 1 2000 1000
img luft-schlossberg "$D/DJI_0057.JPG" 1 2000 1000

echo "Damals / Heute …"
# beide auf 16:9 zuschneiden, (gleiche Bahnkurve, als Bildpaar)
[[ -f "$OUT/damals-1600.webp" ]] || magick "$W/historisches/IMG_0419.JPG" -auto-orient -shave 3%x3% -gravity center -crop 16:9 +repage -resize 1600x900^ -extent 1600x900 -strip -quality 76 "$OUT/damals-1600.webp"
[[ -f "$OUT/heute-1600.webp" ]]  || magick "$D/DJI_0105.JPG" "${GRADE[@]}" -resize 1600x900^ -gravity center -extent 1600x900 -strip -quality 76 "$OUT/heute-1600.webp"

echo "Historisches …"
for n in bus IMG_0411 IMG_0435 IMG_0443 IMG_0429; do
  img "hist-$(echo "$n" | tr 'A-Z_' 'a-z-')" "$(find_src "$W/historisches" "$n")" 0 1400 700
done

echo "Gartenfotos …"
F1="$W/fotos/website_frühling"; F2="$W/fotos/website_frühling2"; F3="$W/fotos/website_frühling3"
F4="$W/fotos/website_frühling4"; H="$W/fotos/website_herbst"; WI="$W/fotos/website_winter"; SA="$W/fotos/sammlung1"
while read -r name dir file; do
  [[ -z "$name" ]] && continue
  img "$name" "$(find_src "${!dir}" "$file")" 0 1600 800
done <<'LIST'
fr-krokus      F3 frl2_100
fr-narzissen   F4 054A4238
fr-tulpe       F4 054A4258
fr-tulpenbeet  F4 054A4256
fr-bluete      F4 frl4_103
fr-gruenhaus   F3 frl2_102
so-allium      F1 hgv21_102
so-petunien    F1 hgv21_116
so-fahrrad     F1 hgv21_120
so-weg         F1 hgv21_121
so-fenster     F1 hgv21_111
so-sonnenblume SA IMG_7658
so-haus        SA haus
so-beete       SA IMG_1749
so-garten      SA P1010919
he-biene       H  heimgarten_herbst_1167
he-trauben     H  heimgarten_herbst_1171
he-huette      H  heimgarten_herbst_1183
he-chrysanthemen H heimgarten_herbst_1184
he-geranien    H  heimgarten_herbst_1186
he-graeser     H  heimgarten_herbst_1187
wi-gartenhaus  WI hgv_winter2021_106
wi-bienen      WI hgv_winter2021_119
wi-huette      WI hgv_winter2021_121
wi-kranz       WI hgv_winter2021_100
wi-weg         WI hgv_winter2021_126
wi-holzhaus    WI hgv_winter2021_117
LIST

echo "Feste …"
FE1="$W/fotos/2022-05-21 Frühlingsfest"; FE2="$W/fotos/2022-08-06 Sommerfest"; FE3="$W/fotos/2023-06-03 Frühlingsfest"
img fest-sommer-1  "$(find_src "$FE2" IMG_3965)" 0 1400 700
img fest-sommer-2  "$(find_src "$FE2" IMG_3924)" 0 1400 700
img fest-musik     "$(find_src "$FE2" IMG_3971)" 0 1400 700
img fest-kuchen    "$(find_src "$FE1" fruehlingsfest22_4)" 0 1400 700
img fest-tombola   "$(find_src "$FE3" fruehlingsfest23_101)" 0 1400 700
img fest-zapfen    "$(find "$W/fotos" -iname '054A8087.*' | head -1)" 0 1400 700
img preis-2023     "$(find_src "$W/fotos/2023 preisverleihung" preis2023_100)" 0 1400 700

echo "Fertig."
