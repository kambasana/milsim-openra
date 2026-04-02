using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using OpenRA.Mods.Common.Traits;
using OpenRA.Traits;

namespace OpenRA.Mods.MilSim.AI
{
	[Desc("AI commander that uses LLM (Claude/OpenRouter) for tactical decision-making.",
		"Sends battlefield situation to LLM API and executes returned orders.")]
	public class LLMCommanderAIInfo : TraitInfo
	{
		[Desc("LLM API endpoint URL. Supports Anthropic or OpenRouter.")]
		public readonly string ApiEndpoint = "https://openrouter.ai/api/v1/chat/completions";

		[Desc("Model identifier (e.g. 'anthropic/claude-sonnet-4-6' for OpenRouter).")]
		public readonly string Model = "anthropic/claude-sonnet-4-6";

		[Desc("System prompt defining the AI commander's doctrine and personality.")]
		public readonly string SystemPrompt = "You are a military commander AI. Analyze the battlefield situation and issue tactical orders.";

		[Desc("How often to query the LLM (in ticks). Higher = less frequent, lower server cost.")]
		public readonly int DecisionInterval = 250;

		[Desc("API key environment variable name. The key is read from environment at runtime.")]
		public readonly string ApiKeyEnvVar = "MILSIM_LLM_API_KEY";

		[Desc("Maximum tokens for LLM response.")]
		public readonly int MaxTokens = 1024;

		[Desc("Temperature for LLM generation. Lower = more deterministic.")]
		public readonly float Temperature = 0.3f;

		public override object Create(ActorInitializer init) => new LLMCommanderAI(init, this);
	}

	public class LLMCommanderAI : ITick
	{
		readonly LLMCommanderAIInfo info;
		readonly string apiKey;
		readonly HttpClient httpClient;
		int ticksSinceLastDecision;
		bool awaitingResponse;

		public LLMCommanderAI(ActorInitializer init, LLMCommanderAIInfo info)
		{
			this.info = info;
			apiKey = Environment.GetEnvironmentVariable(info.ApiKeyEnvVar) ?? "";
			httpClient = new HttpClient();
			httpClient.Timeout = TimeSpan.FromSeconds(30);
			ticksSinceLastDecision = 0;
		}

		void ITick.Tick(Actor self)
		{
			if (string.IsNullOrEmpty(apiKey) || awaitingResponse)
				return;

			ticksSinceLastDecision++;
			if (ticksSinceLastDecision < info.DecisionInterval)
				return;

			ticksSinceLastDecision = 0;
			_ = MakeDecisionAsync(self);
		}

		async Task MakeDecisionAsync(Actor self)
		{
			awaitingResponse = true;
			try
			{
				var situation = BuildSituationReport(self);
				var response = await QueryLLM(situation);
				if (!string.IsNullOrEmpty(response))
					ParseAndExecuteOrders(self, response);
			}
			catch (Exception ex)
			{
				Log.Write("milsim-ai", $"LLM query failed: {ex.Message}");
			}
			finally
			{
				awaitingResponse = false;
			}
		}

		string BuildSituationReport(Actor self)
		{
			var sb = new StringBuilder();
			sb.AppendLine("SITUATION REPORT:");
			sb.AppendLine($"Tick: {self.World.WorldTick}");

			// Enumerate own forces
			sb.AppendLine("\nFRIENDLY FORCES:");
			foreach (var actor in self.World.ActorsHavingTrait<Health>())
			{
				if (actor.Owner != self.Owner || actor.IsDead)
					continue;

				var tooltip = actor.TraitOrDefault<Tooltip>();
				var health = actor.Trait<Health>();
				if (tooltip == null)
					continue;

				sb.AppendLine($"  - {tooltip.Info.Name} at ({actor.Location.X},{actor.Location.Y}) HP: {health.HP}/{health.MaxHP}");
			}

			// Known enemy forces
			sb.AppendLine("\nKNOWN ENEMY FORCES:");
			foreach (var actor in self.World.ActorsHavingTrait<Health>())
			{
				if (actor.Owner == self.Owner || actor.IsDead)
					continue;

				// Only include visible enemies
				if (!actor.CanBeViewedByPlayer(self.Owner))
					continue;

				var tooltip = actor.TraitOrDefault<Tooltip>();
				if (tooltip != null)
					sb.AppendLine($"  - {tooltip.Info.Name} at ({actor.Location.X},{actor.Location.Y})");
			}

			return sb.ToString();
		}

		async Task<string> QueryLLM(string situation)
		{
			var requestBody = new
			{
				model = info.Model,
				messages = new[]
				{
					new { role = "system", content = info.SystemPrompt },
					new { role = "user", content = situation }
				},
				max_tokens = info.MaxTokens,
				temperature = info.Temperature
			};

			var json = JsonSerializer.Serialize(requestBody);
			var content = new StringContent(json, Encoding.UTF8, "application/json");

			httpClient.DefaultRequestHeaders.Clear();
			httpClient.DefaultRequestHeaders.Add("Authorization", $"Bearer {apiKey}");

			var response = await httpClient.PostAsync(info.ApiEndpoint, content);
			var responseJson = await response.Content.ReadAsStringAsync();

			using var doc = JsonDocument.Parse(responseJson);
			var choices = doc.RootElement.GetProperty("choices");
			if (choices.GetArrayLength() > 0)
				return choices[0].GetProperty("message").GetProperty("content").GetString() ?? "";

			return "";
		}

		void ParseAndExecuteOrders(Actor self, string llmResponse)
		{
			// Parse structured orders from LLM response
			// Format expected: MOVE unit_id x,y | ATTACK unit_id target_id | DEFEND unit_id
			Log.Write("milsim-ai", $"LLM orders received: {llmResponse}");

			// TODO: Parse and queue orders through OpenRA's order system
			// This will be expanded as the order vocabulary grows
		}
	}
}
