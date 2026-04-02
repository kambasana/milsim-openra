using OpenRA.Mods.Common.Traits;
using OpenRA.Traits;

namespace OpenRA.Mods.MilSim.Traits
{
	[Desc("Tracks unit morale. Under fire, morale drops. When too low, units may break and rout.")]
	public class MoraleSystemInfo : TraitInfo
	{
		[Desc("Starting morale (0-100).")]
		public readonly int InitialMorale = 100;

		[Desc("Morale recovery per tick when not in contact.")]
		public readonly int RecoveryRate = 1;

		[Desc("Training level modifier. Green=-15, Regular=0, Veteran=+10, Elite=+20")]
		public readonly int TrainingModifier = 0;

		[Desc("Morale threshold below which unit is 'Shaken' (reduced effectiveness).")]
		public readonly int ShakenThreshold = 60;

		[Desc("Morale threshold below which unit is 'Broken' (retreats to cover).")]
		public readonly int BrokenThreshold = 20;

		[Desc("Morale threshold below which unit is 'Routed' (flees the battlefield).")]
		public readonly int RoutedThreshold = 0;

		public override object Create(ActorInitializer init) => new MoraleSystem(init, this);
	}

	public class MoraleSystem : ITick, INotifyDamage
	{
		readonly MoraleSystemInfo info;
		int currentMorale;
		int ticksSinceContact;

		public int Morale => currentMorale;
		public bool IsShaken => currentMorale <= info.ShakenThreshold;
		public bool IsBroken => currentMorale <= info.BrokenThreshold;
		public bool IsRouted => currentMorale <= info.RoutedThreshold;

		public MoraleState State
		{
			get
			{
				if (IsRouted) return MoraleState.Routed;
				if (IsBroken) return MoraleState.Broken;
				if (IsShaken) return MoraleState.Shaken;
				return MoraleState.Confident;
			}
		}

		public MoraleSystem(ActorInitializer init, MoraleSystemInfo info)
		{
			this.info = info;
			currentMorale = info.InitialMorale;
			ticksSinceContact = 0;
		}

		void ITick.Tick(Actor self)
		{
			ticksSinceContact++;

			// Recover morale when not in contact
			if (ticksSinceContact > 50 && currentMorale < info.InitialMorale)
			{
				currentMorale = System.Math.Min(info.InitialMorale,
					currentMorale + info.RecoveryRate);
			}
		}

		void INotifyDamage.Damaged(Actor self, AttackInfo e)
		{
			ticksSinceContact = 0;

			// Morale drops proportional to damage taken relative to max HP
			var health = self.TraitOrDefault<Health>();
			if (health == null)
				return;

			var damageRatio = (float)e.Damage.Value / health.MaxHP;
			var moraleLoss = (int)(damageRatio * 30) - info.TrainingModifier;
			moraleLoss = System.Math.Max(1, moraleLoss);

			currentMorale = System.Math.Max(0, currentMorale - moraleLoss);
		}

		public void ApplySuppression(int amount)
		{
			ticksSinceContact = 0;
			currentMorale = System.Math.Max(0, currentMorale - amount);
		}

		public void Rally(int amount)
		{
			currentMorale = System.Math.Min(info.InitialMorale, currentMorale + amount);
		}
	}

	public enum MoraleState
	{
		Confident,
		Shaken,
		Broken,
		Routed
	}
}
