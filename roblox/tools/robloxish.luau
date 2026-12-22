--!native
--!optimize 2
-- The one piece of Roblox the brain library needs: Random. Same methods, ordinary generator (xorshift32 pair).
local Random = {}
Random.__index = Random
local band, bxor, lshift, rshift = bit32.band, bit32.bxor, bit32.lshift, bit32.rshift
function Random.new(seed: number?)
	local s = math.floor((seed or os.clock() * 1e6) % 4294967296)
	local self = setmetatable({ a = bxor(s, 0x9E3779B9), b = bxor(band(s * 7 + 12345, 0xFFFFFFFF), 0x6C078965) }, Random)
	if self.a == 0 then self.a = 1 end
	if self.b == 0 then self.b = 1 end
	for _ = 1, 20 do self:_next() end
	return self
end
function Random:_next(): number
	local x, y = self.a, self.b
	self.a = y
	x = bxor(x, lshift(x, 23)); x = bxor(x, rshift(x, 17)); x = bxor(x, y, rshift(y, 26))
	self.b = x
	return band(x + y, 0xFFFFFFFF)
end
function Random:NextNumber(lo: number?, hi: number?): number
	local u = self:_next() / 4294967296
	if lo then return lo + (hi - lo) * u end
	return u
end
function Random:NextInteger(lo: number, hi: number): number return lo + math.floor(self:NextNumber() * (hi - lo + 1)) end
return { Random = Random }
