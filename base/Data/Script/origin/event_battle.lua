require 'origin.common'

function BATTLE_SCRIPT.Test(owner, ownerChar, context, args)
  PrintInfo("Test")
end

LayeredSegmentType = luanet.import_type('RogueEssence.LevelGen.LayeredSegment')
SingularSegmentType = luanet.import_type('RogueEssence.LevelGen.SingularSegment')
LoadGenType = luanet.import_type('RogueEssence.LevelGen.LoadGen')
ChanceFloorGenType = luanet.import_type('RogueEssence.LevelGen.ChanceFloorGen')
ScriptZoneStepType = luanet.import_type('RogueEssence.LevelGen.ScriptZoneStep')

function BATTLE_SCRIPT.SecretSlab(owner, ownerChar, context, args)
  -- Lua script: Will list out all restrictions the player needs to abide by to get to the dungeon's golden chamber, also keep track of which restrictions are met?
  -- If the dungeon doesn't have a golden chamber, just say it's blank.
  -- Alternatively, let this one show altpaths, potential raremons, unown, and questmons
  
  local emoteData = _DATA:GetEmote("question")
  context.User:StartEmote(RogueEssence.Content.Emote(emoteData.Anim, emoteData.LocHeight, 1))
  SOUND:PlayBattleSE("EVT_Emote_Confused")
  GAME:WaitFrames(60)
  
  local total_str = ""
  local got_unown = false
  
  -- iterate all structures past index 1 for the zone
  for ii=1, _ZONE.CurrentZone.Segments.Count - 1, 1 do
    
    local segment = _ZONE.CurrentZone.Segments[ii]
    local seg_type = LUA_ENGINE:TypeOf(segment)
    
    -- is it layered?  there's a secret path
    if seg_type == luanet.ctype(LayeredSegmentType) then
      
      total_str = total_str .. STRINGS:Format(RogueEssence.StringKey("SIGN_SLAB_EXIT_SECRET"):ToLocal()) .. "\n"
      
    elseif seg_type == luanet.ctype(SingularSegmentType) then
      
      local floor = segment.BaseFloor
      local floor_type = LUA_ENGINE:TypeOf(floor)
      
      -- singular segment that's a single load gen?  it's a secret room
      if floor_type == luanet.ctype(LoadGenType) then
        total_str = total_str .. STRINGS:Format(RogueEssence.StringKey("SIGN_SLAB_ROOM_SECRET"):ToLocal()) .. "\n"
      elseif floor_type == luanet.ctype(ChanceFloorGenType) and got_unown == false then
        
        local chance_floor = floor.Spawns:GetSpawn(0)
        local mob_spawn_priority = RogueElements.Priority(1, 2)
        local spawn_step = chance_floor.GenSteps:Get(mob_spawn_priority, 0)
        local pool_spawn = spawn_step.Spawns:GetSpawn(0)
        
        local all_unown = ""
        for jj=0, pool_spawn.Spawns.Count - 1, 1 do
          local member_spawn = pool_spawn.Spawns:GetSpawn(jj)
          local spawn = member_spawn.Spawn
          local mon_id = spawn.BaseForm.Form
          
          if mon_id == 26 then
            all_unown = all_unown .. "!"
          elseif mon_id == 27 then
            all_unown = all_unown .. "?"
          else
            all_unown = all_unown .. string.char(65 + mon_id)
          end
        end
        
        
        total_str = total_str .. STRINGS:Format(RogueEssence.StringKey("SIGN_SLAB_MYSTERIOSITY"):ToLocal(), all_unown) .. "\n"
        got_unown = true
      end
    end
  
  end
  
  local main_segment = _ZONE.CurrentZone.Segments[0]
  for ii=1, main_segment.ZoneSteps.Count - 1, 1 do
    -- check for zone steps on the main path that trigger a legendary encounter, and check against their presence
    local zone_step = main_segment.ZoneSteps[ii]
    local step_type = LUA_ENGINE:TypeOf(zone_step)
    if step_type == luanet.ctype(ScriptZoneStepType) then
      if zone_step.Script == "RoamingLegend" then
        local roaming_args = load("return " .. zone_step.ArgTable)()
        if SV.roaming_legends[roaming_args.SaveVar] == false then
          total_str = total_str .. STRINGS:Format(RogueEssence.StringKey("SIGN_SLAB_LEGEND_CHASE"):ToLocal()) .. "\n"
        end
      elseif zone_step.Script == "HiddenLegend" then
        local roaming_args = load("return " .. zone_step.ArgTable)()
        if SV.roaming_legends[roaming_args.SaveVar] == false then
          total_str = total_str .. STRINGS:Format(RogueEssence.StringKey("SIGN_SLAB_LEGEND_HIDE"):ToLocal()) .. "\n"
        end
      end
    end
  end
  
  total_str = STRINGS:ShiftString(total_str, 57344)
  
  SOUND:PlaySE("Menu/Skip")
  UI:SetCustomMenu(_MENU:CreateNotice(owner:GetDisplayName(), total_str))
  UI:WaitForChoice()
  
  context.CancelState.Cancel = true
