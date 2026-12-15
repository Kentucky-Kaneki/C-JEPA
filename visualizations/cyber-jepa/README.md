# Cyber-JEPA interactive lab

Open [Cyber-JEPA.html](../../Cyber-JEPA.html) in a modern browser. The single file contains the interface, drawings and recordings. It needs no server or network connection.

## A two-minute demonstration

1. Choose **Try a decision**. Read the two host weights and choose a machine before revealing the hidden labels.
2. Watch the chosen recording. A request issued at decision 5 executes at the end of tick 9. In the sampled example the office workstation clears. Greedy selection instead restores a clean public server.
3. Use **Compare both outcomes** to see the full-network compromise curves. Point out that the seven drawn hosts are a subset. The moving packets and central shield are teaching illustrations.
4. Return to tick 5, select a computer and use **Inspect**. Each grid contains all 64 latent coordinates. The horizon selector changes the visualized forecast. The controller received all three horizons. Observations precede the tick, and the hidden-state overlay follows the tick.
5. Open **Inside Cyber-JEPA** and switch between **Original paper** and **JEPA + RL**. Use **Training** to find the recorded intervention inputs, then **Decision** to see what survives deployment. Choose **Trace signal** to walk through the components. Select a component and choose **Inspect component** to expand it.
6. Use **Applications** to distinguish possible operational uses, simulated interventions and the separate offline authentication study.

## Presenting the architecture

Append `#architecture` or `#rl` to the local file URL to open directly on either circuit. The original paper view uses the actual weighted score with hypothetical inputs and an example cutoff. The wire to the encoder indicates its pretraining. The original predictor and future target are absent at decision time.

The RL decision view loads the selected defender's recorded tick-5 host state and Wait forecasts. Choose a host and inspect the timing and host choice heads. **See in replay** opens that host at the same decision in the active run. Changing the viewed horizon does not retrain the policy or remove its other inputs. The training diagrams show the JEPA representation objective. PPO is trained separately on simulator reward. The extension tests whether using predicted states improves recovery, which remains an open empirical question.

## Evidence and regeneration

The exporter instruments the existing evaluation function without changing the policy or simulator. It uses the frozen host encoder and predictor from r2_r5 and the factorized current-plus-future PPO checkpoint at update 250, seed 17. Development episode 81006 and policy sampling seed 67005 were selected for illustration after inspecting outcomes. The same network seed was evaluated greedily. Compare the aggregate sample results in the saved r6_u250 result file. This checkpoint had three observed clearances across 150 sampled development rollouts. Avoid extrapolating from one successful example.

The selected traces include real accepted requests, executions and observed clearances. The exporter checks model feature agreement at eligible decisions, reconstructs Wait forecasts and later target encodings offline, and rounds coordinates to three decimals. A forecast gap can reflect actions taken after prediction. The simulator state never enters the actor. The interface performs no live training or inference.

Run from the repository root to rebuild from the included recording using standard Python.

~~~powershell
python visualizations/cyber-jepa/build.py
~~~

This branch includes the exported recording. Producing a fresh recording requires the research checkout's replay exporter, trained checkpoints, and simulator environment. Sections III–IV of the original manuscript describe the contextual encoder and zone anomaly gate.
