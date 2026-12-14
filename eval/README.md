# Evaluation

[Research guide](../research/README.md) · [Release diagnostics](results/UNSAID_020_DIAGNOSTICS.md) · [Results archive](results/README.md)

## Run the offline check

```sh
python3 -B eval/runner_ollama.py --mode detector --tier1 off
```

Run from the repository root. This path exercises the local detector on [60 Turkish and English cases](cases.json) using the [rubric](rubric.py). It does not call a model. Compare recall, false alarms on clear requests and the ordering of sensitivity levels together.

## Find a protocol

| Question | Frozen cases | Tools |
| --- | --- | --- |
| Can an intervention help on academic tasks? | [36 cases](live_benchmark.json) | [Sampling](fetch_academic_benchmark.py), [critic](eval_critic_academic.py), [workflow](gemini_live_workflow.py), [summary](summarize_gemini_results.py) |
| What happens on a broader literature sample? | [50 tasks](literature_50.json) | [Sampling](fetch_literature_50.py), [workflow](literature_50_workflow.py), [statistics](summarize_lit50.py) |
| Does a correction persist, and can the assistant catch a false premise? | [Six repair cases](repair_memory_cases.json) | [Workflow](repair_memory_workflow.py) |
| What happens with simulated users? | [Twelve scenarios](../pilot/simulated_ux_cases.json) | [Simulation](simulate_ux_pilot_workflow.py), [pilot notes](../pilot/README.md) |

These historical workflows may require external services, model access or local infrastructure. Preserve recorded inputs and results. Use a separate location for new trials. The [version-specific protocol](results/unsaid-020-protocol.md) describes the 0.2.0 study.
