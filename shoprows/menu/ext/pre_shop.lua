-- Taffer's Tweaks, Shop Rows: the shop rows' height (setting <mod>.shopRows: normal, compact or dense). The class goes on
-- the page each time it loads or shows, so a change on the settings page shows the next time the shop opens; the sizes are in
-- pre_shop.rcss beside this file.
local MOD = tfe_ext.cur_mod or "tftweaks"   -- this mod's name in the mod list (a Workshop item's number too)
local function rows(document)
    local v = type(tfe_call) == "function" and tfe_call("engine.setting", MOD .. ".shopRows") or nil
    if v ~= "normal" and v ~= "dense" then v = "compact" end
    document:SetClass("tft_rows_compact", v == "compact")
    document:SetClass("tft_rows_dense", v == "dense")
end
tfe_ext.on("load", rows)
tfe_ext.on("show", rows)
