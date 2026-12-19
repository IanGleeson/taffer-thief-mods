-- Taffer's Tweaks, Difficulty Notes: after each objective that the mission only sets on some difficulties, the
-- difficulties it belongs to, in the game's own words: "(Hard, Expert)" (its $normal / $hard / $expert, each in a span
-- of its own: the menus translate a text that is a token, not a token inside other text). On the briefing's objectives
-- (pre_goals) and the pause menu's Objectives page (sim_goals): a template extension (tpl_menu covers both), so it
-- doesn't share a file with Mission Stats' sim_goals.lua. Setting <mod>.goalNotes (on unless "0").
-- Built on "ready" (Taffer's Engine 1.10.0): the rows are the page's data-bound list, made after its load / show and
-- made again when the game changes it (the briefing's, once the chosen difficulty's objectives are in).
--
-- The game lists goal N while GOAL_STATE_N exists, when GOAL_VISIBLE_N is set and the difficulty is within
-- GOAL_MIN_DIFF_N..GOAL_MAX_DIFF_N (0x41DA00); the rows carry no goal number, so the same list is worked out here from
-- the quest values and matched row by row. When the counts differ (another mod's objectives, a game change) nothing is
-- added.
local MOD = tfe_ext.cur_mod or "tftweaks"   -- this mod's name in the mod list (a Workshop item's number too)
local PAGES = {
    pre_goals = { row = "objective", text = "objective_string" },
    sim_goals = { row = "sim_objective", text = "sim_objective_desc" },
}
local NAMES = { [0] = "<span>$normal</span>", [1] = "<span>$hard</span>", [2] = "<span>$expert</span>" }

local function on()
    local v = type(tfe_call) == "function" and tfe_call("engine.setting", MOD .. ".goalNotes") or nil
    return v ~= "0"
end

-- { note or false } for each objective the game shows, in its order; nil when the values can't be read
local function notes()
    local text = tfe_call("quest.list", "goal_")
    if text == nil then return nil end
    local q = {}
    for name, v in text:gmatch("(%S+) (%-?%d+)") do
        name = name:lower()
        if q[name] == nil then q[name] = tonumber(v) end   -- the mission's first (quest.list lists them, then the campaign's)
    end
    local diff = tonumber(tfe_call("quest.get", "Difficulty") or "")
    if diff == nil then return nil end
    local out, n = {}, 0
    while q["goal_state_" .. n] ~= nil do
        local lo, hi = q["goal_min_diff_" .. n], q["goal_max_diff_" .. n]
        local shown = (q["goal_visible_" .. n] or 0) ~= 0 and (lo == nil or lo <= diff) and (hi == nil or diff <= hi)
        if shown then
            local a, b = math.max(lo or 0, 0), math.min(hi or 2, 2)
            local note = false
            if a > 0 or b < 2 then
                local names = {}
                for d = a, b do names[#names + 1] = NAMES[d] end
                note = " (" .. table.concat(names, ", ") .. ")"
            end
            out[#out + 1] = note
        end
        n = n + 1
    end
    return out
end

local function build(document, page)
    -- "ready" comes after any change in the menus' data: skip the work when this page's rows and notes are as they were
    local list = on() and notes() or nil
    local boxes = {}
    for _, row in ipairs(document:QuerySelectorAll(page.row)) do
        local box = row:QuerySelector(page.text)   -- the list's own template element, kept hidden by the page, has none
        if box ~= nil then boxes[#boxes + 1] = box end
    end
    local sig, want = "none", 0
    if list ~= nil and #boxes == #list then
        local parts = {}
        for i = 1, #list do parts[i] = list[i] or "-"; if list[i] then want = want + 1 end end
        sig = #boxes .. ":" .. table.concat(parts, "|")
    end
    local have = 0
    for _ in ipairs(document:QuerySelectorAll("tft_diffnote")) do have = have + 1 end
    if document:GetAttribute("tft-diffnotes") == sig and have == want then return end
    document:SetAttribute("tft-diffnotes", sig)
    for _, el in ipairs(document:QuerySelectorAll("tft_diffnote")) do
        if el.parent_node ~= nil then el.parent_node:RemoveChild(el) end
    end
    if sig == "none" then return end
    for i, box in ipairs(boxes) do
        if list[i] then
            local el = box:AppendChild(document:CreateElement("tft_diffnote")) or box.last_child
            if el ~= nil then el.inner_rml = list[i] end
        end
    end
end
tfe_ext.on("ready", function(document)
    local page = PAGES[tfe_ext.page or ""]
    if page ~= nil then build(document, page) end
end)