end

function BATTLE_SCRIPT.LegendInteract(owner, ownerChar, context, args)
  
  TASK:WaitTask(context.Target:RemoveStatusEffect("invisible", false))
  local emoteData = _DATA:GetEmote("exclaim")
  context.User:StartEmote(RogueEssence.Content.Emote(emoteData.Anim, emoteData.LocHeight, 1))
  SOUND:PlayBattleSE("EVT_Emote_Exclaim_2")
  GAME:WaitFrames(60)
  
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_LEGEND_HIDE_001"):ToLocal()))
  
  local actionScript = RogueEssence.Dungeon.BattleScriptEvent(args.ActionScript)
  TASK:WaitTask(PMDC.Dungeon.BaseRecruitmentEvent.DungeonRecruit(owner, ownerChar, context.Target, actionScript))
  SV.roaming_legends[args.SaveVar] = true
end


function BATTLE_SCRIPT.AllyInteract(owner, ownerChar, context, args)
  COMMON.DungeonInteract(context.User, context.Target, context.CancelState, context.TurnCancel)
end

function BATTLE_SCRIPT.ShopkeeperInteract(owner, ownerChar, context, args)

  if COMMON.CanTalk(context.Target) then
	local security_state = COMMON.GetShopPriceState()
    local price = security_state.Cart
    local sell_price = COMMON.GetDungeonSellPrice()
  
    local oldDir = context.Target.CharDir
    DUNGEON:CharTurnToChar(context.Target, context.User)
	
    if sell_price > 0 then
      context.TurnCancel.Cancel = true
      UI:SetSpeaker(context.Target)
	  UI:ChoiceMenuYesNo(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_SELL_%04d", context.Target.Discriminator)):ToLocal(), STRINGS:FormatKey("MONEY_AMOUNT", sell_price)), false)
	  UI:WaitForChoice()
	  result = UI:ChoiceResult()
	  
	  if SV.adventure.Thief then
	    COMMON.ThiefReturn()
	  elseif result then
	    -- iterate player inventory prices and remove total price
        COMMON.PayDungeonSellPrice(sell_price)
	    SOUND:PlayBattleSE("DUN_Money")
	    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_SELL_DONE_%04d", context.Target.Discriminator)):ToLocal()))
	  else
	    -- nothing
	  end
    end
	
    if price > 0 then
      context.TurnCancel.Cancel = true
      UI:SetSpeaker(context.Target)
	  UI:ChoiceMenuYesNo(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_PAY_%04d", context.Target.Discriminator)):ToLocal(), STRINGS:FormatKey("MONEY_AMOUNT", price)), false)
	  UI:WaitForChoice()
	  result = UI:ChoiceResult()
	  if SV.adventure.Thief then
	    COMMON.ThiefReturn()
	  elseif result then
	    if price > GAME:GetPlayerMoney() then
          UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_PAY_SHORT_%04d", context.Target.Discriminator)):ToLocal()))
	    else
	      -- iterate player inventory prices and remove total price
          COMMON.PayDungeonCartPrice(price)
	      SOUND:PlayBattleSE("DUN_Money")
	      UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_PAY_DONE_%04d", context.Target.Discriminator)):ToLocal()))
	    end
	  else
	    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_PAY_REFUSE_%04d", context.Target.Discriminator)):ToLocal()))
	  end
    end
	
	if price == 0 and sell_price == 0 then
      context.CancelState.Cancel = true
      UI:SetSpeaker(context.Target)
      UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(string.format("TALK_SHOP_%04d", context.Target.Discriminator)):ToLocal()))
      context.Target.CharDir = oldDir
    end
  else

    UI:ResetSpeaker()
	
	local chosen_quote = RogueEssence.StringKey("TALK_CANT"):ToLocal()
    chosen_quote = string.gsub(chosen_quote, "%[myname%]", context.Target:GetDisplayName(true))
    UI:WaitShowDialogue(chosen_quote)
  end
end

