-- Taffer's Tweaks, Mission Stats on its own pause menu tab (menu/tftweaks_stats.rml): the numbers read each time the page
-- is shown, as on the Objectives page (menu/ext/sim_goals.lua, which keeps the same list).
local STATS = {
    "tp_ms_time", "DrAchDetected", "tp_ms_loot", "tp_ms_lootmax", "DrSPocketOK", "DrSPocketCnt", "DrSLockPick",
    "DrSBackStabs", "DrSKnockout", "DrSAerials", "DrSDmgDealt", "DrSDmgTaken", "DrSHealing", "DrSKills", "DrSInnocent",
    "DrSBodyFound", "tp_ms_det_who", "tp_ms_det_time",
}

local function refresh()
    if thief == nil or thief.clear_stats == nil then return end
    thief.clear_stats()
    for _, k in ipairs(STATS) do thief.push_stat(k) end
    thief.refresh_stats()
end

tfe_ext.on("load", refresh)
tfe_ext.on("show", refresh)
