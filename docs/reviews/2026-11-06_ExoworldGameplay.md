# Code-review `Source/ExoworldGameplay/` (2026-11-06)

Roadmappunt: *Programmer: code-review + refactorvoorstel voor Source/ExoworldGameplay/*.
Gelezen: alle 55 bestanden (~8.200 regels) van de module, plus `Source/ExoWorld/` (template + `Variant_*`), `Config/*.ini`
en een binaire zoekactie in `Content/`. Er is niets gewijzigd, gebouwd of gestart. Twijfelgevallen over de API zijn
nagekeken in de engine-bron van UE 5.8 (`AnimMontage.cpp`, `AnimInstance.h`, `Controller.cpp`, `Actor.h`, `CharacterMovementComponent.h`).

Algemeen oordeel: de code is netjes. Alle UObject-leden die blijven bestaan zijn `UPROPERTY` + `TObjectPtr` of `TWeakObjectPtr`,
timers gebruiken `CreateWeakLambda`/`CreateUObject` en er zijn geen deprecated calls gevonden. De echte risico's
zitten in de samenwerking tussen de systemen (wie mag wat wanneer), in World Partition-streaming en in harde
asset-paden in C++.

Ernst: **hoog** = merkbare bug in normaal spel · **middel** = bug in een randgeval, of iets dat bij groei pijn doet · **laag** = opruimen/kwaliteit.

---

## Top-5: nu de moeite waard

| # | Wat | Ernst | Werk |
|---|---|---|---|
| 1 | **Water wordt maar één keer gezocht** (`EWCharacter.cpp:474-485`). Zodra er één watervlak gevonden is, zoekt hij nooit meer. Water in later geladen WP-cellen (IJssel, grachten) werkt dan niet (geen waden, geen zwemmen). Zonder water loopt er bovendien elke 2 s een `TActorIterator<AActor>` over de hele wereld. | hoog | ½ dag |
| 2 | **Acties worden niet tegen elkaar afgeschermd.** E (interactie) kan tijdens ladder of klimmen, C (hurken) tijdens zitten of een interactie, en springen/traversal tijdens het uitlijnen van een interactie. Een actieve lock-on draait het personage tijdens zitten, ladder en hangen naar het doelwit (`bUseControllerDesiredRotation`). Zie B1-B3. | hoog | 1 dag |
| 3 | **`WaitForGround` met zoeken van boven vindt het landschap niet als er iets boven staat** (`EWCharacter.cpp:343-352`). `LineTraceMultiByChannel` stopt bij de eerste *blokkerende* hit (dak of boom), dus het landschap komt nooit in `Hits`. Na 30 s valt de speler. Dit raakt elke teleport (`ew.TestWalk`, later snel reizen). | middel | 1-2 uur |
| 4 | **Harde `/Game/...`-paden in constructors** (`ConstructorHelpers` in Character, Pickup, SitComponent, LadderComponent, Door/Seat/Ladder/Switch/Pushable). `Content/` staat niet in git, dus een schone checkout geeft CDO-fouten bij het laden, en een verplaatste asset breekt stil. Zet ze in een `UDeveloperSettings` of DataAsset met `TSoftObjectPtr`. | middel | ½ dag |
| 5 | **`Variant_*` verwijderen.** Er wordt niets naar verwezen (zie de sectie Variant_*). Dat scheelt ~6.200 regels C++, 3 kaarten en ~7,5 MB content, plus de afhankelijkheden van AIModule/StateTree in `ExoWorld.Build.cs`. | laag risico | 1 uur + editorcyclus |

Daarna (in deze volgorde): S1/S2 (save-robuustheid), A1 (lichaamslaag cachen, nodig vóór NPC's de AnimBP delen), C2 (stamina), L1 (ladder).

---

## Bevindingen per onderwerp

### W: water en zwemmen (`EWCharacter.cpp`)

**W1. `Private/EWCharacter.cpp:474-485`, hoog: watervlakken één keer gezocht, nooit ververst**
`if (WaterActors.Num() == 0 && ...)`: na de eerste vondst wordt nooit meer gezocht. Bij World Partition missen latere
cellen hun water dus. Ongeldige `TWeakObjectPtr`s blijven in de lijst staan. Zonder water (`L_Proving_Flat`) loopt er elke 2 s een
iterator over alle actors (bij duizenden WP-actors een piek van enkele ms).
*Voorstel:* laat watervlakken zich melden: een kleine `UEWWaterSubsystem` (UWorldSubsystem, mag in ExoworldWorld)
met `Register/Unregister` in BeginPlay/EndPlay van een `UEWWaterComponent` of `AEWWaterBody`, of via
`World->AddOnActorSpawnedHandler` + `OnLevelAdded`. Nog goedkoper: geef het water een query-only
collisionkanaal `EWWater` (alleen overlap) en meet met één verticale trace/overlap op dat kanaal. Dan is er geen lijst nodig.

**W2. `Private/EWCharacter.cpp:498`, laag:** `Level < 1.f` als "beek-uitzondering" is een magisch getal. Gebruik een tag of vlag op het water (bijv. `EWWater.NoWade`).

**W3. `Private/EWCharacter.cpp:457`, laag:** het commentaar "zwemmen bestaat nog niet" klopt niet meer.

**W4. `Private/EWCharacter.cpp:564`, laag:** zwemloop via `PlaySlotAnimationAsDynamicMontage(..., LoopCount 1000)`. Dat werkt,
maar het is dezelfde truc als bij zitten en hangen (`EWSitComponent.cpp:79`, `EWClimbComponent.cpp:375`). Op termijn horen zwemmen, hangen en zitten
als toestand in de AnimBP (state machine / Chooser), niet als eindeloze montage. Dan kan een andere montage ze ook niet per ongeluk afbreken.

### B: samenwerking van acties (Character, Interactor, CameraRig)

**B1. `Private/EWCharacter.cpp:246-255` (DoInteract), `287-309` (DoToggleCrouch), `194-219` (DoJumpStart), hoog**
- `DoInteract` controleert alleen `Sit`. Op een ladder of hangend aan een richel start E een geanimeerde interactie
  (`BeginAnimatedInteraction` zet de actor met een sweep naar een stand-plek terwijl de beweging `MOVE_Flying` is).
  `UEWInteractorComponent` blijft ook tijdens ladder, klimmen en traversal focus zoeken en de prompt tonen.
- `DoToggleCrouch` controleert `Ladder` en `Climb`, maar niet `Sit` en `Interactor->IsBusy()`. Hurken op de bank
  verkleint de capsule onder het zitten. Na het opstaan staat hij gehurkt.
- `DoJumpStart` controleert `Interactor->IsBusy()` niet. Springen of traversal tijdens het uitlijnen of een oppak-animatie
  vecht met `SetActorLocationAndRotation` in `EWInteractorComponent.cpp:49`.

*Voorstel (refactor):* één plek die zegt wat het personage nu doet. Er is al GAS, dus gebruik loose gameplay-tags
op de ASC: `State.Sitting`, `State.OnLadder`, `State.Climbing`, `State.Traversing`, `State.Interacting`, `State.Swimming`.
Elke component zet en wist zijn tag, en `AEWCharacter` heeft één `bool CanStartAction(FGameplayTag Action)` met een
blokkeertabel. Later kunnen abilities (gevecht, magie) dezelfde tags gebruiken als `ActivationBlockedTags`. Laat de
interactor in `TickComponent` niets zoeken zolang een van die tags actief is.

**B2. `Private/EWCameraRigComponent.cpp:220-240` + `Private/EWCharacter.cpp:440`, middel: lock-on draait het personage tijdens zitten, ladder en hangen**
Lock-on zet `bUseControllerDesiredRotation = true`, en `UpdateMovement` zet de draaisnelheid op de grond en in `MOVE_Flying` op
`-1` (direct). De CMC draait de actor dan elke frame naar de camera, ook op de bank (`Sit` zet de rotatie alleen tijdens
het omdraaien), hangend aan een richel (`Climb` zet de rotatie alleen tijdens Grabbing) en op de ladder.
*Voorstel:* stop of pauzeer de lock-on bij het begin van Sit, Ladder, Climb en Interact (`CameraRig->ClearLockOn()` of een
`SuspendStrafing`), of zet de draaisnelheid op 0 zolang een van de B1-tags actief is.

**B3. `Private/EWCharacter.cpp:518-552`, middel: zwemmen en klimmen lopen door elkaar**
Grijpt de speler vanuit het water een richel (`DoJumpStart` → `TryGrabLedge`), dan blijft `bSwimming` waar (de modus is nog
steeds `MOVE_Flying`). `UpdateSwimming` blijft dan `Velocity.Z` naar het wateroppervlak sturen terwijl `Climb` hem vasthoudt. Dit valt onder
B1: met een `State.Climbing`-tag kan `UpdateSwimming` stoppen (en de zwem-slot afbreken).

### G: grond zoeken / teleport

**G1. `Private/EWCharacter.cpp:343-352`, middel (top-5 #3)**
Een multi-trace op `ECC_Visibility` levert overlaps en hoogstens één blokkerende hit op. Bij `SearchAbove > 200` telt alleen
het landschap, dus een dak of boom erboven geeft "geen grond", 300 pogingen en daarna een val.
*Voorstel:* blijf single-tracen en voeg elke niet-landschap-hit toe aan `Params.AddIgnoredComponent(...)` tot je landschap of niets raakt
(max ~8 keer), of gebruik `ALandscapeProxy::GetHeightAtLocation`.

**G2. `Private/EWCharacter.cpp:346`, laag:** `GetClass()->GetName().Contains("Landscape")` is een string-vergelijking per hit.
Gebruik `Hit.GetActor() && Hit.GetActor()->IsA<ALandscapeProxy>()` (module `Landscape` toevoegen) of `IsA<ULandscapeHeightfieldCollisionComponent>()`.

### C: AEWCharacter overig

**C1. `Private/EWCharacter.cpp:45-48`, middel (top-5 #4):** zwemanimaties via `ConstructorHelpers` uit `/Game/FreeAnimationLibrary`.
Hetzelfde patroon staat in `EWPickup.cpp:28,48-58`, `EWSitComponent.cpp:24-26`, `EWLadderComponent.cpp:23`,
`EWDoor.cpp:30-35`, `EWSeat.cpp:25-26`, `EWLadder.cpp:24-25`, `EWSwitch.cpp:18-20`, `EWPushable.cpp:12-13` en `EWLockOnDummy.cpp:15`.
Engine-shapes (`/Engine/BasicShapes`) zijn geen probleem, `/Game/...` wel: die staat niet in git, dus een checkout zonder Content geeft CDO-fouten.
Het laadt ook animaties zodra de klasse geladen wordt.
*Voorstel:* `UEWGameplaySettings : UDeveloperSettings` (Config=Game, `DefaultGame.ini`) met `TSoftObjectPtr<UAnimSequenceBase>`
per rol (Swim, Sit, Ladder, Pickup) en `TSoftObjectPtr<UMaterialInterface> DebugWood`. De componenten lezen dat in BeginPlay
(sync laden mag daar, of async via `FStreamableManager`). Dan staan de paden in een ini in git, en een script in `Tools/` kan ze controleren.

**C2. `Private/EWCharacter.cpp:611-639`, middel: stamina wordt elke frame gezet, ook als hij vol is**
Bij volle stamina is `NewStamina = Max + Regen*dt`, dus `!= Stamina`. `SetNumericAttributeBase` loopt dan elke frame
(de attributenset klemt het af). Dat kost weinig, maar elke toekomstige `OnAttributeChange`-luisteraar (HUD, AnimBP) vuurt dan 60x per seconde.
*Voorstel:* `NewStamina = FMath::Clamp(NewStamina, 0, Attributes->GetMaxStamina())` vóór de vergelijking. Overweeg later een
periodiek GameplayEffect voor herstel en verbruik (dan doen buffs en debuffs vanzelf mee).

**C3. `Private/EWCharacter.cpp:437-438`, laag:** `CalculateMaxSpeed()` wordt twee keer per frame berekend, met daarin `IsOverburdened()` (loopt de
inventaris door) en `CalculateDirection`. Bereken het één keer in een lokale variabele. Laat de inventaris ook `TotalWeight` cachen en
bijwerken in Add/Remove/SetEntries.

**C4. `Private/EWCharacter.cpp:569-609` + `Private/EWAnimInstance.cpp:134-166`, laag: dubbele duw-trace.** Character en AnimInstance
doen elke frame bijna dezelfde heup-trace. Laat het Character het resultaat bewaren (`GetPushContact()`), dan leest de AnimInstance het.
Dat is één trace minder en de handen en de duwsnelheid komen altijd overeen.

**C5. `Private/EWCharacter.cpp:642-709`, laag:** testcommando's (`ew.TestWalk`, en ook `ew.TestInteract`, `ew.TestPutDown`, `ew.TestClimb`
in de andere bestanden) worden ook in Shipping meegebouwd. Zet ze in een apart `Private/Debug/EWDebugCommands.cpp`
binnen `#if !UE_BUILD_SHIPPING`. De lambdas vangen een kale `UWorld*` op. Dat gaat goed omdat de timer met de wereld verdwijnt,
maar `TWeakObjectPtr<UWorld>` is netter.

**C6. `Public/EWCharacter.h:127`, laag:** `DoPutDown` is als enige `Do*` geen `UFUNCTION(BlueprintCallable)`. Dat is inconsistent.

### A: lichaamslaag (`EWAnimInstance`)

**A1. `Private/EWAnimInstance.cpp:349-379, 390-400, 451-458, 526-533`, middel (bij NPC's): botreferenties per evaluatie opnieuw opgezocht**
Elke frame worden op de animatiethread 7 + 4 + 2×3 + 3 `FBoneReference`s gebouwd (deels met `FString::Printf` → `FName`) en
`Initialize`d. `FCSPose::InitPose` + `ConvertComponentPosesToLocalPoses` lopen tot 3 keer (lichaam, hand 1, hand 2), en in de lus
wordt per bot een `TArray<FBoneTransform>` gealloceerd (`:376`). Voor één speler is dat te verwaarlozen, maar zodra NPC's deze AnimBP delen
loopt het op.
*Voorstel:* cache de `FCompactPoseBoneIndex`en in de proxy (opnieuw berekenen als `RequiredBones.GetSerialNumber()` verandert,
of in een override van `CacheBones`), gebruik één `FCSPose` voor lichaam + beide handen en één conversie aan het eind, en een
`TArray<FBoneTransform, TInlineAllocator<8>>`.

**A2. `Private/EWAnimInstance.cpp:102-104`, laag (bij NPC's middel):** 6 traces per frame op de gamethread (duwen 1, muur 3,
schouder 2), per instantie. Zet de omgevingssensoren bij NPC's op een lager tempo (bijv. om de 3 frames, of op basis van
`URO`/significance), of maak ze uit te zetten per instantie.

**A3. `Private/EWAnimInstance.cpp:171, 288`, `EWLadderComponent.cpp:135`, `EWClimbComponent.cpp:426`, laag:** `ew.InteractDebug` wordt vier keer
met `static const IConsoleVariable* = FindConsoleVariable(...)` opgezocht, terwijl het `TAutoConsoleVariable` in
`EWInteractorComponent.cpp:28` staat. Zet `extern TAutoConsoleVariable<int32> CVarEWInteractDebug;` in een gedeelde `EWDebug.h`.

### I: interactie, inventaris en voorwerpen

**I1. `Public/EWInteractorComponent.h:13-17, 119`, laag: `Choice` is geen UPROPERTY.** `FEWInteractionAnimationChoice` bevat
`FEWInteractionAnimation` met `TObjectPtr<UAnimSequenceBase>`. Omdat `Choice` een gewone struct-member is, ziet de GC die verwijzingen niet.
Nu blijft de animatie bestaan via de interactable of de CDO van `AEWPickup`, maar dat is toeval.
*Voorstel:* maak er een `USTRUCT()` van met `UPROPERTY(Transient) FEWInteractionAnimationChoice Choice;`.

**I2. `Private/EWInteractorComponent.cpp:172, 226`, laag:** er wordt gedeeld door `Settings.PlayRate`, en die wordt alleen in de editor begrensd
(`ClampMin = 0.1`), niet als Blueprint hem zet (`BlueprintReadWrite`). Gebruik `FMath::Max(PlayRate, 0.1f)`.

**I3. `Private/EWInteractorComponent.cpp:392` en `Private/EWCameraRigComponent.cpp:185`, laag:** `FMath::Acos(Dot)` zonder clamp. Bij
afrondingsfouten (Dot iets > 1) komt er NaN uit, en dan valt het kandidaat-doel stil weg. Gebruik `FMath::Acos(FMath::Clamp(Dot, -1.f, 1.f))`.

**I4. `Private/EWPickup.cpp:142-145`, laag:** na het laden zet `OnStateLoaded` wel de vorm terug, maar niet `SetupInteractionAnimation()`.
Het handdoel en de keuze bukken/reiken blijven dan bij de oude vorm.

**I5. `Private/EWPickup.cpp:153` en `Private/EWAppearanceComponent.cpp:68-69`, laag:** `LoadSynchronous` tijdens het spelen geeft een hapering
bij een niet-geladen mesh of MetaHuman. Voor neerleggen nu acceptabel. Voor uiterlijk wisselen liever `FStreamableManager::RequestAsyncLoad`.

**I6. `Private/EWAppearanceComponent.cpp:121`, laag:** `VisibilityBasedAnimTickOption = AlwaysTickPoseAndRefreshBones` wordt niet
teruggezet bij `SetAppearance(-1)`. Bewaar de oude waarde en zet die terug.

**I7. `Public/EWInteractableComponent.h:67`, laag:** `InteractionType` wordt overal gezet maar nergens gelezen. Het is bedoeld voor later
(UI/animatie). Laat het staan, maar noteer het in de roadmap, anders blijft het dode data.

**I8. `Public/EWPushable.h:10-11`, laag:** het commentaar zegt "De CharacterMovement duwt simulerende objecten vanzelf", maar
`bEnablePhysicsInteraction = false` (`EWCharacter.cpp:72`) en `UpdatePushing` duwt zelf. Pas het commentaar aan. De positie van
duwbare kisten wordt ook niet opgeslagen (geen `IEWSaveable`). Dat is een ontwerpkeuze, maar zet het in DECISIONS.

### L: ladder, zitten, klimmen, traversal

**L1. `Private/EWLadderComponent.cpp:98-101, 264-285`, middel:** verdwijnt de ladder tijdens het klimmen (destroy of WP-unload),
dan roept de tick `FinishLeaving()` aan. Die zet de mesh-hoogte terug, maar laat `MOVE_Flying` en de gepauzeerde montage staan. De speler
blijft dan zweven in een bevroren klimpose.
*Voorstel:* in `FinishLeaving`: is de modus nog `MOVE_Flying` en niet `bHandedOff`, zet dan `MOVE_Falling` en `Montage_Stop(BlendTime, Montage)`.

**L2. `Private/EWLadderComponent.cpp:250-261`, laag:** halverwege loslaten zet `MOVE_Falling`, maar de Leaving-fase zet de actor nog
`BlendTime` lang elke frame op `MoveFrom` (`:110`). Hij hangt dus 0,3 s stil in de lucht. Onderaan afstappen gebeurt zonder sweep (`:110`),
waardoor hij in een muur achter de ladder kan schuiven. Gebruik `bSweep = true` bij het afstappen en sla het vastzetten over bij loslaten.

**L3. `Private/EWClimbComponent.cpp:26`, laag:** de component tickt altijd. Dat is nodig voor het grijpen tijdens een val, maar `UpdateWallClearance`
doet in toestand None alleen nutteloos rekenwerk. Laat de functie meteen terugkeren als `State == None && WallOffset == 0`.

**L4. `Private/EWClimbComponent.cpp:189-191`, laag:** tijdens Hanging wordt niet gecontroleerd of `Ledge.Component` nog bestaat of
verplaatst is (bewegend platform, vernietigde muur). Dat is voor later. Laat los (`Drop()`) als de weak pointer stale is.

**L5. `Private/EWTraversalComponent.cpp:284-297`, laag:** `FindStartTime` doet per sprong tot ~60 keer
`ExtractRootMotionFromTrackRange`. Bij één druk op de knop is dat prima. Cache het eventueel per montage (afstand → starttijd-tabel).

### S: opslaan en laden

**S1. `Private/EWSaveSubsystem.cpp:244`, middel:** `Cast<IEWSaveable>(Actor)->OnStateLoaded()` geeft een null-deref als een Blueprint
de interface implementeert (`UINTERFACE(BlueprintType)` is in BP toe te voegen, en `Implements<>` is dan waar, maar de native cast is null).
*Voorstel:* maak `OnStateLoaded` een `UFUNCTION(BlueprintNativeEvent)` en roep `IEWSaveable::Execute_OnStateLoaded(Actor)` aan, of
controleer de cast op null. Voeg ook `meta=(CannotImplementInterfaceInBlueprint)` toe als BP-implementatie niet de bedoeling is.

**S2. `Private/EWSaveSubsystem.cpp:58, 136, 143, 160, 172`, middel:** de toestand en `RemovedActors` hangen aan de kale `GetFName()`,
over alle kaarten heen (de subsystem leeft in de GameInstance). In niet-WP-kaarten heten actors `EWPickup_2`, en een opgepakt voorwerp
in kaart A haalt dan in kaart B het voorwerp met dezelfde naam weg. WP-namen (UAID) botsen bijna nooit, maar debug- en testkaarten wel.
*Voorstel:* sleutel `MapPackage + "." + ActorName` (of `FSoftObjectPath(Actor)` zonder PIE-voorvoegsel).

**S3. `Private/EWSaveSubsystem.cpp:91`, laag:** `SaveGameToSlot` is synchroon (hapering bij F5 als de save groter wordt). Gebruik
`UGameplayStatics::AsyncSaveGameToSlot` met een callback voor de log.

**S4. `Private/EWSaveSubsystem.cpp:345`, laag:** de sorteervolgorde "Max* eerst" vergelijkt strings via `ToString()`. Dat werkt, maar
het is breekbaar bij nieuwe attributen. Zet de maxima expliciet eerst (lijst in de attributenset).

### M: overig

**M1. `Private/EWMontageUtils.cpp:6-49`, laag:** vergeleken met `UAnimMontage::CreateSlotAnimationAsDynamicMontage_WithBlendSettings`
(engine) ontbreken `Asset->CanBeUsedInComposition()`-controle en `CommonTargetFrameRate = First->GetSamplingFrameRate()`. Voeg die toe.
Dat voorkomt subtiele frame-afrondingen bij montages met verschillende framerates. `FEWMontagePart::Animation` is een kale pointer
in een gewone struct. Dat kan alleen omdat het stack-only gebruikt wordt; zet dat in het commentaar.

**M2. `ExoworldGameplay.Build.cs:10-26`, laag:** alles staat in `PublicDependencyModuleNames`. Alleen `Core`, `CoreUObject`, `Engine`,
`GameplayAbilities`, `GameplayTags`, `UMG` en `AnimGraphRuntime` (proxy-headers) zijn nodig in publieke headers.
`Slate`, `SlateCore`, `AnimationCore`, `MotionWarping`, `EnhancedInput` en `ExoworldWorld` kunnen naar `Private`. Dat geeft minder
hercompilatie in modules die van Gameplay afhangen (ExoworldEditor).

**M3. `Private/EWCameraRigComponent.cpp:27`, laag:** de rig tickt in `TG_PostPhysics` en zet daar `SetControlRotation`/`TargetArmLength`.
De SpringArm tickt in dezelfde groep zonder vaste volgorde, wat soms één frame vertraging geeft. Voeg in BeginPlay
`SpringArm->AddTickPrerequisiteComponent(this)` toe.

**M4. `Public/EWLockOnTargetComponent.h:31`, `Public/EWInteractableComponent.h:145`, laag:** statische registers. Ze werken (weak, gefilterd op
wereld), maar componenten uit editor- en preview-werelden komen er ook in. Als het aantal groeit, past een `UWorldSubsystem`
per wereld beter (en ruimtelijk per cel, zoals het commentaar al zegt).

---

## Variant_* (Epic-templatecode)

**Waar:** niet in `ExoworldGameplay`, maar in `Source/ExoWorld/Variant_Combat`, `Variant_Platforming`, `Variant_SideScrolling`
(87 bestanden, ~6.240 regels). Content: `Content/Variant_*` (3 kaarten `Lvl_Combat`, `Lvl_Platforming`, `Lvl_SideScrolling` + BP's),
`Content/__ExternalActors__/Variant_*` en `Content/__ExternalObjects__/Variant_*` (samen ~7,5 MB).

**Wat ik controleerde:**
- **Source:** geen enkele `#include` of klasse uit `Variant_*` wordt gebruikt buiten de Variant-mappen (ExoWorld*.h/.cpp, Core, Gameplay, World,
  Editor, plugins). Alleen `ExoWorld.Build.cs:26-41` noemt ze, als include-paden.
- **Config:** `DefaultEngine.ini` gebruikt `Lvl_ThirdPerson` als start- en editorkaart en `BP_ThirdPersonGameMode`. Geen enkele ini noemt
  Combat, Platforming of SideScrolling.
- **Content:** binair gezocht in alle 4.777 `.uasset`/`.umap` buiten de Variant-mappen naar Variant-paden en klassenamen
  (`CombatCharacter`, `SideScrollingCharacter`, `PlatformingGameMode`, `CombatLifeBar`, …): **0 treffers**. Ter controle vindt dezelfde
  zoekactie in `Content/Variant_Combat/Blueprints` wel `BP_CombatCharacter` enz.
- De template-BP's `BP_ThirdPersonGameMode`/`PlayerController` verwijzen via de `ActiveClassRedirects` naar `AExoWorldGameMode`/
  `AExoWorldPlayerController`. **Die blijven dus nodig.** `BP_ThirdPersonCharacter` erft van `AEWCharacter`.

**Conclusie: Variant_* kan weg.** Stappen (hoofdsessie, editor dicht):
1. Verwijder `Source/ExoWorld/Variant_*` en de include-paden in `ExoWorld.Build.cs:26-41`. Haal daarna `AIModule`, `StateTreeModule`
   en `GameplayStateTreeModule` uit de ExoWorld-module als niets anders ze gebruikt (de plugins StateTree/GameplayStateTree in de
   `.uproject` mogen blijven voor later NPC-gedrag).
2. Verplaats `Content/Variant_*` en `Content/__External{Actors,Objects}__/Variant_*` eerst naar een map buiten het project (Content
   staat niet in git, dus dit is de enige back-up naast OneDrive). Doe het met de editor dicht, of via de Content Browser
   (Delete, met een referentiecheck).
3. Bouwen, editor openen, `Lvl_ThirdPerson` en `L_Proving_Flat` laden en het log nakijken op "Failed to load".
4. Noteer het in DECISIONS/SESSION_LOG.

Bijvangst: `AExoWorldCharacter` (`Source/ExoWorld/ExoWorldCharacter.*`) wordt nergens meer gebruikt (geen content, geen code; de redirect
`TP_ThirdPersonCharacter → ExoWorldCharacter` wijst ernaar, maar `BP_ThirdPersonCharacter` is herouderd op `AEWCharacter`). Laat de klasse
voorlopig staan zolang de redirect bestaat. Hij kan weg als de redirect weg mag.

---

## Refactorvoorstel (in volgorde, elk los te doen)

1. **Actietoestand via GAS-tags** (lost B1-B3 en het lock-on-probleem op): `EWTags::State_*`, zetten en wissen in Sit, Ladder, Climb, Traversal,
   Interactor en Swimming, één `CanStartAction` in `AEWCharacter`, en de lock-on pauzeren bij `State.*`. Dit is ook de basis voor gevecht en magie.
2. **Watersubsystem** (W1): registratie in plaats van zoeken, of een query-kanaal `EWWater`.
3. **`UEWGameplaySettings`** (C1): alle standaard-animaties en debugmaterialen als soft references in `DefaultGame.ini`, weg uit de constructors.
4. **Debug apart** (C5, A3): `Private/Debug/EWDebugCommands.cpp` + `EWDebug.h` met de gedeelde cvars, alles binnen `#if !UE_BUILD_SHIPPING`.
   Character.cpp, Interactor.cpp en Climb.cpp worden zo ~250 regels korter.
5. **Lichaamslaag cachen** (A1/A2) vóór de NPC's deze AnimBP gaan delen.
6. **Save-sleutels per kaart + BP-veilige interface** (S1/S2), samen met een savetest in `Tools/Scripts/Run-Tests.ps1`
   (opslaan → kaart opnieuw openen → deur/voorwerp-toestand vergelijken).
