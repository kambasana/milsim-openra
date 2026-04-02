using OpenRA.Traits;

namespace OpenRA.Mods.MilSim.Traits
{
	[Desc("Defines the unit's detection signature across visual, thermal, acoustic, and radar spectra.")]
	public class DetectionSignatureInfo : TraitInfo
	{
		[Desc("Visual signature (0-100). Higher = easier to spot visually.")]
		public readonly int Visual = 50;

		[Desc("Thermal/IR signature (0-100). Vehicles with engines run hot.")]
		public readonly int Thermal = 50;

		[Desc("Acoustic signature (0-100). Artillery and heavy vehicles are loud.")]
		public readonly int Acoustic = 30;

		[Desc("Radar cross-section (0-100). Only relevant for vehicles/aircraft.")]
		public readonly int Radar = 0;

		[Desc("Flash signature when firing (0-100). Muzzle flash for counter-battery radar.")]
		public readonly int FlashWhenFiring = 0;

		[Desc("Camouflage effectiveness (0-100). Reduces all signatures.")]
		public readonly int Camouflage = 0;

		public override object Create(ActorInitializer init) => new DetectionSignature(init, this);
	}

	public class DetectionSignature : INotifyCreated
	{
		readonly DetectionSignatureInfo info;
		bool isFiring;
		int terrainConcealmentBonus;

		public int EffectiveVisual => System.Math.Max(0, info.Visual - info.Camouflage - terrainConcealmentBonus);
		public int EffectiveThermal => System.Math.Max(0, info.Thermal - info.Camouflage / 2);
		public int EffectiveAcoustic => info.Acoustic; // Camouflage doesn't help with noise
		public int EffectiveRadar => System.Math.Max(0, info.Radar - info.Camouflage / 3);
		public int FlashSignature => isFiring ? info.FlashWhenFiring : 0;

		public DetectionSignature(ActorInitializer init, DetectionSignatureInfo info)
		{
			this.info = info;
		}

		void INotifyCreated.Created(Actor self) { }

		public void SetTerrainConcealment(int bonus)
		{
			terrainConcealmentBonus = bonus;
		}

		public void SetFiring(bool firing)
		{
			isFiring = firing;
		}
	}
}
