-- MeinAddon: Vorlage für WoW Forever (Retail-12.x-API, Midnight-Einschränkungen).
-- Beispiel: verschiebbarer Lebensbalken des Spielers, der Secret Values sicher anzeigt.
local addonName, ns = ...
local L = ns.L

local CreateFrame, InCombatLockdown, UnitHealth, UnitHealthMax =
      CreateFrame, InCombatLockdown, UnitHealth, UnitHealthMax

ns.IS_FOREVER = WOW_PROJECT_CAMELOT ~= nil and WOW_PROJECT_ID == WOW_PROJECT_CAMELOT

local defaults = {
    version = 1,
    profile = { locked = false, pos = { "CENTER", "CENTER", 0, -150 } },
}

local function CopyDefaults(src, dst)
    for k, v in pairs(src) do
        if type(v) == "table" then
            if type(dst[k]) ~= "table" then dst[k] = {} end
            CopyDefaults(v, dst[k])
        elseif dst[k] == nil then
            dst[k] = v
        end
    end
    return dst
end

-- Event-Dispatcher: ns:EVENT_NAME(...) wird aufgerufen
local events = CreateFrame("Frame")
events:SetScript("OnEvent", function(_, event, ...)
    local handler = ns[event]
    if handler then handler(ns, ...) end
end)

-- Hauptrahmen ------------------------------------------------------------
local function BuildFrame()
    local f = CreateFrame("Frame", "MeinAddonFrame", UIParent, "BackdropTemplate")
    f:SetSize(180, 26)
    f:SetBackdrop({
        bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
        edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        edgeSize = 10, insets = { left = 2, right = 2, top = 2, bottom = 2 },
    })
    f:SetBackdropColor(0, 0, 0, 0.6)
    f:SetMovable(true)
    f:EnableMouse(true)
    f:RegisterForDrag("LeftButton")
    f:SetScript("OnDragStart", function(self)
        if not ns.db.profile.locked then self:StartMoving() end
    end)
    f:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local point, _, relPoint, x, y = self:GetPoint()
        ns.db.profile.pos = { point, relPoint, x, y }
    end)

    local bar = CreateFrame("StatusBar", nil, f)
    bar:SetPoint("TOPLEFT", 4, -4)
    bar:SetPoint("BOTTOMRIGHT", -4, 4)
    bar:SetStatusBarTexture("Interface\\TargetingFrame\\UI-StatusBar")
    bar:SetStatusBarColor(0.1, 0.8, 0.1)
    bar.text = bar:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    bar.text:SetPoint("CENTER")
    f.bar = bar

    ns.frame = f
end

function ns:RestorePosition()
    local p = self.db.profile.pos
    self.frame:ClearAllPoints()
    self.frame:SetPoint(p[1], UIParent, p[2], p[3], p[4])
end

-- Secret-sicheres Update: Werte nur an Widgets weiterreichen, die Secrets annehmen
-- (StatusBar:SetMinMaxValues/SetValue, FontString:SetText). Rechnen nur mit offenen Werten.
function ns:UpdateHealth()
    local bar = self.frame.bar
    local cur, max = UnitHealth("player"), UnitHealthMax("player")
    bar:SetMinMaxValues(0, max)
    bar:SetValue(cur)
    if issecretvalue and (issecretvalue(cur) or issecretvalue(max)) then
        bar.text:SetText(cur)
    elseif max and max > 0 then
        bar.text:SetFormattedText("%d / %d (%.0f%%)", cur, max, cur / max * 100)
    end
end

-- Events -----------------------------------------------------------------
function ns:ADDON_LOADED(name)
    if name ~= addonName then return end
    MeinAddonDB = CopyDefaults(defaults, MeinAddonDB or {})
    MeinAddonCharDB = MeinAddonCharDB or {}
    self.db, self.charDB = MeinAddonDB, MeinAddonCharDB
    events:UnregisterEvent("ADDON_LOADED")
    self:InitOptions()            -- Options.lua
    events:RegisterEvent("PLAYER_LOGIN")
end

function ns:PLAYER_LOGIN()
    BuildFrame()
    self:RestorePosition()
    events:RegisterUnitEvent("UNIT_HEALTH", "player")
    events:RegisterUnitEvent("UNIT_MAXHEALTH", "player")
    self:UpdateHealth()
    print("|cff33ff99" .. addonName .. "|r: " .. L["Loaded. Type /ma for options."])
end

function ns:UNIT_HEALTH() self:UpdateHealth() end
ns.UNIT_MAXHEALTH = ns.UNIT_HEALTH

-- Änderungen an geschützten Frames im Kampf aufschieben (Beispielmuster)
local pending = {}
function ns:RunOutOfCombat(fn)
    if InCombatLockdown() then
        pending[#pending + 1] = fn
        events:RegisterEvent("PLAYER_REGEN_ENABLED")
    else
        fn()
    end
end
function ns:PLAYER_REGEN_ENABLED()
    events:UnregisterEvent("PLAYER_REGEN_ENABLED")
    for i = 1, #pending do pending[i]() end
    wipe(pending)
end

events:RegisterEvent("ADDON_LOADED")

-- Addon-Kompartment (Minikarte) – Name muss zur TOC passen
function MeinAddon_OnCompartmentClick()
    ns:OpenOptions()
end

-- Slash-Befehle ----------------------------------------------------------
SLASH_MEINADDON1 = "/meinaddon"
SLASH_MEINADDON2 = "/ma"
SlashCmdList.MEINADDON = function(msg)
    msg = strtrim(msg or ""):lower()
    if msg == "" or msg == "config" then
        ns:OpenOptions()
    elseif msg == "reset" then
        -- in-place zurücksetzen: die Settings-API hält eine Referenz auf ns.db.profile
        wipe(ns.db.profile)
        CopyDefaults(defaults.profile, ns.db.profile)
        ns:RestorePosition()
        print("|cff33ff99" .. addonName .. "|r: " .. L["Settings reset."])
    else
        print("|cff33ff99" .. addonName .. "|r: " .. L["Usage: /ma [config|reset]"])
    end
end
