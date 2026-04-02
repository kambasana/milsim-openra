using OpenRA.Traits;

namespace OpenRA.Mods.MilSim.Traits
{
	[Desc("Tracks physical fatigue for infantry. Movement and combat increase fatigue. Exhausted units move slower and fight worse.")]
	public class FatigueSystemInfo : TraitInfo
	{
		[Desc("Maximum fatigue before unit is exhausted (0-100).")]
		public readonly int MaxFatigue = 100;

		[Desc("Fatigue gained per cell moved.")]
		public readonly int FatiguePerCell = 5;

		[Desc("Fatigue recovery per tick when stationary.")]
		public readonly int RecoveryRate = 1;

		[Desc("Speed multiplier when exhausted (e.g. 50 = half speed).")]
		public readonly int ExhaustedSpeedPercent = 50;

		[Desc("Fatigue threshold at which penalties begin.")]
		public readonly int TiredThreshold = 60;

		public override object Create(ActorInitializer init) => new FatigueSystem(init, this);
	}

	public class FatigueSystem : ITick
	{
		readonly FatigueSystemInfo info;
		int currentFatigue;
		bool isMoving;

		public int Fatigue => currentFatigue;
		public bool IsTired => currentFatigue >= info.TiredThreshold;
		public bool IsExhausted => currentFatigue >= info.MaxFatigue;
		public int SpeedModifier => IsExhausted ? info.ExhaustedSpeedPercent : (IsTired ? 75 : 100);

		public FatigueSystem(ActorInitializer init, FatigueSystemInfo info)
		{
			this.info = info;
			currentFatigue = 0;
		}

		void ITick.Tick(Actor self)
		{
			// Recovery when stationary
			if (!isMoving && currentFatigue > 0)
				currentFatigue = System.Math.Max(0, currentFatigue - info.RecoveryRate);

			isMoving = false;
		}

		public void OnMoved()
		{
			isMoving = true;
			currentFatigue = System.Math.Min(info.MaxFatigue,
				currentFatigue + info.FatiguePerCell);
		}
	}
}