function BATTLE_SCRIPT.EscortInteract(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  UI:WaitShowDialogue(RogueEssence.StringKey("TALK_FULL_0820"):ToLocal())
  context.Target.CharDir = oldDir
end

function BATTLE_SCRIPT.EscortInteractSister(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local tbl = LTBL(context.Target)
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local ratio = context.Target.HP * 100 // context.Target.MaxHP
  
  if ratio <= 25 then
    UI:SetSpeakerEmotion("Pain")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_SISTER_PINCH"):ToLocal())
  elseif ratio <= 50 then
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_SISTER_HALF"):ToLocal())
  else 
    UI:SetSpeakerEmotion("Worried")
    if tbl.TalkAmount == nil then
	  UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_SISTER_FULL_001"):ToLocal())
	  tbl.TalkAmount = 1
    else
      if tbl.TalkAmount == 1 then
	    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_SISTER_FULL_002"):ToLocal())
	  elseif tbl.TalkAmount == 2 then
	    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_SISTER_FULL_003"):ToLocal())
	  else
	    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_SISTER_FULL_004"):ToLocal())
	  end
	  tbl.TalkAmount = tbl.TalkAmount + 1
    end
  end

  context.Target.CharDir = oldDir
end



function BATTLE_SCRIPT.EscortInteractMother(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local tbl = LTBL(context.Target)
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local ratio = context.Target.HP * 100 // context.Target.MaxHP
  
  if ratio <= 25 then
    UI:SetSpeakerEmotion("Pain")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_MOTHER_PINCH"):ToLocal())
  elseif ratio <= 50 then
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_MOTHER_HALF"):ToLocal())
  else 
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_MOTHER_FULL_001"):ToLocal())
  end

  context.Target.CharDir = oldDir
end



function BATTLE_SCRIPT.EscortInteractFather(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local tbl = LTBL(context.Target)
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local ratio = context.Target.HP * 100 // context.Target.MaxHP
  
  if ratio <= 25 then
    UI:SetSpeakerEmotion("Pain")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_FATHER_PINCH"):ToLocal())
  elseif ratio <= 50 then
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_FATHER_HALF"):ToLocal())
  else 
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_FATHER_FULL_001"):ToLocal())
  end

  context.Target.CharDir = oldDir
end


function BATTLE_SCRIPT.EscortInteractBrother(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local tbl = LTBL(context.Target)
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local ratio = context.Target.HP * 100 // context.Target.MaxHP
  
  if ratio <= 25 then
    UI:SetSpeakerEmotion("Pain")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_BROTHER_PINCH"):ToLocal())
  elseif ratio <= 50 then
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_BROTHER_HALF"):ToLocal())
  else 
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_BROTHER_FULL_001"):ToLocal())
  end

  context.Target.CharDir = oldDir
end


function BATTLE_SCRIPT.EscortInteractGrandma(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local tbl = LTBL(context.Target)
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local ratio = context.Target.HP * 100 // context.Target.MaxHP
  
  if ratio <= 25 then
    UI:SetSpeakerEmotion("Pain")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_GRANDMA_PINCH"):ToLocal())
  elseif ratio <= 50 then
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_GRANDMA_HALF"):ToLocal())
  else 
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_GRANDMA_FULL_001"):ToLocal())
  end

  context.Target.CharDir = oldDir
end


function BATTLE_SCRIPT.EscortInteractPet(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  local tbl = LTBL(context.Target)
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  UI:SetSpeaker(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local ratio = context.Target.HP * 100 // context.Target.MaxHP
  
  if ratio <= 25 then
    UI:SetSpeakerEmotion("Pain")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_PET_PINCH"):ToLocal())
  elseif ratio <= 50 then
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_PET_HALF"):ToLocal())
  else 
    UI:SetSpeakerEmotion("Worried")
    UI:WaitShowDialogue(RogueEssence.StringKey("TALK_ESCORT_PET_FULL_001"):ToLocal())
  end

  context.Target.CharDir = oldDir
end


function BATTLE_SCRIPT.SidequestRescueReached(owner, ownerChar, context, args)

  local tbl = LTBL(context.Target)
  local mission = SV.missions.Missions[tbl.Mission]
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:ResetSpeaker()
  local target_name = _DATA:GetMonster(mission.TargetSpecies.Species).Name
  UI:ChoiceMenuYesNo(STRINGS:Format(RogueEssence.StringKey("DLG_MISSION_RESCUE_ASK"):ToLocal(), target_name:ToLocal()), false)
  UI:WaitForChoice()
  result = UI:ChoiceResult()
  if result then
  
    mission.Complete = COMMON.MISSION_COMPLETE
    
    local poseAction = RogueEssence.Dungeon.CharAnimPose(context.User.CharLoc, context.User.CharDir, 50, 0)
    DUNGEON:CharSetAction(context.User, poseAction)
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("DLG_MISSION_RESCUE_DONE"):ToLocal(), target_name:ToLocal()))
        
    UI:SetSpeaker(context.Target)
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("DLG_MISSION_RESCUE_THANKS"):ToLocal()))
    
    -- warp out
    TASK:WaitTask(_DUNGEON:ProcessBattleFX(context.Target, context.Target, _DATA.SendHomeFX))
    _DUNGEON:RemoveChar(context.Target)
    
    DUNGEON:CharEndAnim(context.User)

	context.TurnCancel.Cancel = true
  else
	context.Target.CharDir = oldDir
	context.CancelState.Cancel = true
  end
end


function BATTLE_SCRIPT.SidequestEscortReached(owner, ownerChar, context, args)
  
  local tbl = LTBL(context.Target)
  local escort = COMMON.FindMissionEscort(tbl.Mission)
  
  if escort then
    
    local mission = SV.missions.Missions[tbl.Mission]
    mission.Complete = COMMON.MISSION_COMPLETE
  
    local oldDir = context.Target.CharDir
    DUNGEON:CharTurnToChar(context.Target, context.User)
  
    --UI:SetSpeaker(context.Target)
    UI:ResetSpeaker()
    local client_name = _DATA:GetMonster(mission.ClientSpecies.Species).Name
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("DLG_MISSION_ESCORT_DONE"):ToLocal(), client_name:ToLocal()))
  
    -- warp out
    TASK:WaitTask(_DUNGEON:ProcessBattleFX(escort, escort, _DATA.SendHomeFX))
    _DUNGEON:RemoveChar(escort)
	
    TASK:WaitTask(_DUNGEON:ProcessBattleFX(context.Target, context.Target, _DATA.SendHomeFX))
    _DUNGEON:RemoveChar(context.Target)
  
    UI:ResetSpeaker()
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("DLG_MISSION_REMINDER"):ToLocal(), client_name:ToLocal()))
	
	context.TurnCancel.Cancel = true
  else
	context.CancelState.Cancel = true
  end
