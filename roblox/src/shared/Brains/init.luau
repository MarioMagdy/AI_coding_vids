-- Made by tools/brains.py
return {
	final = { crossed = { ["1"] = 0.035, ["10"] = 0.349, ["20"] = 0.637, ["60"] = 0.742, ["119"] = 0.858, ["120"] = 0.786 }, brains = { require(script.final_1), require(script.final_10), require(script.final_20), require(script.final_60), require(script.final_120) } },
	fear = { crossed = { ["20"] = 0, ["39"] = 0, ["40"] = 0 }, brains = { require(script.fear_20), require(script.fear_40) } },
}
