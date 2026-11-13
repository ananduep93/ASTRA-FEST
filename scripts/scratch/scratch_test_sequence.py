import math

def sample_sequence(p):
    # Center of building
    cx, cy, cz = -150.0, 68.0, 250.0
    r = 54.0
    theta_0 = math.pi / 4.0 # 45 degrees

    if p <= 0.08:
        # Distant reveal
        t = p / 0.08
        pos = (0, 580 - t * 360, 1150 - t * 300)
        look = (0, 75 - t * 39, 0 + t * 520)
        state = "REVEAL"
        show_ui = False
    elif p <= 0.16:
        # Gateway approach
        t = (p - 0.08) / 0.08
        pos = (0, 220 - t * 165, 850 - t * 270)
        look = (0, 36, 520 - t * 70)
        state = "APPROACH"
        show_ui = False
    elif p <= 0.26:
        # Gateway tunnel flight
        t = (p - 0.16) / 0.10
        pos = (0, 34.5, 580 - t * 120)
        look = (0, 34.5, 380)
        state = "GATEWAY_TUNNEL"
        show_ui = False
    elif p <= 0.40:
        # Causeway travel
        t = (p - 0.26) / 0.14
        pos = (0, 34.5 + t * 21.5, 460 - t * 209)
        look = (0, 56, 200)
        state = "PATHWAY_TRAVEL"
        show_ui = False
    elif p <= 0.50:
        # Turn into South-West studio pathway (STEP A)
        t = (p - 0.40) / 0.10
        pos = (-t * 110, 56 + t * 9, 251 + t * 39)
        look = (-t * 150, 56 + t * 12, 200 + t * 50)
        state = "STEP_A_APPROACH"
        show_ui = False
    elif p <= 0.56:
        # Stop in front of building (STEP B)
        pos = (-110, 65, 290)
        look = (cx, cy, cz)
        state = "STEP_B_ARRIVED"
        show_ui = True
    elif p <= 0.65:
        # Elevated drone transition (STEP C)
        t = (p - 0.56) / 0.09
        pos = (-110, 65 + t * 27, 290)
        look = (cx, cy, cz)
        state = "STEP_C_ELEVATING"
        show_ui = True
    elif p <= 0.85:
        # Complete 360 orbit (STEP D)
        t = (p - 0.65) / 0.20
        theta = theta_0 + 2 * math.pi * t
        pos = (cx + r * math.sin(theta), 92, cz + r * math.cos(theta))
        look = (cx, cy, cz)
        state = "STEP_D_ORBITING_360"
        show_ui = True
    elif p <= 0.94:
        # Return to pathway (STEP E)
        t = (p - 0.85) / 0.09
        pos = (-110 + t * 25, 92 - t * 30, 290 - t * 15)
        look = (cx + t * 150, cy, cz - t * 50)
        state = "STEP_E_RETURNING"
        show_ui = False
    else:
        # Resume pathway (STEP F)
        pos = (-85, 62, 275)
        look = (0, 65, 200)
        state = "STEP_F_RESUMING"
        show_ui = False
    return state, show_ui, pos, look

print("Testing 20 sample points:")
for i in range(21):
    p = i / 20.0
    state, ui, pos, look = sample_sequence(p)
    print(f"p={p:.2f} | {state:20s} | UI={str(ui):5s} | Pos=({pos[0]:6.1f}, {pos[1]:5.1f}, {pos[2]:6.1f}) | Look=({look[0]:6.1f}, {look[1]:5.1f}, {look[2]:6.1f})")
