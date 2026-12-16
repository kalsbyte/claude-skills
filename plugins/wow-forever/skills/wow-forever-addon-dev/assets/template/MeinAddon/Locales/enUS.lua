-- English strings, loaded first; acts as fallback for every locale.
local _, ns = ...

ns.L = setmetatable({}, { __index = function(_, key) return key end })
local L = ns.L

L["Loaded. Type /ma for options."] = "Loaded. Type /ma for options."
L["Lock frame"] = "Lock frame"
L["Prevents the frame from being moved."] = "Prevents the frame from being moved."
L["Settings reset."] = "Settings reset."
L["Usage: /ma [config|reset]"] = "Usage: /ma [config|reset]"
