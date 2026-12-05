# VARNHOLT Refinery Digital Twin — Control Loops

## Scope
The P&ID page now contains four interactive, training-grade PI controller faceplates. They are simplified qualitative demonstrations, not tuned plant controllers, not a validated process model, and not suitable for operational use or safety functions.

## Implemented faceplates

| Tag | Service | PV | SP | Output |
|---|---|---|---|---|
| FIC-1001 | CDU crude charge flow | Approximate flow (kg/h) | 50,000 kg/h | FV-1001 opening (%) |
| LIC-1001 | V-1001 receiver level | Level (%) | 50% | Approximate liquid draw (%) |
| PIC-1001 | V-1001 receiver pressure | Pressure (bar) | 1.8 bar | Approximate pressure-control demand (%) |
| TIC-1001 | F-1001 heater outlet temperature | Temperature (°C) | 360 °C | Approximate heater duty (%) |

## Operator interaction
- AUTO/MAN selection per loop.
- Adjustable setpoint (SP).
- Manual output slider (OUT); moving the slider selects MAN.
- Live process value (PV) and output readout.
- English and Arabic labels follow the existing language selection.

## Model limitations and engineering safeguards
- The control algorithm is a bounded PI-style teaching approximation. It is not a full industrial PID implementation with derivative, bumpless transfer, anti-reset windup tuning, output tracking, alarm deadbands, or validated dynamic process models.
- The existing plant solver is qualitative and uses assumed values. Controller parameters and setpoints are illustrative only.
- No loop is connected to a real PLC, DCS, SIS, field instrument, or plant network.
- Do not use these faceplates for real operating decisions, equipment protection, relief design, or safety instrumented functions.
- Before any engineering use, replace assumptions with approved P&IDs, instrument index, control narratives, equipment/vendor data, validated process calculations, and a formal verification/management-of-change process.

## Next engineering increments
1. Replace approximate PVs with explicit process state variables and material/energy balance terms.
2. Implement controller output tracking, anti-windup, bumpless AUTO/MAN transfer, output limits, and loop trend history.
3. Add ISA-5.1 instrument symbols and dashed signal paths on each P&ID sheet.
4. Link verified equipment tags to verified 3D mesh names only after inspecting the GLB node inventory.
