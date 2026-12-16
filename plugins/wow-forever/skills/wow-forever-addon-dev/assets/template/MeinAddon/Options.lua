-- Einstellungsmenü über die moderne Settings-API (Esc > Optionen > AddOns).
-- Signaturen geprüft gegen Blizzard_Settings_Shared/Blizzard_Settings.lua (Forever 1.60.1).
local addonName, ns = ...
local L = ns.L

function ns:InitOptions()
    local category = Settings.RegisterVerticalLayoutCategory(addonName)

    -- RegisterAddOnSetting(category, eindeutigeVariable, schlüssel, tabelle, typ, anzeigename, standard)
    local locked = Settings.RegisterAddOnSetting(category,
        addonName .. "_Locked", "locked", self.db.profile,
        Settings.VarType.Boolean, L["Lock frame"], false)
    Settings.CreateCheckbox(category, locked, L["Prevents the frame from being moved."])

    Settings.RegisterAddOnCategory(category)
    self.settingsCategory = category
end

function ns:OpenOptions()
    if self.settingsCategory then
        Settings.OpenToCategory(self.settingsCategory:GetID())
    end
end
