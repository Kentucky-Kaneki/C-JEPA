# Theory, Problem Formulation & Telemetry Ingestion Innovations

> **Folder**: `paper_submission_pack/`  
> **Target Manuscript Sections**: Section 3 (Problem Formulation) & Section 4.1–4.3 (Architecture & Ingestion)

---

## 1. Mathematical Formulation: Enterprise Cyber Dec-POMDP

Enterprise cyber defense is formalized as a Decentralized Partially Observable Markov Decision Process (Dec-POMDP):
$$\mathcal{M} = \langle \mathcal{N}, \mathcal{S}, \{\mathcal{A}_i\}_{i=1}^N, \mathcal{P}, \{\mathcal{R}_i\}_{i=1}^N, \{\Omega_i\}_{i=1}^N, \mathcal{O}, \gamma \rangle$$

### 1.1 State Space ($\mathcal{S}$) and Latent Adversary Properties
The true environment state $s_t \in \mathcal{S}$ is factored across hosts $\mathcal{H} = \{h_1, \dots, h_M\}$ and network links $\mathcal{E}$:
$$s_t = \left( \{ \text{state}_t(h) \}_{h \in \mathcal{H}}, \, \{ \text{traffic}_t(e) \}_{e \in \mathcal{E}}, \, \text{phase}_t \right)$$
For each host $h$, the internal state contains:
$$\text{state}_t(h) = \left( \text{privilege}_t(h) \in \{\text{None}, \text{User}, \text{Root}\}, \, \text{sessions}_t(h), \, \text{services}_t(h), \, \text{compromised\_files}_t(h) \right)$$
**Crucial Condition**: The Blue defensive team receives **zero direct observation** of `privilege`, `sessions`, or `compromised_files`. These are hidden latent variables that must be inferred solely through indirect external telemetry.

### 1.2 Asymmetric Local Observation Spaces ($\Omega_i$)
Each Blue agent $i \in \{0, \dots, 4\}$ observes a local partial view $o_{i,t} = \mathcal{O}(s_t, i) \in \mathbb{R}^{D_{\text{raw}, i}}$:
- **Agents 0–3 (Deployed Zone Defenders)**: $D_{\text{raw}} = 92$ features:
  - $\text{mission\_phase} \in \{0, 1, 2\}$ (1 feature)
  - Subnet state block (59 features): subnet one-hot (9), blocked subnets (9), comms policy (9), process flags (16), connection flags (16)
  - Inter-agent message buffer (32 features)
- **Agent 4 (Headquarters Defender)**: $D_{\text{raw}} = 210$ features:
  - $\text{mission\_phase}$ (1 feature)
  - Three concatenated subnet blocks (Admin, Office, Public): $3 \times 59 = 177$ features
  - Inter-agent message buffer (32 features)

### 1.3 Enterprise Reward Function & Cost Asymmetry
The multi-agent team receives an aggregate episodic reward reflecting mission availability and security:
$$R_t = \sum_{i=1}^N \left( R_{i,t}^{\text{RIA}} + R_{i,t}^{\text{ASF}} + R_{i,t}^{\text{LWF}} \right)$$
- **Red Impact Action ($R^{\text{RIA}}$)**: -1 to -5 penalty whenever Red achieves operational impact (e.g., executing ransomware, database exfiltration, Crown Jewel access).
- **Access Service Fail ($R^{\text{ASF}}$)**: -1 to -5 penalty whenever a legitimate client cannot reach a required enterprise network service.
- **Local Work Fail ($R^{\text{LWF}}$)**: -1 to -3 penalty per host whenever a legitimate Green enterprise user cannot complete local tasks because Blue has rebooted, restored, or isolated their machine.

**The Operational Penalty Dilemma**: Naive defenders that constantly issue `Restore` or `Remove` actions trigger hundreds of LWF penalties. In the official AAAI 2025 benchmark, doing nothing (`SleepAgent`) achieved a score of -32.90 on nominal/early phases, whereas aggressive reactive defenders scored -103.00!

---

## 2. Why Reconstructive World Models Fail in Cybersecurity

Standard model-based reinforcement learning algorithms (e.g., DreamerV1–V3, World Models) learn a latent transition model coupled with an observation decoder:
$$\text{Transition: } \hat{z}_{t+1} \sim p_\theta(z_{t+1} \mid z_t, a_t), \qquad \text{Decoder: } \hat{x}_{t+1} \sim q_\psi(x_{t+1} \mid \hat{z}_{t+1})$$
Trained via the reconstruction loss:
$$\mathcal{L}_{\text{recon}} = \mathbb{E} \left[ \| x_{t+1} - \hat{x}_{t+1} \|_2^2 \right]$$

### The Theorem of Cyber Staticity Collapse:
In cyber network telemetry, let $x_t \in \{0, 1\}^D$ be the observation vector. We define the step-to-step staticity ratio $\rho$:
$$\rho = \mathbb{E}_t \left[ \frac{1}{D} \sum_{j=1}^D \mathbb{I}(x_{t+1}^{(j)} = x_t^{(j)}) \right]$$
In CybORG and real-world network logs, **$\rho > 0.90$** (over 90% of features remain invariant from step to step).
Under reconstruction loss:
$$\mathcal{L}_{\text{recon}} = \sum_{j \in \text{static}} (x_t^{(j)} - \hat{x}_{t+1}^{(j)})^2 + \sum_{k \in \text{dynamic}} (x_{t+1}^{(k)} - \hat{x}_{t+1}^{(k)})^2$$
Because the static terms comprise $>90\%$ of the gradient magnitude, the decoder network minimizes loss by learning the trivial identity mapping $\hat{x}_{t+1} \approx x_t$. The latent encoder is thus rewarded only for encoding static background topology, completely ignoring the sparse dynamic compromise indicators ($\le 1–2$ bits of active compromise).

