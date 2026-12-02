# Motion libraries

Every motion is a reference for the Open Duck Mini v2 at 50 Hz, at most 4 s long. We made all of them ourselves, with a
gait generator, inverse kinematics on the robot model and keyframes, rather than retargeting human recordings, so that
curation can be studied without retargeting errors.

## Feasible and infeasible

The **unavoidable error** U of a motion is the smallest largest joint error that any controller must make while
respecting the joint ranges and the maximum joint speed of 5.24 rad/s:

U = max over joints j of max { max_t dist(q_j(t), [l_j, u_j]) , max_{s<t} ( |q_j(t) - q_j(s)| - v_max (t - s) ) / 2 }

A motion is infeasible when U is above about 0.10 rad. U covers the joint range and speed only; balance, contact and
strength are not in it. The manifest stores it for every motion (`u`, with its two parts `u_range` and `u_speed`).

Infeasible motions are made in two ways:

- **Variations (V)** of the feasible training motions: played faster (`fast`), with their joint excursions from the home
  pose enlarged (`big`), or both (`both`), each adjusted to a target U (`level`) between 0.1 and 0.4 rad.
- **New families (D)** not in the feasible set, made in joint space with the support sole held flat on the floor and
  raised in frequency and/or size in the same three ways: deep squat, lunge, high knee, straddle, knees in and out, toe
  rock.

The 15 GIFs in [`gifs/`](gifs/) show them: each motion type with a feasible motion next to its three infeasible
versions, and one GIF with the six new families. They are kinematic replays of the references, not simulations.

## The 14 motion types

walk forward, walk back, side step, turn in place, walk and turn (gait generator); leg lift, crouch, bow, sway, head,
hop, dance, headbang, twist (inverse kinematics and keyframes).

## Libraries

| Folder | Used in | Training lists | Motions in the file |
|---|---|---|---|
| [`data/experiment1`](data/experiment1) | Experiment 1 | **A**: 84 feasible (6 per type); **V**: A + 162 variations; **D**: A + 162 new-family motions; 3 levels of U (0.1, 0.2, 0.4) | 618 |
| [`data/experiment2`](data/experiment2) | Experiment 2, ratio study (84, 162, 324) | **V**: A + 324 variations at 6 levels (0.1, 0.15, 0.2, 0.25, 0.3, 0.4) | 1,266 |
| [`data/ratio_632`](data/ratio_632) | ratio study (632) | **V**: A + 632 variations at the same 6 levels | 2,222 |

All three libraries share the same 84 feasible training motions (`A.json`) and the same **210 evaluation motions**
(`eval.json`: 42 `val` + 168 `test`, 15 per type, all feasible), which are never trained on. Some evaluation motions are
close to training motions. `D.json` in `experiment2` and `ratio_632` lists larger new-family libraries that the report
does not use.

## Files

Each library folder holds:

- `library.npz`: arrays padded to 200 frames; motion `m` is `arrays[key][m["index"], :m["length"]]`.

  | key | per frame | meaning |
  |---|---|---|
  | `q`, `qd` | 14 | joint positions (rad) and velocities, in the order of `manifest["joints"]` |
  | `base_pos`, `base_quat` | 3, 4 | base position (m) and orientation (w, x, y, z), world frame |
  | `lin_vel`, `ang_vel` | 3, 3 | base linear and angular velocity, base frame |
  | `contacts` | 2 | left and right foot in contact (0/1) |
  | `keypts` | 5 x 3 | left foot, right foot, left knee, right knee and head positions, base frame |

- `manifest.json`: per motion `id`, `category` (type), `split` (`train`, `val`, `test`), `generator` (`gait`, `ik`,
  `keyframed`, `versions` for variations, `different` for new families), `length`, `index`, `u`, `u_range`, `u_speed`;
  for infeasible motions also `kind`, `level` and `derived_from` (the feasible motion a variation was made from).
- `A.json`, `V.json`, `D.json`: the training lists; `eval.json`: the evaluation list; `groups.json`: the motions of each
  group (`good`, and each source, kind and level of the infeasible ones, e.g. `versions_fast_0.1`).

[`load_clips.py`](load_clips.py) loads a library (`python load_clips.py data/experiment2` for a summary,
`python load_clips.py data/experiment2 <id>` for one motion).
