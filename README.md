# 3D-printed 7-inch quadcopter chassis

Status: designed and simulated in December 2026. Not printed, assembled or flown yet.

![Final chassis](images/rev2_assembly.png)

A 184 g PETG frame for a 7-inch quadcopter, designed around parts I already had. My current quad has its battery zip-tied on and its motor wiring exposed. The new frame straps the battery to its own deck, runs the motor wires through hollow arms, and uses four identical arms, so one spare fits any corner.

## The problem

I wanted a tidier replacement for my current quad, built around larger 7-inch propellers, that my school's 3D printer could make. It needed to be as light as the strength targets allowed. The frame had to fit the parts listed below and hold up at full throttle.

## Progression

![Progression from the old quad to Revision 2](images/progression.png)

Start: my current quad. The battery is zip-tied on and the motor wires and connectors are exposed.

Revision 1: arms plug into sockets in a one-piece body. The first draft weighed 151 g and its arms failed at full throttle (safety factor 1.88 against a target of 4). Adding material brought the frame to 221 g. That got the arms past the target, but the body still failed at 0.88 because the load pulls the printed layers apart at the sockets.

Revision 2: the sockets are gone. Four identical arms meet in the middle and are bolted between two flat plates, so the load runs along the printed layers. The first draft was 215 g. I then decided a hard crash could break the frame if that made it lighter, which brought it to 184 g.

## Results

All of these are simulation estimates for printed PETG. The working is in [Chassis_Calculations.pdf](Chassis_Calculations.pdf).

| | Target | Revision 1 | Revision 2 |
|---|---|---|---|
| Printed frame | lighter | 221 g | 184 g |
| All-up, without wiring | | 751 g | 730 g |
| Arm safety factor, full throttle | 4 | 4.69 | 4.5 |
| Arm bend, full throttle | under 2 mm | 1.03 mm | 1.25 mm |
| Body safety factor, full throttle | 4 | 0.88 | 5.5 to 6.6 |
| Arm safety factor, light landing | 1.3 | not tested | 2.16 |
| Body safety factor, light landing | 1.3 | not tested | 1.44 to 2.33 |
| Drag at 20 m/s, no propellers | lower | 3.63 N | 3.35 N |

Full throttle is 15 N per arm held for 20 hours at 40 °C. The light landing is 100 N on one motor, roughly a 0.13 to 0.22 m drop onto one corner. Body results are ranges because the bolted joint was modeled two ways: joined only at the bolts, and fully bonded. The 0.88 for Revision 1 may read low, but rough scaling only raises it to about 1.6.

![Arm bending at full throttle, drawn 20 times larger](simulations/fea_arm_bending.gif)

![Stress in the whole frame at full throttle](simulations/fea_whole_frame.png)

## Airflow

![Airflow at 20 m/s](simulations/cfd_streamlines.png)

OpenFOAM simulations of steady forward flight put Revision 2's drag 9% below Revision 1's at 10 m/s and 8% below at 20 m/s. Three mesh sizes gave drag within 2% of each other. The arms cause about 60% of Revision 2's drag. The propeller blades and wires were left out, so the whole drone would have more drag than this.

## What's in this repo

- [Parts_Guide.pdf](Parts_Guide.pdf): what each part does and the assembly order
- [Chassis_Calculations.pdf](Chassis_Calculations.pdf): hand calculations
- [step](step): CAD for both revisions, plus a macro (not yet tested) that converts them to SolidWorks files
- [print_rev2](print_rev2): STL and 3MF files. Print 4 arms and 4 posts, 1 of everything else.
- [simulations](simulations): stress and airflow results
- [airflow_setup](airflow_setup): the OpenFOAM scripts, for reference. They need a mesh export of the model that isn't included.

## Known limits

- An arm should break at about 215 N and the center plates somewhere between 145 and 235 N, so I can't say which goes first in a crash.
- A poor print could break an arm at about 92 N.
- By hand calculation, the motors pass through the arm's vibration frequency (about 98 Hz) on the way to hover. That hasn't been tested.
- The solver doesn't cover vibration, impact, screws or motor heat.
- Stack height came from assumed sizes and needs measuring before the posts are printed.
- A safety review covered the 215 g version, not the final one.

## Key dimensions

- Motor spacing: 204 x 204 mm, 288 mm across the diagonal
- Arm: 21 mm deep at the root, 13.6 mm at the tip, 31.7 g each
- Material: PETG, no supports planned

## Parts it was designed around

- 4 EMAX ECO II 2807 1700KV motors
- 4 HQProp DP 7x4x3 propellers
- SoloGood F405 flight controller and 55 A 4-in-1 ESC stack
- Zeee 3S 3000 mAh LiPo
- Happymodel 2.4 GHz ExpressLRS receiver
- Seeed Studio XIAO ESP32C3

## Who did what

I picked the parts, chose to print the whole frame, and set the weight and crash-strength trade-off. The CAD model and simulations in this folder were made with Claude, an AI tool, working from my requirements.

Have someone qualified check the design before printing it to fly.
