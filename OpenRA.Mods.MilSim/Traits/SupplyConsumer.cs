using System.Collections.Generic;
using OpenRA.Mods.Common.Traits;
using OpenRA.Traits;

namespace OpenRA.Mods.MilSim.Traits
{
	[Desc("Tracks ammunition, fuel, and supply levels for realistic logistics.")]
	public class SupplyConsumerInfo : TraitInfo
	{
		[Desc("Maximum ammunition points.")]
		public readonly int MaxAmmo = 100;

		[Desc("Ammo consumed per attack action.")]
		public readonly int AmmoPerAttack = 10;

		[Desc("Maximum fuel points. 0 = does not use fuel (infantry).")]
		public readonly int MaxFuel = 0;

		[Desc("Fuel consumed per cell moved.")]
		public readonly int FuelPerCell = 2;

		[Desc("Fuel consumed per tick when stationary (engines idling).")]
		public readonly int FuelPerTickIdle = 0;

		[Desc("Days of supply (food/water). 0 = unlimited.")]
		public readonly int DaysOfSupply = 3;

		public override object Create(ActorInitializer init) => new SupplyConsumer(init, this);
	}

	public class SupplyConsumer : INotifyCreated, ITick
	{
		readonly SupplyConsumerInfo info;
		int currentAmmo;
		int currentFuel;
		int currentSupplyDays;

		public int Ammo => currentAmmo;
		public int Fuel => currentFuel;
		public int SupplyDays => currentSupplyDays;
		public bool HasAmmo => currentAmmo > 0;
		public bool HasFuel => info.MaxFuel == 0 || currentFuel > 0;
		public bool HasSupply => info.DaysOfSupply == 0 || currentSupplyDays > 0;
		public float AmmoPercent => info.MaxAmmo > 0 ? (float)currentAmmo / info.MaxAmmo : 1f;
		public float FuelPercent => info.MaxFuel > 0 ? (float)currentFuel / info.MaxFuel : 1f;

		public SupplyConsumer(ActorInitializer init, SupplyConsumerInfo info)
		{
			this.info = info;
			currentAmmo = info.MaxAmmo;
			currentFuel = info.MaxFuel;
			currentSupplyDays = info.DaysOfSupply;
		}

		void INotifyCreated.Created(Actor self) { }

		void ITick.Tick(Actor self)
		{
			// Fuel consumption while idling
			if (info.FuelPerTickIdle > 0 && currentFuel > 0)
				currentFuel = System.Math.Max(0, currentFuel - info.FuelPerTickIdle);
		}

		public bool ConsumeAmmo(int amount)
		{
			if (currentAmmo < amount)
				return false;

			currentAmmo -= amount;
			return true;
		}

		public bool ConsumeFuel(int amount)
		{
			if (info.MaxFuel == 0)
				return true; // Infantry don't use fuel

			if (currentFuel < amount)
				return false;

			currentFuel -= amount;
			return true;
		}

		public void Resupply(int ammo, int fuel, int supply)
		{
			currentAmmo = System.Math.Min(info.MaxAmmo, currentAmmo + ammo);
			currentFuel = System.Math.Min(info.MaxFuel, currentFuel + fuel);
			if (info.DaysOfSupply > 0)
				currentSupplyDays = System.Math.Min(info.DaysOfSupply, currentSupplyDays + supply);
		}
	}
}
