; BP_ThirdPersonCharacter :: Get_PropertiesForAnimation (interface BPI_SandboxCharacter_Pawn)
; Geeft de Motion Matching-AnimBP (SandboxCharacter_CMC_ABP) de toestand van AEWCharacter.
; Enum-waarden (UserDefinedEnums uit het Game Animation Sample):
;   ByteToEnum gebruikt het volgnummer, niet de NewEnumeratorN-naam:
;   E_MovementMode: 0 = OnGround, 1 = InAir   E_Stance: 0 = Stand, 1 = Crouch
;   E_RotationMode: 0 = OrientToMovement, 1 = Strafe   E_MovementDirection: 0 = F
;   E_Gait: 0 = Walk, 1 = Run, 2 = Sprint (zelfde volgorde als EEWGait)
; Invoeren via de MCP: BlueprintTools.write_graph_dsl op de graph Get_PropertiesForAnimation.
(fn Get_PropertiesForAnimation ()
  (bind cmc (Variables|Character|GetCharacterMovement))
  (bind gait (Movement|GetGaitIndex))
  (bind strafing (Movement|IsStrafing))
  (bind (blocking walkable linetrace floordist linedist floorhit) (Utilities|Struct|BreakFindFloorResult (Class|CharacterMovementComponent|GetCurrentFloor cmc)))
  (bind (hitblocking overlap hittime hitdist hitloc impactpoint hitnormal impactnormal physmat hitactor hitcomp hitbone bone hititem elem face tracestart traceend) (Collision|BreakHitResult floorhit))
  (return (Utilities|Struct|MakeSCharacterPropertiesforAnimation
    (Utilities|Struct|MakeSPlayerInputState (Movement|WantstoSprint) (Movement|WantstoWalk) strafing false false)
    (Utilities|Enum|BytetoEnumE_MovementMode (select (Movement|IsMovingonGround cmc) 0 1))
    (Utilities|Enum|BytetoEnumE_Stance (Movement|GetStanceIndex))
    (Utilities|Enum|BytetoEnumE_RotationMode (select strafing 1 0))
    (Utilities|Enum|BytetoEnumE_Gait gait)
    (Utilities|Enum|BytetoEnumE_MovementDirection 0)
    (Transformation|GetActorTransform)
    (Class|MovementComponent|GetVelocity cmc)
    (Pawn|Components|CharacterMovement|GetCurrentAcceleration cmc)
    (Pawn|Components|CharacterMovement|GetMaxAcceleration cmc)
    (Class|CharacterMovementComponent|GetBrakingDecelerationWalking cmc)
    (Transformation|GetActorRotation)
    (Pawn|GetBaseAimRotation)
    (Movement|WasJustLanded)
    (Movement|GetLandVelocity)
    0.0
    impactnormal
    impactpoint)))