end

function BATTLE_SCRIPT.SidequestEscortOutReached(owner, ownerChar, context, args)
  
  local tbl = LTBL(context.Target)
  
  local mission = SV.missions.Missions[tbl.Mission]

  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)

  UI:SetSpeaker(context.Target)
  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(args.EscortStartMsg):ToLocal()))
    
	-- ask to join
  UI:ResetSpeaker()
	UI:ChoiceMenuYesNo(STRINGS:Format(RogueEssence.StringKey("TALK_ESCORT_ASK"):ToLocal()), false)
	UI:WaitForChoice()
	result = UI:ChoiceResult()
	if result then
	  -- join the team

	  _DUNGEON:RemoveChar(context.Target)
	  local tactic = _DATA:GetAITactic(_DATA.DefaultAI)
	  context.Target.Tactic =  RogueEssence.Data.AITactic(tactic)
	  _DATA.Save.ActiveTeam.Guests:Add(context.Target)
	  context.Target:RefreshTraits()
	  context.Target.Tactic:Initialize(context.Target)

	  context.Target:FullRestore()
		
	  context.Target.ActionEvents:Clear()
	  local talk_evt = RogueEssence.Dungeon.BattleScriptEvent(args.EscortInteract)
	  context.Target.ActionEvents:Add(talk_evt)
	  
	  SOUND:PlayFanfare("Fanfare/Note")
    UI:ResetSpeaker()
	  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("MSG_RECRUIT_GUEST"):ToLocal(), context.Target:GetDisplayName(true)))
    UI:SetSpeaker(context.Target)
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(args.EscortAcceptMsg):ToLocal()))
	  
	  context.TurnCancel.Cancel = true
	else
	  context.Target.CharDir = oldDir
	  context.CancelState.Cancel = true
	end
	
end

