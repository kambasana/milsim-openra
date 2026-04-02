-- Suwalki Gap Defense Scenario
-- NATO forces defend the Suwalki corridor against Russian advance from Kaliningrad/Belarus
--
-- SITUATION: Russia has launched a combined arms attack to link Kaliningrad with Belarus,
-- cutting off the Baltic states from NATO. BLUFOR must defend key terrain and delay
-- the advance until reinforcements arrive.

SuwalakiGap = {
	-- Scenario parameters
	ReinforcementTurn = 15,     -- NATO reinforcements arrive at turn 15
	MaxTurns = 30,              -- Scenario ends at turn 30
	ObjectiveLocations = {},    -- Populated from map actors

	-- Briefing text
	Briefing = {
		Situation = "Russian forces from Kaliningrad and Belarus are advancing to seize the Suwalki corridor, " ..
			"a 65km stretch of Polish-Lithuanian border. If they succeed, the Baltic states will be cut off from NATO.",
		Enemy = "2x Russian Motor Rifle Battalions (BTG-equivalent), supported by T-90M company, BM-21 battery, " ..
			"and 2S19 artillery. Expect attack from north (Kaliningrad) and east (Belarus).",
		Friendly = "US Stryker BCT (-) with attached Polish Rosomak company. M777 battery in direct support. " ..
			"HIMARS battery available for deep fires. NATO QRF (Leopard 2 company) arriving Turn 15.",
		Mission = "DEFEND the Suwalki corridor. Deny enemy freedom of movement. Hold key terrain until reinforced.",
		Execution = "Phase 1 (Turn 1-7): Establish defense in depth. Screen forward with recon elements. " ..
			"Phase 2 (Turn 8-15): Delay and attrit advancing enemy. Use HIMARS for deep interdiction. " ..
			"Phase 3 (Turn 15-30): Counterattack with QRF to restore defensive positions.",
	},
}

-- Called when the mission starts
WorldLoaded = function()
	blufor = Player.GetPlayer("BLUFOR")
	opfor = Player.GetPlayer("OPFOR")

	-- Set up objectives
	SuwalakiGap.DefendObjective = blufor.AddObjective("Defend the Suwalki corridor")
	SuwalakiGap.DelayObjective = blufor.AddObjective("Delay Russian advance until Turn 15", "Secondary")
	SuwalakiGap.MinimizeCasualties = blufor.AddObjective("Keep friendly casualties below 30%", "Secondary")

	opfor.AddObjective("Seize the Suwalki corridor and link Kaliningrad with Belarus")

	-- Display briefing
	Media.DisplayMessage("OPERATION BALTIC SHIELD", "Notification")
	Media.DisplayMessage(SuwalakiGap.Briefing.Situation, "Notification")

	-- Set up reinforcement timer
	Trigger.AfterDelay(DateTime.Seconds(SuwalakiGap.ReinforcementTurn * 60), function()
		SpawnReinforcements()
	end)

	-- Track casualties
	SuwalakiGap.InitialBluforUnits = #blufor.GetActors()
end

-- Spawn NATO QRF reinforcements
function SpawnReinforcements()
	Media.DisplayMessage("NATO QRF arriving! Leopard 2 company from Germany on station.", "Notification")
	-- Reinforcement spawn logic would go here using map entry points
end

-- Victory/defeat checks
Tick = function()
	if blufor.HasNoRequiredUnits() then
		blufor.MarkFailedObjective(SuwalakiGap.DefendObjective)
		return
	end

	if opfor.HasNoRequiredUnits() then
		blufor.MarkCompletedObjective(SuwalakiGap.DefendObjective)
		blufor.MarkCompletedObjective(SuwalakiGap.DelayObjective)

		-- Check casualty objective
		local remaining = #blufor.GetActors()
		local casualtyRate = 1.0 - (remaining / SuwalakiGap.InitialBluforUnits)
		if casualtyRate < 0.3 then
			blufor.MarkCompletedObjective(SuwalakiGap.MinimizeCasualties)
		else
			blufor.MarkFailedObjective(SuwalakiGap.MinimizeCasualties)
		end
	end
end