---

## 3. The Cyber-JEPA Solution: Latent-Space Predictive Transitions

Cyber-JEPA completely eliminates the reconstructive decoder $q_\psi$. Predictions occur strictly in **latent embedding space**:
$$\hat{z}_{t+1} = P_\phi(z_t, a_t^{Blue}) \approx f_{\bar{\theta}}(o_{t+1})$$
- **Target Encoder Update**:
  $$\bar{\theta}_{t+1} \leftarrow \tau \bar{\theta}_t + (1 - \tau) \theta_t, \quad \tau \in [0.99, 0.999]$$
- **Loss Function**:
  $$\mathcal{L}_{\text{JEPA}}(\theta, \phi) = \mathbb{E}_{w_t, a_t, o_{t+1}} \left[ \| P_\phi(f_\theta(w_t), a_t) - \text{sg}(f_{\bar{\theta}}(o_{t+1})) \|_2^2 \right]$$
Because gradients are stopped at the target encoder ($\text{sg}$), the model cannot collapse into an identity predictor. It is forced to learn abstract relational dynamics that predict true state transitions.

---

## 4. The Ingestion Method: Flat Temporal Vectors vs. Hierarchical Tokenization

### 4.1 Temporal History Buffer ($H=4$)
Defenders maintain a sliding context window $\mathbf{w}_t = [ \hat{o}_{t-H+1}, \dots, \hat{o}_t ] \in \mathbb{R}^{H \times D_{\text{obs}}}$ ($H=4$). The Transformer encoder computes temporal self-attention across the history window:
$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$
This resolves partial observability by connecting earlier reconnaissance actions with subsequent lateral movement steps.

### 4.2 Mathematical & Empirical Proof of Hierarchical Pooling Collapse
We investigated whether grouping features into physical entities (host tokens, subnet tokens) improves representation quality:

#### The Four Representation Paradigms:
1. **Flat Temporal (`flat_h4_control`)**: Ingests the full observation vector as a unified temporal entity.
2. **Feature Tokens (`feature_token_predictor`)**: Treats each observable feature as an individual token.
3. **Host Tokens (`host_token_predictor`)**: Groups features per physical host.
4. **Hierarchical Subnet Pooling (`hierarchical_current`)**: Two-stage aggregation pooling host tokens into subnet tokens before predicting network-wide state.

#### Phase 3 Experimental Results (Decision Tree Evidence):
| Ingestion Architecture | Feature Aggregator | Macro F1 (State Estimation) | Cross-Policy Transfer F1 | Effective Rank ($\text{EffRank}$) | Status / Verdict |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Flat Temporal ($H=4$)** | Linear Projection + Temporal Mean | **0.8776** | **0.8314** | **15.6** | **Optimal Baseline** |
| **Feature Tokens** | Token-Preserving Transformer | **0.8753** | **0.8309** | **7.3** | Competitive Parity ($p=0.3617$) |
| **Learned Query Pool** | Cross-Attention Query Pooling | 0.8584 | 0.7952 | 4.5 | Degraded / Rank Collapse ($p=0.0041$) |
| **Host Tokens** | Host-Centric Projection | 0.8657 | 0.8153 | 4.8 | Moderate Drop |
| **Hierarchical Subnet Pooling** | Two-Stage Subnet Mean Pooling | **0.6603** | **0.5663** | **1.4** | **Catastrophic Rank Collapse** |

#### Why Hierarchical Pooling Fails (The Dilution Effect):
Let $x_{h,t}$ be the feature vector for host $h \in \{1, \dots, M\}$. In hierarchical pooling:
$$z_{\text{subnet}, t} = \frac{1}{M} \sum_{h=1}^M \phi(x_{h,t})$$
If host $h^*$ is compromised while all other $M-1$ hosts remain clean:
$$z_{\text{subnet}, t} = \frac{1}{M} \phi(x_{h^*,t}) + \frac{M-1}{M} \phi(x_{\text{clean}})$$
As network scale $M$ increases, the compromised host's signal is diluted by a factor of $1/M$. Because static features dominate $x_{\text{clean}}$, the representation collapses onto a 1-dimensional manifold ($\text{EffRank} \to 1.4$). In contrast, **Flat temporal vector ingestion preserves all dimensional components**, maintaining an Effective Rank of **15.6**.

---

## 5. Zero-Padding Dimension Adaptation for Asymmetric Dec-POMDPs

In CAGE 4, Deployed Zones observe 92 features while Headquarters observes 210 features. Rather than training separate bespoke architectures, Cyber-JEPA maps both into **canonical pretrained projection dimensions**:
- **Scale 25 ($D_{\text{obs}} = 100$)**: Ingests 92-dim zone observations zero-padded to 100:
  $$\hat{o}_{i,t} = [ \tilde{o}_{i,t}^{(1:92)}, \, \mathbf{0}^8 ]^\top \in \mathbb{R}^{100}$$
- **Scale 100 ($D_{\text{obs}} = 400$)**: Ingests 210-dim HQ observations zero-padded to 400:
  $$\hat{o}_{4,t} = [ \tilde{o}_{4,t}^{(1:210)}, \, \mathbf{0}^{190} ]^\top \in \mathbb{R}^{400}$$

Because self-attention maps zero-padded inputs to constant bias offsets, learned temporal representations transfer zero-shot across network scales without weight mutation.
