# REGISSEUR — keurt het beeld

## Doel
Een strenge, onafhankelijke beoordeling van het beeld tegen moodboard en rubric. Wie en hoe: **`.claude/agents/ew-regisseur.md`**
(niet hier kopiëren). Werkwijze en regels: `werkwijze/WERKWIJZE.md`.

## Binnen
Alleen: rubric, moodboard (met referentiebeelden), foto's, video's en **alle** metingen van deze versie (ook perf;
ijking 2026-12-08: zonder perf-meting scoorden twee regisseurs L10 verschillend), plus de foto's van de vorige gekeurde versie. **Niet** de versie-README
of eigen scores van de maker.

## Stappen (kort; regels in `werkwijze/WERKWIJZE.md` §4, de agent heeft de details)
1. **Twee verse regisseurs** (sterk model), onafhankelijk, met dezelfde input; nooit dezelfde als eerder.
2. Elk: eerst het moodboard keuren, dan elk rubricpunt 0/1/2 met één zin waarom, en per punt **beter / gelijk /
   slechter** dan de vorige gekeurde versie (foto's naast elkaar).
3. Per punt gelijk = die uitslag. Verschil op een punt: een **derde verse regisseur** beslist alleen over die punten.
4. **Af = elk rubricpunt een 2.** Anders "niet af" met de verbeteringen in volgorde. Ook eerder gehaalde punten opnieuw.
5. **Stopregel** na 3 keurrondes zonder "af" (zie WERKWIJZE §4): de hoofdsessie beslist; besluit in DECISIONS.

## Uit
`docs/moodboards/<onderwerp>/OORDEEL_vNN.md` (alle oordelen + uitslag + keurronde n) en de scores op de bon. Af: naar OPLEVERING. Niet af: terug naar BOUW.

## Mag NIET
Code of werk aanpassen; zich laten overtuigen door uitleg; de rubric veranderen.

## Volgende
OPLEVERING (af) of BOUW (niet af).
