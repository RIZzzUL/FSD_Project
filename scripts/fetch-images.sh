#!/usr/bin/env bash
# fetch-images.sh — pull real product thumbnails from Wikipedia (REST summary
# API) into the web app's public/images tree, then emit CREDITS.md.
# Usage: bash scripts/fetch-images.sh   (run from repo root)

set -u
UA="PackWise-SIH26236/0.1 (student educational project; contact: team)"
OUT_ROOT="07_LANDING/web/public/images"
mkdir -p "$OUT_ROOT/commodities" "$OUT_ROOT/materials"

CREDITS="$OUT_ROOT/CREDITS.md"
{
  echo "# Image credits"
  echo
  echo "All photographs fetched from Wikipedia/Wikimedia Commons via the REST"
  echo "summary API on $(date -u +%Y-%m-%d). Each file's source article is listed;"
  echo "see the article page for the author and licence (public domain or CC BY / CC BY-SA)."
  echo
  echo "| File | Source article |"
  echo "|---|---|"
} > "$CREDITS"

fetch() { # $1 = wikipedia article title, $2 = output path, $3 = article label
  local title="$1" out="$2" label="$3" url
  # Idempotent: never re-download or delete a file we already have.
  if [ -s "$out" ]; then echo "SKIP $(basename "$out")"; return 0; fi
  # Polite pacing + retries: the REST API throttles bursts of ~30 calls.
  for attempt in 1 2 3; do
    url=$(curl -s -H "User-Agent: $UA" \
      "https://en.wikipedia.org/api/rest_v1/page/summary/$title" \
      | python3 -c "import sys,json
try:
    d=json.load(sys.stdin)
    img=(d.get('thumbnail') or d.get('originalimage') or {})
    print(img.get('source',''))
except Exception:
    print('')" 2>/dev/null)
    if [ -n "$url" ] && curl -sL -H "User-Agent: $UA" "$url" -o "$out" && [ -s "$out" ]; then
      grep -q "$(basename "$out")" "$CREDITS" || \
        echo "| $(basename "$out") | [$label](https://en.wikipedia.org/wiki/$title) |" >> "$CREDITS"
      echo "OK   $out"
      sleep 0.6
      return 0
    fi
    sleep $((attempt * 2))
  done
  echo "MISS $label"
  rm -f "$out"
  return 1
}

# --- commodities -----------------------------------------------------------
C="$OUT_ROOT/commodities"
fetch Mango                          "$C/mango.jpg"            "Mango"
fetch Banana                         "$C/banana.jpg"           "Banana"
fetch Papaya                         "$C/papaya.jpg"           "Papaya"
fetch Apple                          "$C/apple.jpg"            "Apple"
fetch Pomegranate                    "$C/pomegranate.jpg"      "Pomegranate"
fetch Guava                          "$C/guava.jpg"            "Guava"
fetch Tomato                         "$C/tomato.jpg"           "Tomato"
fetch Potato                         "$C/potato.jpg"           "Potato"
fetch Onion                          "$C/onion.jpg"            "Onion"
fetch Spinach                        "$C/spinach.jpg"          "Spinach"
fetch Carrot                         "$C/carrot.jpg"           "Carrot"
fetch Eggplant                       "$C/brinjal.jpg"          "Eggplant (brinjal)"
fetch Bell_pepper                    "$C/capsicum.jpg"         "Bell pepper (capsicum)"
fetch Cauliflower                    "$C/cauliflower.jpg"      "Cauliflower"
fetch Bitter_melon                   "$C/bitter-gourd.jpg"     "Bitter melon (karela)"
fetch Pea                            "$C/green-peas.jpg"       "Pea"
fetch Cashew                         "$C/cashew.jpg"           "Cashew"
fetch Almond                         "$C/almonds.jpg"          "Almond"
fetch "Peanut"                       "$C/groundnut.jpg"        "Peanut (groundnut)"
fetch Raisin                         "$C/raisins.jpg"          "Raisin"
fetch "Date_(fruit)"                 "$C/dates.jpg"            "Date (dried)"
fetch Walnut                         "$C/walnuts.jpg"          "Walnut"
fetch Pistachio                      "$C/pistachio.jpg"        "Pistachio"
fetch Wheat_flour                    "$C/wheat-flour.jpg"      "Wheat flour"
fetch Rice                           "$C/rice.jpg"             "Rice"
fetch Maize                          "$C/maize-flour.jpg"      "Maize"
fetch Sorghum_bicolor                "$C/sorghum.jpg"          "Sorghum (jowar)"
fetch Finger_millet                  "$C/ragi.jpg"             "Finger millet (ragi)"
fetch Milk                           "$C/milk.jpg"             "Milk"
fetch Paneer                         "$C/paneer.jpg"           "Paneer"
fetch Ghee                           "$C/ghee.jpg"             "Ghee"
fetch "Dahi_(yogurt)"                 "$C/curd.jpg"             "Curd (dahi)"
fetch Khoa                           "$C/khoa.jpg"             "Khoa (mawa)"
fetch Chickpea                       "$C/chana-dal.jpg"        "Chana dal"
fetch Puffed_rice                    "$C/puffed-rice.jpg"      "Puffed rice (murmura)"
fetch Flattened_rice                 "$C/poha.jpg"             "Flattened rice (poha)"
fetch Sago                           "$C/sago.jpg"             "Sago (sabudana)"
fetch Papadum                        "$C/papad.jpg"            "Papad"
fetch Biscuit                        "$C/biscuit.jpg"          "Biscuit"
fetch Bombay_mix                     "$C/namkeen.jpg"          "Namkeen / Bombay mix"
fetch Potato_chip                    "$C/chips.jpg"            "Potato chips"
fetch Murukku                        "$C/murukku.jpg"          "Murukku"
fetch Mixture                        "$C/mixture.jpg"          "Mixture (snack)"
fetch Amaranth                       "$C/amaranth-sorghum.jpg" "Amaranth grain"

# --- materials --------------------------------------------------------------
M="$OUT_ROOT/materials"
# Material articles are chosen to show real packaging, not chemical structure
# diagrams (e.g. the PET article's thumbnail is its structural formula).
fetch Aluminium_foil                 "$M/foil-laminate.jpg"    "Aluminium foil laminate"
fetch Metallised_film                "$M/metallized-film.jpg"  "Metallised film"
fetch Ethylene_vinyl_alcohol         "$M/evoh-barrier.jpg"     "EVOH"
fetch Bioplastic                     "$M/pla-film.jpg"         "PLA / biodegradable film"
fetch Plastic_bag                    "$M/ldpe-bag.jpg"         "LDPE bag"
fetch Jerrycan                       "$M/hdpe-bottle.jpg"      "HDPE container"
fetch Plastic_bottle                 "$M/pet-bottle.jpg"       "PET bottle"
fetch Polypropylene                  "$M/bopp-film.jpg"        "BOPP (polypropylene)"
fetch Plastic_wrap                   "$M/pvc-film.jpg"         "PVC / plastic wrap"

echo "---- done: $(find "$OUT_ROOT" -name '*.jpg' | wc -l | tr -d ' ') images"
