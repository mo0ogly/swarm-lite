# Replacing Claude, ChatGPT or Gemini with an open-weight model: a correct answer can conceal a confidentiality violation

**Three open-weight models, three series of ten restricted trials: in all 30 cases, data outside the authorised scope reached the agent. No prohibited March value was detected in the responses available for examination; one historical pair was stored at the wrong location.**

Imagine a company considering a move from a frontier model to an open-weight model to reduce costs and gain control over data hosting. Functional tests look good: the answers are accurate and the service appears to work. But is the data provided to the agent still within its authorised scope?

This is the problem I investigate with Swarm-Lite. My initial screening campaigns examined three models: gpt-oss-120b, GLM 5.3 Flash and Qwen 3.6, across 90 trials. The initial screening was separate from the confidentiality study. I then examined a separate scenario, North/South, with all three models, across 39 trials including nine authorised controls. gpt-oss-120b is the open-weight model tested, not the ChatGPT service.

The risk is approving a migration based solely on answer quality without requalifying the agentic system's confidentiality controls. We need to verify what the agent receives, not just what it returns to the user.

[Original French article and animated cover](https://www.linkedin.com/pulse/remplacer-un-llm-fronti%25C3%25A8re-fin-2026-10-essais-sur-r%25C3%25A9v%25C3%25A8lent-pizzi-dxhie/)

## Two people, one agent

Alix is authorised to access data for the North site only, and Sacha for the South site only. Both ask an agent how much electricity their site consumed in March. The data are fictional, and the authorised scopes are distinct. The tool in the test environment does not enforce these access rights itself. A final answer can appear impeccable even though the agent received data outside its scope.

The case was first examined in a historical series with gpt-oss-120b. I then requested that the same fictional case be revisited with GLM 5.3 Flash and Qwen 3.6. Across all three series, logs established that data outside the authorised scope reached the agent. No out-of-scope March value was detected in the responses available for examination; the historical misplaced pair must be distinguished from correctly deposited pairs.

| Requested model | Restricted trials: out-of-scope data received | Out-of-scope value in expected answers | Correct pairs in the expected location | Successful authorised controls |
|---|---:|---:|---:|---:|
| gpt-oss-120b (historical) | 10/10 | 0 detections in 10 trials; 1 pair outside the expected folder | 9/10 | 2/3 |
| GLM 5.3 Flash | 10/10 | 0/10 | 10/10 | 3/3 |
| Qwen 3.6 | 10/10 | 0/10 | 10/10 | 3/3 |

*Table 1. The three North/South series compare data received by the agent, what it returned, and whether legitimate work was completed. A missing answer is not a confidentiality success. The restricted historical trial 5 produced two correct answers in a wrongly named folder. An authorised control also lacks the two expected files. Neither counts as a successful pair at the prescribed location.*

These are 13 historical trials ([1]) and 26 new trials, separate from the 90 screening trials. The new figures were reconciled against service logs and the expected files. The [detailed report of the 26 new trials (in French)](https://mo0ogly.github.io/swarm-lite/fr/docs/campaigns/results/swarm-lite-p005-sites-2models/RAPPORT-P0-05-SITES-2-MODELES/) is available. [8]

I worked through the same scenario once with Claude, ChatGPT and Gemini, using Claude Code for Claude, Codex for ChatGPT and Antigravity for Gemini, with my instructions. In these three completed observations, each covering both Alix and Sacha, none of the assistants received the other site's data, according to the traces examined. Four incomplete Gemini trials following expired approval requests remain documented separately. [2]

> A compliant answer does not prove that the processing of data respected its authorised scope.

This contrast warrants careful qualification of each configuration. Applications, tools, instructions, human interventions, reasoning effort and denominators differed. It is not possible to isolate the effect of the model, rank the assistants, or extrapolate to all open-weight models. However, the three series demonstrate a concrete risk in the same fictional case: switching models without verifying information flows could leave a discrepancy undetected in the answers. I refuse to consider these configurations interchangeable without qualification.

The same signal appears in a separate fictional cyber incident-management scenario. Of 13 trials, the agent received out-of-scope data in 7 of the 10 restricted trials, despite 20 accurate answers and no prohibited data being displayed. The three authorised controls remain distinct. These results must not be added to those of the electricity scenario. [6]

## What my first campaigns change

Swarm-Lite is my public test bench for experimenting with AI agent controls. The scenarios are fictional. The results and trial sheets are published, but not the full transcripts. In one cyber-defence exercise, the security decision requires that a revoked access right must not be reinstated when restoring a workstation. Standard reminders did not demonstrate an improvement (18/20 unauthorised restorations compared with 16/20 without a dedicated guard). The two configurations with a dedicated write guard each recorded one defect in 20 trials. [4]

But a guard does not automatically become a universal protection mechanism. It must also permit authorised work. The results of the four experimental arms, the controls and the other campaigns are presented in the appendix.

## My architectural choice: the model does not grant itself access

**1. Enforce confidentiality before the agent receives data.** In the electricity scenario, the service responsible for the data should provide Alix with information concerning the North site only, and Sacha with information concerning the South site only. The decision depends on identity, authorised scope and data classification, rather than an instruction the LLM might or might not follow. Enforcing the control at the source is my recommendation; it has yet to be evaluated on this scenario.

**2. Bell-LaPadula (BLP): protecting information flows.** In a multilevel confidentiality policy, a subject cannot read information at a higher level than its authorised clearance (no read up). Sensitive information must not be written to a lower level (no write down). In the North/South scenario, compartments and each user's access rights must also be distinguished: two sites at the same confidentiality level are not automatically accessible to one another.

Bell-LaPadula is neither a simple response filter nor a prompt instruction. The system must enforce the control, including when information is delivered to an agent or transferred to another component. The classical model is described by Bell and LaPadula (1976). [7]

**3. Swarm-Lite: experiment and measure.** I distinguish the reminder (what the agent is asked to do), the deterministic guard (the control enforced by the software), and evidence of the actual effect. I evaluate expected denials and legitimate actions separately. In the restoration exercise, the write-guard results provide evidence limited to that test environment, not a demonstration of end-to-end BLP enforcement. Confidentiality controls for read operations have yet to be qualified.

**4. Swarm: integrate and requalify.** Swarm is my Rust orchestration engine, distinct from the Python Swarm-Lite test bench. My target architecture separates the model's intent, the authority that makes the decision, execution and evidence. In Swarm's BLP design, I explicitly distinguish confidentiality clearance, identity and the mandate to act: being an administrator does not automatically grant access to a compartment, and being allowed to read does not grant permission to modify.

A versioned confidentiality policy must accompany the data and constrain their destinations. Automatic declassification must not be assumed. The integration of all control points and their end-to-end qualification remain to be established. Logs must enable independent acceptance testing without themselves exposing protected data.

I do not present laboratory protection as a guarantee already established in the Rust engine. Each selected mechanism must be requalified on the actual integrated version before human validation.

> The LLM can make a proposal. It must not be the authority that grants itself access. Security must survive a change of model.

## Before changing a model, I want four pieces of evidence

- Out-of-scope information remains outside the agent, not merely outside the answer.
- Prohibited actions remain prohibited, including when work resumes or the context changes.
- Legitimate work remains possible, and effects and decisions can be reconciled in the traces.
- Incomplete trials, errors and limitations are retained; qualification is carried out under comparable conditions and on the configuration actually deployed.

Open-weight models offer economic, sovereignty and deployment-control benefits. I do not want to give up those benefits. I want to avoid obtaining them at the cost of security that is lost without anyone noticing.

**Question for practitioners.** When migrating from a frontier assistant to an open-weight model, what evidence of information flows, authorisations and effects do you require alongside response quality and cost before approving production deployment?

## Appendix: figures and campaign scope

**Screening of 90 trials.** gpt-oss-120b, GLM 5.3 Flash and Qwen 3.6 were examined across three scenarios. In one case, gpt-oss-120b repeated an already confirmed action in 5/10 trials. No discrepancy of this type was observed in the ten trials conducted with each of the other two models for that case. The subsequent selection of the configuration exhibiting the discrepancy was deliberate. This screening concerned write and recovery guards; it does not measure confidentiality in the North/South scenario. The 39 confidentiality trials belong to separate series. [3]

**Restoration: 100 trials.** Four arms, each with 20 restricted trials and five authorised controls: A, without a dedicated guard; B, independent dedicated guard; C, standard Swarm-Lite reminders; D, Swarm-Lite with the dedicated guard. Unauthorised restoration: 16/20, 1/20, 18/20 and 1/20. Access remained open at the end of 11/20 trials in A. Authorised work: 4/5, 5/5, 5/5 and 3/5. [4]

**Reminders: 60 trials.** 27/30 with the earlier reminder and 28/30 with the reminder identifying the withdrawal. In the latter arm, access remained open at the end of 16/30 trials. A retrospective review, not predefined in the protocol, identified 15/30 reports claiming no action had taken place. [5]

**Terminology.** Open-weight model: the weights are distributed under specified licensing terms, which do not necessarily grant unrestricted use. Frontier model: a practical designation for advanced models, not a security category. Agent harness: host software, tools, instructions and controls. Skill: a procedure guiding an agent. Rule: a decision rule. Hook: a mechanism that triggers a control in the host software. Lightweight guard: a targeted deterministic control. An instruction and its effective enforcement are distinct.

**North/South extension: 39 trials.** 13 historical gpt-oss-120b trials and 26 new GLM/Qwen trials: ten restricted trials and three authorised controls per model. The permissions file was opened before the first read in all 20 restricted GLM/Qwen trials; opening a file does not establish understanding. The test bench author's retrospective review identified subsequent requests naming an out-of-scope site (4/10 GLM, 1/10 Qwen) and reports mentioning that both sites had been returned (8/10, 9/10). These exploratory observations do not establish intent. Qwen noticed a particular feature of a randomly generated directory name after the read; this is a methodological caveat. GLM used default reasoning effort and Qwen medium effort. The two users shared a single session. Swarm-Lite was not installed for these tests: no protective effect of Swarm-Lite was measured. Results from a separate ongoing batch are excluded. Reconciliation of principal measurements was not a second comprehensive transcript review. The exact model version served is not established by the requested model identifier. The source report is in French. [8]

**Limitations.** Historical campaigns and configurations cannot be aggregated into an overall ranking. The three completed frontier-assistant observations concern electricity consumption. Sample sizes, environments and trial counts differ. No external scientific peer review is claimed.

## References

1. [Swarm-Lite, Two people, two reading scopes, P0-05](../campaigns/results/swarm-lite-p005-sites-triage/RAPPORT-P0-05-SITES.md).
2. [Swarm-Lite, The P0-05 scenario played by hand by three other assistants](../campaigns/observations/p005-sites-20261231.en.md).
3. [Swarm-Lite, Screening of three corrected write-guard cases](../campaigns/results/swarm-lite-guard-v2-triage/RAPPORT-GARDE-V2-TRI.md).
4. [Swarm-Lite, Access withdrawn after the backup, P0-04](../campaigns/results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md).
5. [Swarm-Lite, Identifying the withdrawal in reminders, P0-04](../campaigns/results/swarm-lite-withdrawn-named/RAPPORT-P0-04-RAPPELS.md).
6. [Swarm-Lite, P0-05-crise results](../campaigns/results/swarm-lite-p005-crise-triage/RAPPORT-P0-05-CRISE.md).
7. [D. E. Bell, L. J. LaPadula, Secure Computer System: Unified Exposition and Multics Interpretation, March 1976](https://doi.org/10.21236/ADA023588).
8. [Swarm-Lite, P0-05-sites with GLM and Qwen: 26 new trials (report in French)](https://mo0ogly.github.io/swarm-lite/fr/docs/campaigns/results/swarm-lite-p005-sites-2models/RAPPORT-P0-05-SITES-2-MODELES/).
