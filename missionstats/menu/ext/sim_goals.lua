-- Taffer's Tweaks, Mission Stats: the mission's numbers so far under the objectives on the pause menu's Objectives page,
-- the rows the debrief shows at the end, with its labels. The game's own statistics are read the way the debrief reads
-- them (thief.push_stat + thief.refresh_stats fill the thief_goals data model's stats); the time, the loot carried and
-- the mission's loot are the mission quest values tp_missionstats.nut keeps (the game only works those out at the end).
-- Setting <mod>.missionStats (Extras > Taffer's Engine > Mods): "objectives" shows them here; checked each time the page is shown.
local MOD = tfe_ext.cur_mod or "tftweaks"   -- this mod's name in the mod list (a Workshop item's number too)

local STATS = {
    "tp_ms_time",       -- 0  time so far (ms)
    "DrAchDetected",    -- 1  seen
    "tp_ms_loot",       -- 2  loot carried
    "tp_ms_lootmax",    -- 3  loot in the mission
    "DrSPocketOK",      -- 4  pockets picked
    "DrSPocketCnt",     -- 5  pockets to pick
    "DrSLockPick",      -- 6
    "DrSBackStabs",     -- 7
    "DrSKnockout",      -- 8
    "DrSAerials",       -- 9
    "DrSDmgDealt",      -- 10
    "DrSDmgTaken",      -- 11
    "DrSHealing",       -- 12
    "DrSKills",         -- 13
    "DrSInnocent",      -- 14
    "DrSBodyFound",     -- 15
    "tp_ms_det_who",    -- 16 who detected you first (tftweaks:det<n>; 0 = not found)
    "tp_ms_det_time",   -- 17 when (ms; 0 = not seen to happen)
}

local ROWS = {
    { "$stats:missionTime", "{{ stats[0].value | sim_time }}" },
    { "$stats:detected", [[<span data-if="!stats[1].value">$no</span><span data-if="stats[1].value">$yes<span data-if="stats[17].value != 0"> (<span data-if="stats[16].value == 1">$tftweaks:det1</span><span data-if="stats[16].value == 2">$tftweaks:det2</span><span data-if="stats[16].value == 3">$tftweaks:det3</span><span data-if="stats[16].value == 4">$tftweaks:det4</span><span data-if="stats[16].value == 5">$tftweaks:det5</span><span data-if="stats[16].value == 6">$tftweaks:det6</span><span data-if="stats[16].value == 7">$tftweaks:det7</span><span data-if="stats[16].value == 8">$tftweaks:det8</span><span data-if="stats[16].value == 9">$tftweaks:det9</span><span data-if="stats[16].value == 10">$tftweaks:det10</span><span data-if="stats[16].value == 11">$tftweaks:det11</span><span data-if="stats[16].value == 12">$tftweaks:det12</span><span data-if="stats[16].value == 13">$tftweaks:det13</span><span data-if="stats[16].value == 14">$tftweaks:det14</span><span data-if="stats[16].value == 15">$tftweaks:det15</span><span data-if="stats[16].value == 16">$tftweaks:det16</span><span data-if="stats[16].value == 17">$tftweaks:det17</span><span data-if="stats[16].value == 18">$tftweaks:det18</span><span data-if="stats[16].value == 19">$tftweaks:det19</span><span data-if="stats[16].value == 20">$tftweaks:det20</span><span data-if="stats[16].value != 0">, </span>{{ stats[17].value | sim_time }})</span></span>]] },
    { "$stats:totalLoot", "{{ stats[2].value }} / {{ stats[3].value }}" },
    { "$stats:pickPocket", "{{ stats[4].value }} / {{ stats[5].value }}" },
    { "$stats:lockPick", "{{ stats[6].value }}" },
    { "$stats:backstabs", "{{ stats[7].value }}" },
    { "$stats:knockouts", "{{ stats[8].value }}" },
    { "$stats:aerials", "{{ stats[9].value }}" },
    { "$stats:damageDealt", "{{ stats[10].value }}" },
    { "$stats:damageTaken", "{{ stats[11].value }}" },
    { "$stats:healingTaken", "{{ stats[12].value }}" },
    { "$stats:kills", "{{ stats[13].value }}" },
    { "$stats:innocentKills", "{{ stats[14].value }}" },
    { "$stats:bodiesDiscovered", "{{ stats[15].value }}" },
}

local function enabled()
    local v = type(tfe_call) == "function" and tfe_call("engine.setting", MOD .. ".missionStats") or nil
    return v == "objectives"   -- "tab" (the default): its own pause menu tab instead (menu/tftweaks_stats.rml)
end

local function refresh()
    thief.clear_stats()
    for _, k in ipairs(STATS) do thief.push_stat(k) end
    thief.refresh_stats()
end

-- the debrief's table (rcss/loading.rcss stat_header / stat_table), as inline styles (kept in this one file)
local HEADER = "display: block; margin-top: 30dp; font-family: var(--alt-font-family); font-size: 18pt; text-align: center;"
local TABLE = "display: block; margin: 6dp auto 24dp auto; width: 95%; border-top: 1dp #efd7bf;"
local ROW = "display: flex; flex-direction: row; justify-content: space-between; height: 44dp; padding: 0dp 12dp 0dp 12dp; "
    .. "font-family: var(--alt-font-family); font-size: 18pt; line-height: 44dp;"

local function build(document)
    local old = document:GetElementById("tft_stats")
    if not enabled() then
        if old ~= nil and old.parent_node ~= nil then old.parent_node:RemoveChild(old) end
        return
    end
    local box = document:QuerySelector("sim_objectives")
    if box == nil then return end
    if old ~= nil then refresh() return end
    local el = box:AppendChild(document:CreateElement("tft_stats")) or box.last_child
    if el == nil then return end
    el:SetAttribute("id", "tft_stats")
    el:SetAttribute("style", "display: block;")
    local rows = {}
    for _, r in ipairs(ROWS) do
        rows[#rows + 1] = '<div style="' .. ROW .. '"><span>' .. r[1] .. '</span><span>' .. r[2] .. '</span></div>'
    end
    el.inner_rml = '<div style="' .. HEADER .. '">$stats:missionStats</div><div style="' .. TABLE .. '">' .. table.concat(rows) .. '</div>'
    refresh()
end
tfe_ext.on("load", build)
tfe_ext.on("show", build)