function BATTLE_SCRIPT.CountTalkTest(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  
  local tbl = LTBL(context.Target)
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  if tbl.TalkAmount == nil then
    UI:WaitShowDialogue("I will remember how many times I've been talked to.")
	tbl.TalkAmount = 1
  else
	tbl.TalkAmount = tbl.TalkAmount + 1
  end
  UI:WaitShowDialogue("You've talked to me "..tostring(tbl.TalkAmount).." times.")
  
  context.Target.CharDir = oldDir
end


function BATTLE_SCRIPT.PairTalk(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  if args.Pair == 0 then
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_ADVICE_TEAM_MODE"):ToLocal(), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.TeamMode)))
  else
    if _DIAG.GamePadActive then
	  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_ADVICE_SWITCH_GAMEPAD"):ToLocal(), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.LeaderSwapBack), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.LeaderSwapForth)))
	else
	  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_ADVICE_SWITCH_KEYBOARD"):ToLocal(), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.LeaderSwap1), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.LeaderSwap2), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.LeaderSwap3), _DIAG:GetControlString(RogueEssence.FrameInput.InputType.LeaderSwap4)))
	end
  end
  
  
  context.Target.CharDir = oldDir
end


StackType = luanet.import_type('RogueEssence.Dungeon.StackState')

function BATTLE_SCRIPT.AccuracyTalk(owner, ownerChar, context, args)
  context.CancelState.Cancel = true
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  UI:SetSpeaker(context.Target)
  
  local sanded = false
  local acc_mod = context.Target:GetStatusEffect("mod_accuracy")
  if acc_mod ~= nil then
    local stack = acc_mod.StatusStates:Get(luanet.ctype(StackType))
	if stack.Stack < 0 then
	  sanded = true
	end
  end
  
  if sanded then
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_ADVICE_STAT_DROP"):ToLocal()))
  else
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_ADVICE_STAT_DROP_CLEAR"):ToLocal()))
  end
  
  context.Target.CharDir = oldDir
end


function BATTLE_SCRIPT.Tutor_Sequence(chara)

	GAME:WaitFrames(10)
	DUNGEON:CharStartAnim(chara, "Strike", false)
	GAME:WaitFrames(15)
	local emitter = RogueEssence.Content.FlashEmitter()
	emitter.FadeInTime = 2
	emitter.HoldTime = 4
	emitter.FadeOutTime = 2
	emitter.StartColor = Color(0, 0, 0, 0)
	emitter.Layer = DrawLayer.Top
	emitter.Anim = RogueEssence.Content.BGAnimData("White", 0)
	DUNGEON:PlayVFX(emitter, chara.MapLoc.X, chara.MapLoc.Y)
	SOUND:PlayBattleSE("EVT_Battle_Flash")
	GAME:WaitFrames(30)
end

function BATTLE_SCRIPT.TutorTalk(owner, ownerChar, context, args)

    local oldDir = context.Target.CharDir
    DUNGEON:CharTurnToChar(context.Target, context.User)
  
    UI:SetSpeaker(context.Target)
	
	local tbl = LTBL(context.Target)
	
	
	if tbl.TaughtMove ~= nil then
	  local talk_str = string.format("TALK_TUTOR_DONE_%04d", context.Target.Discriminator)
	  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(talk_str):ToLocal()))
	  
	  context.Target.CharDir = oldDir
	  context.CancelState.Cancel = true
	  return
	end
	
	local move_idx = context.Target.BaseSkills[0].SkillNum
	local skill_data = _DATA:GetSkill(move_idx)
	
	local already_learned = context.User:HasBaseSkill(move_idx)
	if already_learned then
	  local talk_str = string.format("TALK_TUTOR_ALREADY_%04d", context.Target.Discriminator)
	  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(talk_str):ToLocal(), skill_data:GetIconName()))

	  SV.base_town.TutorMoves[move_idx] = true
		context.TurnCancel.Cancel = true
	  return
	end
	
	
	  local team_id = context.User.BaseForm
	  local mon = _DATA:GetMonster(team_id.Species)
	  local form = mon.Forms[team_id.Form]
	
	local can_learn = false
	local skill = COMMON.TUTOR[move_idx]
	  if not skill.Special then
		--iterate the shared skills
		for learnable in luanet.each(form.SharedSkills) do
		  if learnable.Skill == move_idx then
			can_learn = true
			break
		  end
		end
	  else
		--iterate the secret skills
		for learnable in luanet.each(form.SecretSkills) do
		  if learnable.Skill == move_idx then
			can_learn = true
			break
		  end
		end
	  end
	
	if can_learn then
	    local ask_str = string.format("TALK_TUTOR_ASK_%04d", context.Target.Discriminator)
		UI:ChoiceMenuYesNo(STRINGS:Format(RogueEssence.StringKey(ask_str):ToLocal(), skill_data:GetIconName()), false)
		UI:WaitForChoice()
		result = UI:ChoiceResult()
		
		if result then
		  local replace_msg = STRINGS:Format(RogueEssence.StringKey("TALK_TUTOR_REPLACE"):ToLocal(), skill_data:GetIconName())
		  result = COMMON.LearnMoveFlow(context.User, move_idx, replace_msg)
		end
		
		if result then
		  -- attempt to learn move
		  local talk_str = string.format("TALK_TUTOR_ACCEPT_%04d", context.Target.Discriminator)
		  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(talk_str):ToLocal(), skill_data:GetIconName()))
		  
		  --attack in a 90-degree turn from the talk
		  context.Target.CharDir = Direction.Down
		  context.User.CharDir = Direction.Down
		  
		  BATTLE_SCRIPT.Tutor_Sequence(context.Target)
		  
		  --player does the same animation offset by a little time
		  BATTLE_SCRIPT.Tutor_Sequence(context.User)
		  
		  SOUND:PlayFanfare("Fanfare/LearnSkill")
		  local orig_settings = UI:ExportSpeakerSettings()
		  UI:ResetSpeaker(false)
		  UI:WaitShowDialogue(STRINGS:FormatKey("DLG_SKILL_LEARN", context.User:GetDisplayName(true), skill_data:GetIconName()))
		  UI:ImportSpeakerSettings(orig_settings)
		  
		  DUNGEON:CharTurnToChar(context.Target, context.User)
		  DUNGEON:CharTurnToChar(context.User, context.Target)
		  
		  tbl.TaughtMove = true
		else
		  local talk_str = string.format("TALK_TUTOR_DECLINE_%04d", context.Target.Discriminator)
		  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(talk_str):ToLocal(), skill_data:GetIconName()))
		end
		
		SV.base_town.TutorMoves[move_idx] = true
		
		context.TurnCancel.Cancel = true
	else
	  local talk_str = string.format("TALK_TUTOR_%04d", context.Target.Discriminator)
	  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey(talk_str):ToLocal(), skill_data:GetIconName()))

	  context.Target.CharDir = oldDir
	  context.CancelState.Cancel = true
	end
end


