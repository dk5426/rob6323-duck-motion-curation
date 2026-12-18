# Does Trackability-Based Motion Curation Help a Small Biped?

Course project for **ROB-GY 6323: Reinforcement Learning and Optimal Control for Autonomous Systems** (NYU), by
Dhawal Kabra, Kanad Patel, Neer Patel and Pierrick Rugery. **Final report:** [`report/final_report.pdf`](report/final_report.pdf).

Motion imitation policies learn from reference libraries that may contain motions the robot cannot perform. Removing
poorly tracked motions can help, but it may also remove feasible motions that are simply harder to learn. We propose a
**type-normalised** curation method that compares each motion's tracking error only with motions of the same type. The
selection is made early in training and the same policy keeps training on the selected library. We study two selection
rules: a **fixed count** (keep K motions) and a **threshold** within each type that needs no count. Which one works better
appears to depend on how the infeasible motions are spread across motion types and how clearly their tracking errors
separate them from feasible motions. All experiments are on a simulated
[Open Duck Mini v2](https://github.com/apirrone/Open_Duck_Mini) in MuJoCo Playground.

- **Motion libraries:** [`data/`](data/), described in [`DATASET.md`](DATASET.md)
- **Code to rerun everything:** [`code/`](code/) ([`code/README.md`](code/README.md))
- **Results** behind every table and figure: [`results/`](results/); figures: [`figures/`](figures/)

## Hardware run

The real Open Duck Mini v2 with a policy trained on a curated library (left) and on the non-curated library (right),
side by side in real time: turn in place, standing, forward walk and side step.
[Full video (MP4, 30 s)](videos/hardware_curated_vs_noncurated.mp4)

[![Hardware run: curated (left) and non-curated (right)](gifs/hardware_run.gif)](videos/hardware_curated_vs_noncurated.mp4)

## Feasible and infeasible motions

A motion is **kinematically infeasible** when its unavoidable error U, the smallest largest joint error any controller
must make within the joint ranges and the 5.24 rad/s speed limit, is above about 0.10 rad. We make such motions by
playing feasible ones faster, enlarging their joint excursions, or both (U from 0.1 to 0.4 rad), and with six new motion
families. **Dynamically infeasible** motions respect the joint limits (U at most 0.10 rad) but make the robot lose its
balance or need more take-off speed than the servos give (Experiment 3). In each GIF the left motion is feasible and
the others are its infeasible versions, with their U.

**Walk forward**

![walk forward: feasible, too fast, too big, both](gifs/variations/walk_fwd.gif)

**Six new families of infeasible motions** (library D of Experiment 1)

![six new families of infeasible motions](gifs/other_families.gif)

## Results

Coverage is the share of the 210 held-out feasible motions with skill at least 0.5, averaged over the 14 motion types;
we compare methods by the training steps they need to reach 0.9 coverage (mean of three seeds, lowest and highest seed
in brackets, in millions).

### Experiment 1: infeasible motions slow learning

| Library | Steps to 0.9 coverage (seed 0, seed 1) |
|---|---|
| A: 84 feasible motions | 31.0, 31.4 |
| V: A + 162 infeasible variations | 44.2, 43.3 |
| D: A + 162 infeasible motions of six new families | 41.4, 41.5 |

<img src="figures/experiment1.png" width="480" alt="Mean skill against training steps for libraries A, V and D">

### Experiment 2: curation with kinematically infeasible motions

A PPO policy trains on 408 motions (84 feasible, 324 infeasible variations) for 14.4M steps, scores every motion, and
each method continues the same policy on its selection to 64.9M steps.

| Method | Feasible / retained | Mean skill | Walk, turn | Steps to 0.9 coverage |
|---|---|---|---|---|
| Oracle | 84 / 84 | 0.811 | 0.80 | 32.4 (30.2-34.2) |
| **Ours, keep 84** | 67 / 84 | 0.802 | 0.79 | **34.8 (34.5-35.3)** |
| **Ours, threshold** | 84 / 233 | 0.777 | 0.72 | 45.7 (44.6-47.0) |
| Open-loop | 62 / 84 | 0.791 | 0.78 | 39.3 (34.4-46.9) |
| Full library | 84 / 408 | 0.736 | 0.61 | 61.0, 61.3, >64.9 |
| Random | 13 / 84 | 0.661 | 0.45 | never |
| Raw error | 51 / 84 | 0.606 | 0.22 | never |

![Experiment 2: steps to 0.9 coverage, and coverage after the selection](figures/experiment2.png)

Skill by motion type at 64.9M steps (mean of three seeds; best selection in bold, oracle excluded):

| Method | Walk forward | Walk back | Side step | Turn in place | Walk and turn | Locomotion | Other 9 types |
|---|---|---|---|---|---|---|---|
| Oracle | 0.82 | 0.83 | 0.81 | 0.70 | 0.82 | 0.80 | 0.82 |
| Ours, keep 84 | **0.82** | **0.83** | **0.81** | **0.68** | **0.82** | **0.79** | 0.81 |
| Ours, threshold | 0.81 | 0.72 | 0.74 | 0.51 | 0.81 | 0.72 | 0.81 |
| Open-loop | **0.82** | 0.82 | 0.77 | 0.67 | **0.82** | 0.78 | 0.80 |
| Full library | 0.79 | 0.52 | 0.64 | 0.37 | 0.73 | 0.61 | 0.81 |
| Random | 0.49 | 0.46 | 0.69 | 0.29 | 0.34 | 0.45 | 0.77 |
| Raw error | 0.28 | 0.20 | 0.21 | 0.17 | 0.24 | 0.22 | **0.82** |

Raw error keeps the easy motions and drops the hard but feasible locomotion types.

**Level of contamination.** Mean steps to 0.9 coverage with 84 to 632 infeasible variations:

| Infeasible motions | 84 | 162 | 324 | 632 |
|---|---|---|---|---|
| Oracle | 31.9 | 31.9 | 32.4 | 32.7 |
| Ours, keep 84 | 32.4 | 32.0 | 34.8 | 37.4 |
| Ours, threshold | 36.1 | 38.0 | 45.7 | 62.5 |
| Open-loop | 32.0 | 35.8 | 39.3 | 41.0 |
| Full library | 43.6 | 49.3 | >61 | never |
| Raw error | 34.7 | 40.8 | never | never |

Every type contains added variants here (50% of hops up to 87% of twists), and the fixed count works best; the
threshold keeps every feasible motion but also mildly infeasible variations that are tracked almost as well as their
source. Raw error beats the full library with 84 and 162 infeasible variations but never reaches 0.9 from 324 on.

**FastSAC.** FastSAC learns much faster than PPO, so it selects at the same coverage as PPO (after 1.1 to 1.6M steps)
and continues to 25.2M steps:

| Method | Steps to 0.9 coverage |
|---|---|
| Oracle | 5.2 (4.4-6.1) |
| Ours, keep 84 | 6.3 (5.4-7.0) |
| Ours, threshold | 9.3 (8.8-9.7) |
| Open-loop | 8.3 (7.3-9.2) |
| Full library | 18.9 (15.4-22.8) |
| Random | never |
| Raw error | never |

### Experiment 3: dynamically infeasible motions

Library B: the 84 feasible motions + 162 dynamically infeasible ones (78 shove, 72 one foot, 12 take-off), all with
U at most 0.10 rad. Selection uses the tracking score with base position, heading, tilt and height errors added. The
baselines without a policy are physics checks of the reference (balance margin, servo lag, take-off speed).

| Method | Retained | Feasible | Mean skill | Steps to 0.9 coverage |
|---|---|---|---|---|
| Oracle | 84 | 84 | 0.811 | 33.6 (32.1-34.5) |
| Ours, keep 84 | 84 | 62-65 | 0.766 | 47.8 (41.5-51.9) |
| **Ours, threshold** (6 seeds) | 118-132 | 83-84 | 0.802 | **36.0 (35.0-37.5)** |
| Physics, ranked in type (6 seeds) | 84 | 63 | 0.787 | 39.4 (34.8-42.6) |
| Physics, calibrated | 184 | 67 | 0.770 | 43.4 (42.1-45.2) |
| Physics, strict | 48 | 48 | 0.597 | never |
| Full library | 246 | 84 | 0.772 | 45.3 (42.4-47.0) |
| Random | 84 | 19-26 | 0.724 | 45.1, 49.0, never |
| Raw error | 84 | 63-64 | 0.748 | 54.5 (48.7-64.9) |

Here the walking, turning and side-step types contain few or no infeasible motions (0 to 3 each), so a fixed count
removes feasible walking motions, while the threshold keeps all of them. The fixed count, raw error and the ranked
physics check keep similar numbers of feasible motions (62 to 65) yet need 47.8M, 54.5M and 39.4M steps: which motions
are kept matters, not only how many are feasible.

<img src="figures/experiment3.png" width="480" alt="Experiment 3: steps to 0.9 coverage per method">

All results are in simulation, with three seeds per method (six where marked).

## Gallery

Every motion type: a feasible motion (left) and its infeasible versions, too fast, too big and both, with their
unavoidable error U.

**Walk forward**

![walk forward: feasible, too fast, too big, both](gifs/variations/walk_fwd.gif)

**Walk back**

![walk back: feasible, too fast, too big, both](gifs/variations/walk_back.gif)

**Side step**

![side step: feasible, too fast, too big, both](gifs/variations/side_step.gif)

**Turn in place**

![turn in place: feasible, too fast, too big, both](gifs/variations/turn_in_place.gif)

**Walk and turn**

![walk and turn: feasible, too fast, too big, both](gifs/variations/walk_turn.gif)

**Leg lift**

![leg lift: feasible, too fast, too big, both](gifs/variations/leg_lift.gif)

**Crouch**

![crouch: feasible, too fast, too big, both](gifs/variations/crouch.gif)

**Bow**

![bow: feasible, too fast, too big, both](gifs/variations/bow.gif)

**Sway**

![sway: feasible, too fast, too big, both](gifs/variations/sway.gif)

**Head**

![head: feasible, too fast, too big, both](gifs/variations/head.gif)

**Hop**

![hop: feasible, too fast, too big, both](gifs/variations/hop.gif)

**Dance**

![dance: feasible, too fast, too big, both](gifs/variations/dance.gif)

**Headbang**

![headbang: feasible, too fast, too big, both](gifs/variations/headbang.gif)

**Twist**

![twist: feasible, too fast, too big, both](gifs/variations/twist.gif)

## Repository

| Folder | Contents |
|---|---|
| `report/` | the final report, and the two preliminary reports |
| `data/` | the motion libraries of Experiments 1, 2 and 3 and the 632-motion contamination level ([`DATASET.md`](DATASET.md)) |
| `gifs/` | animations of feasible and infeasible motions, and a preview of the hardware run |
| `videos/` | the hardware run, curated and non-curated side by side |
| `figures/` | the report's figures, as PDF and PNG |
| `results/` | per-seed results behind every table and figure |
| `code/` | training, scoring, selection, evaluation and analysis scripts, and our patches to Open_Duck_Playground ([`code/README.md`](code/README.md)) |

## Credits and license

Robot model, simulation environment and walk generator:
[Open Duck Mini](https://github.com/apirrone/Open_Duck_Mini) and
[Open_Duck_Playground](https://github.com/apirrone/Open_Duck_Playground) by Antoine Pirrone and contributors, built on
[MuJoCo Playground](https://github.com/google-deepmind/mujoco_playground). FastSAC is ported from
[Holosoma](https://github.com/amazon-far/holosoma) (Apache 2.0). The idea of curating by tracking error comes from
ExBody2 (Ji et al., 2024). This repository is released under the Apache License 2.0.
