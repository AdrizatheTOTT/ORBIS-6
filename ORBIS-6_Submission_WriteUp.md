# ORBIS-6: Disc-Shaped Compact AUV

*AUV-IITB CAD Design Challenge 2026, Round 1 write-up*

## Write-up

ORBIS-6 is a compact, disc-shaped AUV (490 × 490 × 292 mm) designed for gate passing and target observation. Its lens-shaped foam-core, glass-fibre body gives buoyancy, strength and equally low drag in every horizontal direction, so it can slide sideways to line up on a gate, and it is built from three identical 120° sectors. Six T200 thrusters give fully decoupled 6-DOF control: three vertical thrusters for heave, roll and pitch, three tangential thrusters for surge, sway and yaw. A sealed aluminium battery can hangs below a clear acrylic electronics can, both with double O-ring seals for 10 m. A pan-tilt camera in a dome port watches targets in any direction. Estimated mass is 16.1 kg with +0.67 kg net buoyancy, and the CG sits 11 mm below the CB, so it rights itself. A SimScale CFD run gives 8.5 N of drag at a 1.5 m/s cruise. Full figures are in the technical appendix.

## Technical appendix

Supporting figures for the bonus criteria. Origin is the centre of the disc mid-plane, +y points forward and +z up.

### Key specifications

| Parameter | Value | Target |
| --- | --- | --- |
| Envelope (L × W × H) | 490 × 490 × 292 mm | ≤ 500 × 500 × 300 mm |
| Depth rating | 10 m (≈ 1 bar) | 10 m |
| Degrees of freedom | 6, fully decoupled | 6 |
| Thrusters | 6 × Blue Robotics T200 | — |
| Total mass | 16.1 kg | 15–20 kg |
| Net buoyancy | +0.67 kg in fresh water | ≥ +0.5 kg |
| Cruise speed | ≈ 1.5 m/s (CFD) | 1–2 m/s |
| Battery | 4S6P 21700 Li-ion, ≈ 30 Ah, 1.5–2 h | — |

### Mass breakdown

| Component | Material or source | Mass (kg) |
| --- | --- | --- |
| Disc, 3 sectors: foam core 0.96 + skin 2.50 | PVC foam, 1.5 mm glass fibre | 3.47 |
| 6 × T200 thrusters | Bought | 2.06 |
| Electronics enclosure: flange, tube, top cap | Aluminium, acrylic | 2.16 |
| Battery pack, 4S6P | 21700 Li-ion | 1.70 |
| Battery enclosure: cup, cap | Aluminium | 1.60 |
| Electronics stack | Bought | 1.30 |
| Cables, penetrators, fasteners | Mixed | 1.20 |
| Neck and dome port | Aluminium, acrylic | 0.60 |
| Trim plate | Stainless steel | 0.60 |
| Hub frame | Aluminium | 0.54 |
| Cameras: pan-tilt + down camera pod | Bought, aluminium, acrylic | 0.41 |
| Rim band | Glass fibre, LEDs, silicone | 0.24 |
| Gripper, 6 grilles, 3 skids | Servo, PETG, Delrin | 0.22 |
| **Total** |  | **16.10** |

### Buoyancy, CG and CB

| Quantity | Value |
| --- | --- |
| Displaced volume | 16.77 L |
| Net buoyancy | +0.67 kg fresh water, +1.09 kg seawater |
| Centre of gravity (x, y, z) | (−0.1, +1.0, −4.6) mm |
| Centre of buoyancy (x, y, z) | (−0.1, 0.0, +6.8) mm |
| CB above CG | 11.3 mm |

Mass and CG were calculated part by part from the CAD solids, using foam 100 kg/m³, glass fibre 1850, aluminium 2700, acrylic 1190, PETG 1270, Delrin 1410 and silicone 1100, with real masses for bought parts. Displaced volume and CB include the sealed air in the enclosures but not the flooded ducts and channels. CG and CB line up within 1 mm horizontally, so the vehicle floats level, and with the CB 11.3 mm above the CG it rights itself in roll and pitch. A 0.6 kg trim plate under the battery sets both values and can be adjusted after weighing.

### Speed: CFD analysis

- **Setup:** SimScale, steady incompressible RANS, k-ω SST, water at 1.5 m/s (Re ≈ 7.9 × 10⁵), simplified outer shell in a 3 × 5.5 × 3 m domain. Converged over 1000 iterations, with drag varying less than 0.2% over the last 300.
- **Drag:** 8.53 N (6.79 N pressure, 1.74 N viscous). With frontal area 0.0869 m², Cd = 0.088.
- **Thrust:** the two forward-driving T200s give about 85 N, ten times the cruise drag.
- **Limit:** the flow creates a 10.7 N·m nose-up moment at 1.5 m/s, rising with v². Holding level needs about 42 N down on the front vertical thruster, near a T200's reverse limit, so practical cruise is 1.0–1.5 m/s.

CFD project: [public SimScale project](https://www.simscale.com/projects/azacfd/auv_orbishackathon_1769572035).
