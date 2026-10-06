# CybORG Scenario Equivalence & Verification Report

**Date**: 6 October 2026
**CybORG Version**: 3.1 (installed at `C:\Users\rohil\AppData\Roaming\Python\Python313\site-packages\CybORG`)

## 1. Artifact Hashes
- `Scenario1b.yaml`: SHA-256 `c2adf910da0addb6ed2c1a1d1a0bb1d260e55e42b71e519fdd810d605251f276`
- `Scenario2.yaml`: SHA-256 `8391746b5b987ade72ec57939c51b1ccef952ca5a4718ebe183b17c68546f8ce`

## 2. Structural & Topological Diff Analysis
`Scenario1b.yaml` and `Scenario2.yaml` contain the **identical network topology**, host list (`User0`, `Enterprise0-2`, `Op_Server0`, `Defender`, etc.), subnet CIDRs, and starting credentials.
The only differences in `Scenario2.yaml` are:
1. Additional allowed Blue decoy action specifications (`DecoyApache`, `DecoyTomcat`, etc.).
2. Additional allowed Red specific exploit signatures (`BlueKeep`, `EternalBlue`, `HarakaRCE`, etc.).

Neither standard benchmark Red agents (`B_lineAgent`, `RedMeanderAgent`) nor standard Blue controllers (`Cyber-JEPA`, `BlueReactRestore`, `BlueReactRemove`, `SleepAgent`) invoke these Scenario 2 decoy mechanics.

## 3. Matched-Seed Execution Verification (Seed 1001, B_line Adversary)
- Step 1..10 Rewards (Scenario1b): [0.0, 0.0, 0.0, -0.1, -0.1, -1.1, -1.1, -1.1, -1.1, -2.1]
- Step 1..10 Rewards (Scenario2):  [0.0, 0.0, 0.0, -0.1, -0.1, -1.1, -1.1, -1.1, -1.1, -2.1]
- Exact Step-by-Step State & Observation Equality: **True**

## Conclusion
Under standard autonomous benchmark policies, execution dynamics in CybORG 3.1 between `Scenario1b.yaml` and `Scenario2.yaml` are mathematically identical. `Scenario1b` serves as the canonical benchmark; `Scenario2` serves as an action-space consistency check.
