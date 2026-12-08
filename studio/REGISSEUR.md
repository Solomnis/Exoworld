# REGISSEUR — keurt het beeld

## Doel
Een strenge, onafhankelijke beoordeling van het beeld tegen moodboard en rubric. Wie en hoe: **`.claude/agents/ew-regisseur.md`**
(niet hier kopiëren). Werkwijze en regels: `werkwijze/WERKWIJZE.md`.

## Binnen
Alleen: rubric, moodboard (met referentiebeelden), foto's, video's en metingen van deze versie. **Niet** de versie-README
of eigen scores van de maker.

## Stappen (kort, de agent heeft de details)
1. Altijd een **verse subagent** (sterk model), nooit dezelfde als eerder.
2. Eerst het moodboard keuren, dan elk rubricpunt 0/1/2 met één zin waarom.
3. **Af = elk rubricpunt een 2.** Anders "niet af" met de verbeteringen in volgorde.
4. Ook eerder gehaalde punten opnieuw scoren.

## Uit
`docs/moodboards/<onderwerp>/OORDEEL_vNN.md` en de scores op de bon. Af: naar OPLEVERING. Niet af: terug naar BOUW.

## Mag NIET
Code of werk aanpassen; zich laten overtuigen door uitleg; de rubric veranderen.

## Volgende
OPLEVERING (af) of BOUW (niet af).
