-- Taffer's Economy on the shop page (an extension, Taffer's Engine 1.7.0): the boxes beside Cash for the info lines of the
-- Persistent Purse and Persistent Equipment (saved gold, the fence's cuts). tpeconomy's tfengine/shop.json tags those rows
-- ec-b1..ec-b3 (and cuts their names to the values) while the setting shopBoxes is on; pre_shop.rcss hides them in the
-- list. Each box is a list over the starting gear that shows only its row, found by its object (shop.rows), not by the
-- tag text, so another mod's tag on the same row can't hide it. One list per box keeps the boxes in this order. Made again
-- each time the page is shown (a setting changed since, or another mission's shop).
local MOD = tfe_ext.cur_mod or "tfecon"   -- this mod's name in the mod list (a Workshop item's number too)
local BOXES = {
    { tag = "ec-b1", caption = "Saved gold" },
    { tag = "ec-b2", caption = "Fence's cut" },
    { tag = "ec-b3", caption = "Fence's cut of gear" },
}

local function on()
    local v = type(tfe_call) == "function" and tfe_call("engine.setting", MOD .. ".shopBoxes") or nil
    return v ~= "0"
end

-- the starting gear's object id for each tag
local function tagged()
    local src = type(tfe_call) == "function" and tfe_call("shop.rows", "starting") or nil
    local f = src and load(src, "=shop.rows", "t")
    local ok, rows = false, nil
    if f then ok, rows = pcall(f) end
    local ids = {}
    if not ok or type(rows) ~= "table" then return ids end
    for _, r in ipairs(rows) do
        for t in string.gmatch(tostring(r.tags or ""), "%S+") do ids[t] = r.objid end
    end
    return ids
end

local function boxes(document)
    local old = document:GetElementById("ec_infos")
    if old ~= nil and old.parent_node ~= nil then old.parent_node:RemoveChild(old) end
    if not on() then return end
    local cash = document:QuerySelector("shop_cash")
    if cash == nil or cash.parent_node == nil then return end
    local ids, html = tagged(), {}
    for _, b in ipairs(BOXES) do
        local id = tonumber(ids[b.tag])
        if id ~= nil then
            html[#html + 1] = '<ec_info data-for="starting" data-class-ec_on="it.objid == ' .. string.format("%d", id) .. '"><ec_cap>'
                .. b.caption .. '</ec_cap><ec_val><span>{{ it.name }}</span></ec_val></ec_info>'
        end
    end
    if #html == 0 then return end
    -- CreateElement gives a holder with no methods: the element is usable once it is in the page
    local box = cash.parent_node:InsertBefore(document:CreateElement("ec_infos"), cash.next_sibling) or cash.next_sibling
    if box == nil or box.tag_name ~= "ec_infos" then return end
    box:SetAttribute("id", "ec_infos")
    box.inner_rml = table.concat(html)
end
tfe_ext.on("load", boxes)
tfe_ext.on("show", boxes)
