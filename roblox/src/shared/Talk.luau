--[[
	What they say in the chat. Lines are only ever triggered by something that really happened on the street.
]]
local Talk = {}
Talk.__index = Talk

Talk.NAMES = { "Hamada_01", "xX_Hamada_Xx", "Hamada2009", "NotHamada", "Hamada_alt", "HamadaPro", "Hamada_YT", "iHamada", "Hamada_real", "Hamadaaaa", "Hamada_v2", "CoolHamada7", "Hamada_mom", "HamadaBro", "Dr_Hamada", "Hamada_404", "LilHamada", "HamadaBuilds", "Hamada_backup", "Hamada_final2" }
local KIND = { "a CAR", "a TAXI", "a MICROBUS", "a TUK-TUK", "a BUS", "a BREAD DELIVERY" }
local HIT = { "oof", "lag", "who put a bus here", "i had right of way", "reported", "he didnt even beep", "my slippers :(", "oof oof oof", "bro was PARKED", "1 star", "was that uncle hassan", "it was green" }
local WON = { "KOSHARY", "ez", "extra dakka pls", "first try", "MOM I DID IT", "ok how do i get back" }
local WAIT = { "you go first", "no you", "is it safe", "ask the cat", "brb 4 years", "what is this obby", "after this one", "ok after THIS one", "is there a bridge", "guys the cat did it" }

function Talk.new(rng, say)
	return setmetatable({ rng = rng, out = say or function() end, quiet = 0, bag = {} }, Talk)
end

local function draw(self, list)
	local b = self.bag[list]
	if not b or #b == 0 then b = table.clone(list); self.bag[list] = b end
	return table.remove(b, self.rng:NextInteger(1, #b))
end

function Talk:hit(name: string, kind: number)
	self.out("oof", name, name .. " met " .. KIND[kind])
	if self.quiet <= 0 then self.quiet = 14; self.out("chat", name, draw(self, HIT)) end
end
function Talk:crossed(name: string, oofs: number)
	self.out("won", name, name .. " reached the KOSHARY")
	if self.quiet <= 0 then self.quiet = 14; self.out("chat", name, if oofs > 2 and self.rng:NextNumber() < 0.5 then "only took " .. (oofs + 1) .. " tries" else draw(self, WON)) end
end
function Talk:left(name: string) self.out("left", name, name .. " left the game.") end
function Talk:idle(name: string, world)
	self.quiet -= 1
	if self.quiet < -30 then self.quiet = 40; self.out("chat", name, draw(self, WAIT)) end
end

return Talk
