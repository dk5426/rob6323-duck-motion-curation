# Does Trackability-Based Motion Curation Help a Small Biped?

Course project for **ROB-GY 6323: Reinforcement Learning and Optimal Control for Autonomous Systems** (NYU), by
Dhawal Kabra, Kanad Patel, Neer Patel and Pierrick Rugery.

Motion imitation policies learn from reference motion libraries that may contain motions exceeding the physical
capabilities of the robot. Removing poorly tracked motions can improve the training library, but it may also exclude
feasible motions that are simply harder to learn. We investigate the impact of infeasible motions on policy learning and
propose a **type-normalised** motion curation method that ranks motions based on their tracking errors relative to
others of the same type. Motion selection is performed early in training, and the same policy continues learning on the
selected library. All experiments are on a simulated [Open Duck Mini v2](https://github.com/apirrone/Open_Duck_Mini) in
MuJoCo Playground, trained with PPO.

- **Second preliminary report:** to be added; the preliminary report of 20 November is in [`report/`](report/)
- **Motion libraries:** [`data/`](data/), described in [`DATASET.md`](DATASET.md)
- **Code to rerun the experiments:** [`code/`](code/)
- **Results** behind the figures: [`results/`](results/); figures: [`figures/`](figures/)

## Feasible and infeasible motions

We call a motion infeasible when its **unavoidable error** U, the smallest largest joint error any controller must make
while respecting the joint ranges and the 5.24 rad/s joint speed limit, is above about 0.10 rad. We make infeasible
motions by playing feasible ones faster, enlarging their joint excursions from the home pose, or both, to target values
of U between 0.1 and 0.4 rad, and by adding six new motion families. In the GIFs of a motion type, the left motion is
feasible and the others are its infeasible versions; each tile gives its U. They are kinematic replays of the references
in real time.

**Walk forward**

![walk forward: feasible, too fast, too big, both](gifs/variations/walk_fwd.gif)

**Dance**

![dance: feasible, too fast, too big, both](gifs/variations/dance.gif)

**Six new families of infeasible motions** (library D of Experiment 1)

![six new families of infeasible motions](gifs/other_families.gif)

All 14 motion types are in the [gallery](#gallery) at the end.

## Results

### Experiment 1: infeasible motions slow learning

We train from scratch on three libraries: **A** (84 feasible motions, 14 types), **V** (A + 162 infeasible variations
of its motions) and **D** (A + 162 infeasible motions from six new families), with two seeds each, and evaluate on 210
held-out feasible motions. A motion is learned when its skill is at least 0.5, and coverage is the share of motions
learned, averaged over types.

| Library | Steps to 0.9 coverage (seed 0, seed 1) |
|---|---|
| A | 31.0M, 31.4M |
| V | 44.2M, 43.3M |
| D | 41.4M, 41.5M |

Infeasible motions increase the steps needed by about 32-43%, most of all on locomotion. Runs continued to 200M steps
end at similar skill, so in this setting they mainly cost learning efficiency.

<img src="figures/experiment1_infeasible_slow_learning.png" width="520" alt="Mean skill against training steps for libraries A, V and D">

### Experiment 2: curation

A policy trains on all 408 motions of an extended library V (84 feasible + 324 infeasible variations) for 14.4M steps,
scores every motion, and each method then keeps 84 motions and continues the same policy to 64.9M steps. Three seeds.

| Method | Feasible retained | Mean skill | Walk, turn | Steps to 0.9 coverage (M) |
|---|---|---|---|---|
| Oracle (known feasible motions) | 84 / 84 | 0.811 | 0.80 | 32.4 (30.2-34.2) |
| **Type-normalised (ours)** | 67 / 84 | 0.802 | 0.79 | **34.8 (34.5-35.3)** |
| Type-normalised, keep half | 83 / 204 | 0.778 | 0.73 | 44.0 (43.0-45.8) |
| Open-loop (scores without a learned policy) | 62 / 84 | 0.791 | 0.78 | 39.3 (34.4-46.9) |
| Full library | 84 / 408 | 0.736 | 0.61 | 61.0, 61.3, >64.9 |
| Random | 13 / 84 | 0.661 | 0.45 | never in 64.9 |
| Raw error | 51 / 84 | 0.606 | 0.22 | never in 64.9 |

Our method needs at least 42% fewer steps than training on the full library and comes close to the oracle, although it
keeps 14 to 19 infeasible motions. Raw-error selection removes most walking and side-step motions and is worse than
random selection in two of three seeds, despite keeping more feasible motions.

![Experiment 2: steps to learn 90% of the motions, and progress after the selection](figures/experiment2_steps_and_progress.png)

<img src="figures/experiment2_by_motion_type.png" width="520" alt="Skill by motion type: full library, raw error and ours">

### Ratio of feasible to infeasible motions

The same experiment with 84, 162, 324 and 632 infeasible variations added to the 84 feasible motions, three seeds each
(324 is Experiment 2). Mean steps to 0.9 coverage, in millions:

| Infeasible motions | 84 | 162 | 324 | 632 |
|---|---|---|---|---|
| Oracle | 31.9 | 31.9 | 32.4 | 32.7 |
| **Type-normalised (ours)** | **32.4** | **32.0** | **34.8** | **37.4** |
| Open-loop | 32.0 | 35.8 | 39.4 | 41.0 |
| Raw error | 34.7 | 40.8 | never (3 of 3) | never (3 of 3) |
| Full library | 43.6 | 49.3 | 61.0, 61.3, never | never (3 of 3) |

Training on the full library slows down as the share of infeasible motions grows. Raw-error selection works with few
infeasible motions and fails from 324 on, when it drops the walks. Our method stays within 5M steps of the oracle at
every ratio.

![Ratio study: steps to learn 90% of the motions, and final skill](figures/ratio_study.png)

These results are preliminary: three seeds per method, one library made by us, and simulation only. Next we will test
other learning algorithms and the real robot.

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
| `report/` | the preliminary report of 20 November; the second preliminary report will be added here |
| `data/` | the motion libraries of Experiment 1, Experiment 2 and the 632-motion ratio arm ([`DATASET.md`](DATASET.md)) |
| `gifs/` | animations of feasible and infeasible motions |
| `figures/` | the figures above, as PDF and PNG |
| `results/` | per-checkpoint skill, coverage and steps to 0.9 coverage behind every table and figure |
| `code/` | training, scoring, selection, evaluation and analysis scripts, and our patches to Open_Duck_Playground ([`code/README.md`](code/README.md)) |

## Credits and license

Robot model, simulation environment and walk generator:
[Open Duck Mini](https://github.com/apirrone/Open_Duck_Mini) and
[Open_Duck_Playground](https://github.com/apirrone/Open_Duck_Playground) by Antoine Pirrone and contributors, built on
[MuJoCo Playground](https://github.com/google-deepmind/mujoco_playground). The idea of curating by tracking error comes
from ExBody2 (Ji et al., 2024). This repository is released under the Apache License 2.0.
