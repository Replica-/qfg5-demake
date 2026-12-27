# all the walks through klein, one after the other: walk2.sh [models]
P="Repaint these four pictures of the same low polygon 3D game figure, walking, as a hand painted gouache character from a 1990s Sierra VGA adventure game. Exactly the same four poses in the same places, same clothes, same colours, keep the plain flat bright green screen background, no ground, no shadow. Natural anatomy, realistic hands, soft cloth folds, soft neutral side light from the left, visible brush strokes, no outlines."
declare -A W
W[70]="Bearded greek townsman, long dark hair tied back, coarse linen shirt, open purple waistcoat, brown knee breeches, dark wristbands, laced sandals."
W[71]="Greek townsman with dark hair tied back and a small goatee, grey shirt, open dark green waistcoat, purple knee breeches, dark wristbands, laced sandals."
W[73]="Young clean shaven greek townsman with short blond hair, light blue shirt, open dark blue waistcoat, olive green knee breeches, golden bracelets, laced sandals."
W[103]="Greek townswoman with ash blond wavy hair to the shoulders, white blouse with short puffed sleeves, brown bodice, a plain red sash wound around the waist in every one of the pictures, no hanging sash ends, long white skirt with a tan hem, sandals."
W[104]="Greek townswoman with dark brown wavy hair to the shoulders, white blouse with short puffed sleeves, dark purple bodice, long white skirt with a dusky pink hem, sandals."
W[105]="Greek townswoman with red wavy hair to the shoulders, sleeveless white blouse, green bodice, a plain red sash wound around the waist in every one of the pictures, no hanging sash ends, long cream skirt with a yellow hem, sandals."
W[113]="Athletic young MAN with short blond hair, strong square jaw, thick neck and muscular arms, comically disguised as a harem dancer: a padded dark turquoise costume top with swirls, short open purple vest, golden belt, purple loincloth, long wide turquoise harem trousers, bare feet."
cd /e/Development/qfg5-demake
VS=${VS:-side front back}; for m in ${*:-70 71 73 103 104 105 113}; do for v in $VS; do case $v in side) s=" Seen exactly from the side, in profile, walking to the right.";; front) s=" Seen from the front.";; back) s=" Seen from behind, back of the head, no face.";; esac
 P2="$P"; [[ $m = 105 || $m = 113 ]] && P2="${P//bright green screen/bright blue screen}"
 for h in 0 1; do bash build/folk/kw.sh w${m}_${v}_$h walk_${m}_${v}_$h.png "$P2 ${W[$m]}$s" & done; wait; done; done
echo DONE