function BATTLE_SCRIPT.DisguiseTalk(owner, ownerChar, context, args)
  context.TurnCancel.Cancel = true
  
  local oldDir = context.Target.CharDir
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  local appearance = context.Target.Appearance
  local name = _DATA:GetMonster(appearance.Species).Name:ToLocal()
  UI:SetSpeaker("[color=#00FF00]"..name.."[color]", true, appearance.Species, appearance.Form, appearance.Skin, appearance.Gender)
  
  local tbl = LTBL(context.Target)

  if tbl.TalkAmount == nil then
    UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_001"):ToLocal()))
    tbl.TalkAmount = 1
  else
    if tbl.TalkAmount == 1 then
      UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_002"):ToLocal()))
    elseif tbl.TalkAmount == 2 then
      UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_003"):ToLocal()))
    else
      SOUND:PlayBGM("", false)
      UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_004"):ToLocal()))
      UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_005"):ToLocal()))
      
        local teamIndex = _ZONE.CurrentMap.AllyTeams:IndexOf(context.Target.MemberTeam)
      _DUNGEON:RemoveTeam(RogueEssence.Dungeon.Faction.Friend, teamIndex)
      _DUNGEON:AddTeam(RogueEssence.Dungeon.Faction.Foe, context.Target.MemberTeam)
      local tactic = _DATA:GetAITactic("boss") -- shopkeeper attack tactic
      context.Target.Tactic = RogueEssence.Data.AITactic(tactic)
      context.Target.Tactic:Initialize(context.Target)
      TASK:WaitTask(context.Target:RemoveStatusEffect("attack_response", false))
    
      TASK:WaitTask(context.Target:RemoveStatusEffect("illusion", true))
      
      COMMON.TriggerAdHocMonsterHouse(owner, ownerChar, context.Target)
    end
	tbl.TalkAmount = tbl.TalkAmount + 1
  end
end


function BATTLE_SCRIPT.DisguiseHit(owner, ownerChar, context, args)
  
  DUNGEON:CharTurnToChar(context.Target, context.User)
  
  local appearance = context.Target.Appearance
  local name = _DATA:GetMonster(appearance.Species).Name:ToLocal()
  UI:SetSpeaker("[color=#00FF00]"..name.."[color]", true, appearance.Species, appearance.Form, appearance.Skin, appearance.Gender)


  SOUND:PlayBGM("", false)
  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_ATTACKED"):ToLocal()))
	
  UI:WaitShowDialogue(STRINGS:Format(RogueEssence.StringKey("TALK_OUTLAW_DISGUISE_005"):ToLocal()))
	  
      local teamIndex = _ZONE.CurrentMap.AllyTeams:IndexOf(context.Target.MemberTeam)
	  _DUNGEON:RemoveTeam(RogueEssence.Dungeon.Faction.Friend, teamIndex)
	  _DUNGEON:AddTeam(RogueEssence.Dungeon.Faction.Foe, context.Target.MemberTeam)
	  local tactic = _DATA:GetAITactic("boss") -- shopkeeper attack tactic
	  context.Target.Tactic = RogueEssence.Data.AITactic(tactic)
	  context.Target.Tactic:Initialize(context.Target)
	
	
	  TASK:WaitTask(context.Target:RemoveStatusEffect("attack_response", false))
  TASK:WaitTask(context.Target:RemoveStatusEffect("illusion", true))
	  
  COMMON.TriggerAdHocMonsterHouse(owner, ownerChar, context.Target)
end


function BATTLE_SCRIPT.LegendRecruitCheck(owner, ownerChar, context, args)

  --TODO: check to see if heatran is in the party/assembly
  --if so set gotHeatran to true
  if not SV.sleeping_caldera.GotHeatran then
    --check for item throw, the only way to recruit
	if context.ActionType == RogueEssence.Dungeon.BattleActionType.Throw then
	  local found_legend = nil
	  local player_count = _DUNGEON.ActiveTeam.Players.Count
	  for player_idx = 0, player_count-1, 1 do
	    player = _DUNGEON.ActiveTeam.Players[player_idx]
	    --if so, iterate the team and the assembly for heatran
	    --check for a lua table that marks it as THE guardian
		local player_tbl = LTBL(player)
	    if player.BaseForm.Species == "heatran" and player_tbl.IsLegend == true then
		  found_legend = player
		  break
		end
	  end
	  
	  if found_legend == nil then
	    local assemblyCount = GAME:GetPlayerAssemblyCount()
		
		for assembly_idx = 0,assemblyCount-1,1 do
		  player = GAME:GetPlayerAssemblyMember(assembly_idx)
		  local player_tbl = LTBL(player)
		  if player.BaseForm.Species == "heatran" and player_tbl.IsLegend == true then
			found_legend = player
			break
		  end
		end
	  end
	  
	  if found_legend ~= nil then
	    --if so, set obtained to true
	    SV.sleeping_caldera.GotHeatran = true
	    --remove the lua table
		local player_tbl = LTBL(found_legend)
		player_tbl.FoundLegend = nil
	  end
	end
  end
end

