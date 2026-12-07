# Operation Pink Eye: Predictable single-proton trajectory tuning

**The Forge Research Council — Frank Cooper — 2026-12-07**

Preliminary computational research; independent review invited. Not peer reviewed.

## Abstract
Seven static current configurations in a 32-assembly magnetic array produced orderly changes in the radial trajectory of one 10 eV proton. Closest approach decreased by 47.080 mm (21.7%). First outer-turn timing agreed with an endpoint-linear interpolation benchmark within 0.100 ns. Five new configurations passed Boris refinement and independent DOP853 integration checks. These results establish sampled trajectory sensitivity, not arbitrary steering or plasma confinement.

## Model and method
The ideal magnetostatic model uses a truncated-icosahedral arrangement of 32 radial face-center assemblies at 0.5 m radius, each containing ten circular filament loops of diameter 0.18 m and axial spacing 0.03 m. Baseline current is 750 A per turn. Original model SHA-256: 64bc795ae103474a697c4d11f2f4a7ec2fe56069c108e4bd50f116f29b154e7a.
Proton mass 1.67262192369e-27 kg, charge 1.602176634e-19 C; initial position (0.3,0,0) m, velocity (0,43769.471452014666,0) m/s. Integrate Lorentz equation with static B and no electric field for 20 microseconds. Diagnostic sphere radius 0.5 m is not a physical wall.
I_i(lambda)=750+lambda*(I_i(C_upstream)-750) A/turn. Launch field preserved by design; worst reported residual 3.77e-18 T. Exact assembly ordering and current vectors are required for full replication; not included in this initial brief.

## RT05 results
Two archived endpoints and five newly integrated settings:

| lambda | min r mm | max r mm | first outer turn us | outer r mm | inner turn us |
|---:|---:|---:|---:|---:|---:|
|0|217.236110|356.987843|6.725371|356.749240|13.669724|
|0.10|211.548194|356.548180|6.719406|356.548179|13.804573|
|0.25|203.262090|356.247516|6.710473|356.247516|13.980545|
|0.50|190.434131|355.748780|6.695592|355.748780|14.204183|
|0.75|179.276293|355.252860|6.680666|355.252860|14.347173|
|0.90|173.542784|354.956601|6.671662|354.956601|14.399443|
|1|170.156010|354.759618|6.665631|354.759618|14.422196|

No crossing in 20 us for any of these seven cases. All have one outer and one inner radial turn. Baseline global maximum occurs at horizon, not first outer turn.

![Radius extrema versus lambda](../radius_extrema_vs_lambda.png)

*Figure 1. Original production plot of radial extrema versus current interpolation setting.*

![Actual 3D proton trajectories](../actual_3d_trajectories.png)

*Figure 2. Original production plot of the seven simulated trajectories.*

![Radial histories](../radius_history.png)

*Figure 3. Original production plot of radius versus time.*

## Prediction versus realized trajectory

![First outer turn versus lambda](../first_outer_turn_vs_lambda.png)

*Figure 4. First outer turning time versus current interpolation setting.*
Endpoint-linear interpolation was frozen before intermediate integrations. Maximum first outer-turn timing residual 0.100 ns; outer-turn radius residual 0.00565 mm. Intermediate closest approaches were 0.98–3.26 mm below the endpoint line. Leave-one-interior-point-out RMS minimum-radius error: 2.246 mm for endpoint line versus 0.218 mm for endpoint-anchored quadratic. This is interpolation, not extrapolation.

|lambda|fixed-state radial Lorentz impulse change (m/s)|realized change (m/s)|
|---:|---:|---:|
|0|0|0|
|0.10|-65.204|-19.612|
|0.25|-163.009|-45.592|
|0.50|-326.018|-79.719|
|0.75|-489.028|-102.393|
|0.90|-586.833|-110.519|
|1|-652.037|-113.664|

Common comparison window 6.144166–6.725371 us. Impulse here is integrated acceleration per unit mass. Realized endpoint change is about 17% of fixed-state estimate; changed particle states alter sampled force. Maximum upstream separation 2.124 mm. Largest force-budget closure residual 8.06e-5 m/s.

![Radial Lorentz impulse versus lambda](../radial_Lorentz_impulse_vs_lambda.png)

*Figure 5. Fixed-state and realized radial Lorentz impulse changes.*

## Earlier investigations and negative results
RT01: 500 A/turn crossed diagnostic sphere at 11.924419 us, max radius 776.219 mm; 750 A/turn did not cross, max 356.988 mm. Uniform launch-field controls both crossed (9.622347 and 10.526874 us). Radial acceleration equals (q/m) rhat dot (v cross B) + (v²-vr²)/r. Over 0.581205 us before baseline outer turn, Lorentz and geometric contributions integrated to -9.182 and +3.095 km/s. No accepted local adiabatic mirror event in these archives.
RT02: along realized orbit, differential accounting for second inward episode attributed about 52% of signed inward acceleration increase to field rotation, 27% velocity rotation and 21% field strengthening, with small opposing radial-unit-vector contribution. This is not independent causal isolation.
RT03: original direction designs changed sweep +5.053%/-5.107%, strength designs +7.994%/-7.911%. Upstream matching was imperfect; tighter direction designs failed target. Tighter strength designs changed target-window mean strength +4.89%/-4.80%.
RT04:

|case|min r mm|max r mm|first crossing us|
|---|---:|---:|---:|
|baseline|217.236|356.988|none|
|A|292.686|417.783|none|
|B|300|585.366|17.373797|
|C|300|519.360|19.158630|
|D|300|602.509|17.083061|
|C_upstream|170.156|354.760|none|
|D_upstream|266.026|424.564|none|

Original RT04 run stopped on memory allocation during A diagnostics after trajectory output; streamed recovery preserved evidence and completed validation.

## Numerical validation
Boris steps 250,125,62.5 ps; position and velocity convergence orders approximately 2. DOP853 independently integrated at 2 and 1 ns step caps. Worst new-case finest Boris versus DOP853 position discrepancy 3.93e-10 m on common 250 ps output grid; paired turn-time discrepancy 1.605e-14 s. Across seven selected Boris trajectories maximum relative kinetic-energy drift 1.01e-13; smallest archived filament drift-path bound 21.780 mm. Direct evaluation of 320 loops at 27 baseline positions agreed with production evaluator within 2.39e-17 T. This tests numerical consistency within the model, not experimental accuracy.
Predictions frozen 2026-12-07T18:10:14.814959Z. Production 18:26:26–19:24:16 UTC. Prediction SHA-256 82583717e6f2f64efd95af589ae662d0ab32506f2730cc2558c94b34ec0dd9ee; current table SHA-256 2c3d3d13436a930c46eda7cb9e780821e1b5e8b6eb9688c59e3fee4bd669d50c. These identify archived inputs, not downloadable files in this release.

## Limitations and invitation
Seven samples cannot certify continuous monotonicity. One initial state, one energy and one static current family cannot establish robustness, arbitrary 3D targeting, long-term retention, collective plasma confinement or hardware feasibility. Finite conductor dimensions, engineering tolerances and time-dependent fields are not modeled. Strength, direction, gradients and curvature remain coupled.
We welcome independent assessment of the force decomposition, relevant prior literature, alternative field evaluators, and tests across launch position, energy, pitch and gyrophase. The five original production plots are embedded above. Exact current-vector files, simulation source code and other full reproducibility artifacts are not yet included in this release. No claim of novelty or experimental validation is made.

Follow the physics.