-- Destiny 0.8.0 : visuels des capacités.
-- Banc sans distorsion ni cage : rémanences, puis dernier coup d'âme.
function BATTLE_SCRIPT.LameV6_Espace(owner, ownerChar, context, args)
 local cible=context.Target;local user=context.User
 local loc=RogueElements.Loc(cible.CharLoc.X*24+12,cible.CharLoc.Y*24+12)
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('LameV6_Ame',1),1)
 anim:SetupEmitted(loc,0,user.CharDir);DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Front)
 PrintInfo('[LAME V6] neuf rémanences et neuf slashs, direction '..tostring(user.CharDir))
 for i=1,9 do GAME:WaitFrames(4);SOUND:PlayBattleSE('DUN_Night_Slash') end
 GAME:WaitFrames(6);SOUND:PlayBattleSE('DUN_Vacuum_Cut');SOUND:PlayBattleSE('DUN_Shadow_Force')
 PrintInfo('[LAME V6] dernier coup distinct, séparation spirituelle, absorption')
 GAME:WaitFrames(42)
end

-- La case finale est celle calculée par WaveMotionAction. Explosion purement graphique.
function BATTLE_SCRIPT.CanonBlinde_Impact(owner, ownerChar, context, args)
 local tiles=context.StrikeLandTiles
 PrintInfo('[CANON BLINDE IMPACT] points='..tostring(tiles.Count))
 if tiles.Count==0 then return end
 local p=tiles[tiles.Count-1]
 CANON_BLINDE_IMPACT_X=p.X;CANON_BLINDE_IMPACT_Y=p.Y
 PrintInfo('[CANON BLINDE IMPACT] '..p.X..','..p.Y)
 local anim=RogueEssence.Content.StaticAnim(RogueEssence.Content.AnimData('CanonBlindeV2_DestructionFeu',1),1)
 anim:SetupEmitted(RogueElements.Loc(p.X*24+12,p.Y*24+12),0,context.User.CharDir)
 DUNGEON:PlayVFXAnim(anim,RogueEssence.Content.DrawLayer.Front)
 SOUND:PlayBattleSE('DUN_Self-Destruct')
 GAME:WaitFrames(68)
end

-- Après Vous : animation et bonus pour l’équipe.
-- Prototype Après Vous : tous les membres vivants de l'équipe du lanceur,
-- joueurs et invités présents sur l'étage, sans test de distance.
function BATTLE_SCRIPT.ApresVousEquipeV2(owner, ownerChar, context, args)
  local d=RogueEssence.Dungeon;local c=RogueEssence.Content
  local members=LUA_ENGINE:MakeList(context.User.MemberTeam:EnumerateChars())
  for i=0,members.Count-1 do
    local membre=members[i]
    if not membre.Dead then
      local anim=c.SingleEmitter(c.AnimData('ApresVousV2_Eclat',2))
      anim.Layer=c.DrawLayer.Front
      anim:SetupEmit(membre.MapLoc,membre.MapLoc,membre.CharDir)
      _DUNGEON:CreateAnim(anim,c.DrawLayer.NoDraw)
      local statut=d.StatusEffect('mod_speed');statut:LoadFromData()
      statut.StatusStates:Set(d.StackState(6))
      TASK:WaitTask(membre:AddStatusEffect(context.User,statut,nil,true,true))
    end
  end
end


-- Hâte : rémanences visuelles.
-- Visuel seul : copies du sprite réel, pas de déplacement ni de nouveau personnage.
function BATTLE_SCRIPT.HateV2_Reflets(owner, ownerChar, context, args)
 local c=context.User
 if c.Unidentifiable then return end
 local d=RogueEssence.Content.DrawLayer
 -- Les silhouettes se séparent, glissent par étapes et rejoignent le lanceur.
 local distances={0,3,6,9,12,15,18,21,24,26,26,24,20,16,12,8,4,0}
 for i,dx in ipairs(distances) do
  local x,y=c.MapLoc.X,c.MapLoc.Y-c.LocHeight
  local alpha=math.floor(155*math.min(1,i/3)*math.min(1,(#distances-i+1)/4))
  for _,sgn in ipairs({-1,1}) do
   local loc=RogueElements.Loc(x+sgn*dx,y)
   local ghost=RogueEssence.Content.CharAfterImage(loc,c.Appearance:ToCharID(),0,0,c.CharDir,0,7,alpha,0)
   DUNGEON:PlayVFXAnim(ghost,d.Back)
  end
  GAME:WaitFrames(4)
 end
 PrintInfo('[HATE V2] images rémanentes du sprite réel affichées')
end


-- Prototype strictement visuel : les cibles et dégâts restent ceux du hitbox natif.
function BATTLE_SCRIPT.FrappePsyV2_Spheres(owner, ownerChar, context, args)
 local d=RogueEssence.Dungeon;local c=RogueEssence.Content;local user=context.User;local map=_ZONE.CurrentMap
 local seen={};local targets={}
 for loc in luanet.each(LUA_ENGINE:MakeList(context.HitboxAction:GetPreTargets(user,user.CharDir,0))) do
  local target=map:GetCharAtLoc(loc)
  if target and d.DungeonScene.Instance:IsTargeted(user,target,context.HitboxAction.TargetAlignments) then
   local key=tostring(target.CharLoc.X)..','..tostring(target.CharLoc.Y)
   if not seen[key] then seen[key]=true;table.insert(targets,target) end
  end
 end
 _G.FRAPPE_PSY_V2_NB=#targets
 local origin=RogueElements.Loc(user.CharLoc.X*24+12,user.CharLoc.Y*24+4);local positions={}
 for _,target in ipairs(targets) do
  local dx=target.CharLoc.X-user.CharLoc.X;local dy=target.CharLoc.Y-user.CharLoc.Y;local l=math.sqrt(dx*dx+dy*dy)
  table.insert(positions,{x=dx/l,y=dy/l,target=target,start=RogueElements.Loc(origin.X+math.floor(13*dx/l+.5),origin.Y+math.floor(13*dy/l+.5))})
 end
 if #positions==0 then table.insert(positions,{x=0,y=0,start=origin}) end
 PrintInfo('[FRAPPE V2 VISUEL] cibles='..#targets..' groupes='..#positions)
 local function move(name,startloc,endloc,duration,result)
  local anim=c.MoveToAnim(c.AnimData(name,name=='FrappePsyV2_Fuite' and 1 or 2),result or c.EmptyFiniteEmitter(),c.DrawLayer.Front,duration,startloc,endloc,0,0,0,0,user.CharDir)
  DUNGEON:PlayVFXAnim(anim,c.DrawLayer.Front)
 end
 local function static(name,loc)
  local anim=c.StaticAnim(c.AnimData(name,1),1);anim:SetupEmitted(loc,0,user.CharDir);DUNGEON:PlayVFXAnim(anim,c.DrawLayer.Front)
 end
 local n=math.max(3,math.floor(18/#positions));SOUND:PlayBattleSE('DUN_Psych_Up')
 for j,p in ipairs(positions) do
  for i=1,n do
   local angle=(i-1)*math.pi*2/n+j*.71;local radius=34+(i%3)*8
   local start=RogueElements.Loc(origin.X+math.floor(math.cos(angle)*radius),origin.Y+math.floor(math.sin(angle)*radius*.8))
   move('FrappePsyV2_Petite',start,p.start,32,c.EmptyFiniteEmitter())
  end
 end
 GAME:WaitFrames(21)
 for _,p in ipairs(positions) do static('FrappePsyV2_Formation',p.start) end
 GAME:WaitFrames(15)
 if #targets>0 then
  SOUND:PlayBattleSE('DUN_Energy_Ball')
  for _,p in ipairs(positions) do
   local targetpos=RogueElements.Loc(p.target.CharLoc.X*24+12,p.target.CharLoc.Y*24+4)
   local explosion=c.StaticAnim(c.AnimData('FrappePsyV2_Impact',1),1)
   move('FrappePsyV2_Sphere',p.start,targetpos,16,explosion)
  end
  GAME:WaitFrames(16);SOUND:PlayBattleSE('DUN_Energy_Ball_3')
  -- Rémanence traversante uniquement visuelle : aucun hitbox ni dégâts ajoutés.
  for _,p in ipairs(positions) do
   local loc=RogueElements.Loc(p.target.CharLoc.X*24+12,p.target.CharLoc.Y*24+4)
   local dest=RogueElements.Loc(loc.X+math.floor(p.x*24+.5),loc.Y+math.floor(p.y*24+.5))
   move('FrappePsyV2_Fuite',loc,dest,14,c.EmptyFiniteEmitter())
  end
  GAME:WaitFrames(18)
 else GAME:WaitFrames(18) end
end


-- Effet isolé : portée dynamique et préparation de la pose native gueule ouverte.
function BATTLE_SCRIPT.HurleTemps_PorteeEtage(owner, ownerChar, context, args)
 local map=_ZONE.CurrentMap
 context.HitboxAction.Range=math.max(map.Width,map.Height)
 local ch=context.User
 if ch.BaseForm.Species=='dialga' and ch.BaseForm.Form==0 then
  local pose=RogueEssence.Dungeon.CharAnimPose(ch.CharLoc,ch.CharDir,7,0)
  DUNGEON:CharSetAction(ch,pose)
  GAME:WaitFrames(18)
  PrintInfo('[HURLE TEMPS V3] pose native prête '..tostring(ch.CharDir))
 end
 PrintInfo('[HURLE TEMPS PORTEE V3] carte='..map.Width..'x'..map.Height..' limite='..context.HitboxAction.Range)
end


-- Téra Explosion : chargement des fonctions de combat.
require 'destiny.tera_080'
require 'destiny.z_joueur_081'

-- Fonctions des capacités Z.
require 'origin.destiny_z080'
