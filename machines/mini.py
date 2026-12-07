# machines/mini.py - the openBrushograph / mini_brushograph "doms" (ESP32 + FluidNC v4.1.1, ULN2003 + 28BYJ-48, half step).
# Use it: write "mini" into ko/STROJ (or set BRUSOGRAF_STROJ=mini). Everything not set here comes from settings.py.
# Read from the machine itself 2026-12-06 ($I, $CD over the network); ??? = still to measure on the machine.
FIRMWARE = "fluidnc"           # GRBL dialect: machine.py translates M400 -> G4 P0.01, M115 -> $I, G28 -> G0 to zero, drops M204/M206
MINI_HOST = _os.environ.get("MINI_HOST", "doms.local")   # the machine's Wi-Fi name (FluidNC hostname) or its IP address


def _doms_port(name=MINI_HOST, memo=BASE_DIR / "ko" / "doms_ip.txt"):
    """over Wi-Fi (FluidNC telnet). The phone hotspot has no .local names (2026-12-07): the last address found is kept in
    ko/doms_ip.txt and used when the name does not resolve. By USB it would be "COM?"."""
    import socket
    try:
        ip = socket.gethostbyname(name)
        memo.write_text(ip)
    except OSError:
        ip = memo.read_text().strip() if memo.is_file() else name
    return f"socket://{ip}:23"


SERIAL_PORT = _doms_port()
SERIAL_BAUD = 115200
Z_CONTROLLER_SHIFT_MM = 0.0    # (the big machine shifts Z for its controller; FluidNC takes Z as it is)

# travel ($CD: max_travel_mm 200 / 200 / 100, soft limits off - NOTHING stops it beyond this)
MACHINE_X_MIN = 0.0
MACHINE_Y_MIN = 0.0
MACHINE_X_MAX = 200.0
MACHINE_Y_MAX = 200.0

# speeds: FluidNC caps X/Y at 1000 mm/min, Z at 600, acceleration 40 / 30 mm/s2 (small steppers - slower than the big one)
FEED_TRAVEL = 1000
PAINT_FEED = 800
PLUNGE_FEED = 600

# NO END STOPS, NO PROBE: FluidNC's startup line (G10 P0 L20 X0 Y0 Z0) makes zero wherever the head stands at power-on.
# So: before switching it on, put the head on the marked spot (front left corner, brush UP). 'Home' (G28) = back to that zero.
# The camera calibration (dots) then finds where the strokes really land. Never send moves beyond MACHINE_*_MAX.
HOME = "manual"
# ??? still to measure there: the brush's touch height (no probe pin: by hand / a test line), the camera above it
# (lens, dots), the paint dishes (or one colour first: CUP_FILE = None), the rinse container (RINSE_FILE = None until then)

# BACKLASH (play in the small geared steppers): machine.py takes it up while sending (Dominik's Backlash_fix, for a stream).
# 0.5 / 1.6 are the defaults of Backlash_fix - measure them on doms (a test pattern of lines both ways) and correct here.
BACKLASH_X_MM = 0.5
BACKLASH_Y_MM = 1.6
BACKLASH_FEED = 200

# HOMING BY THE FRAME (user, 2026-12-06): 150 mm to -X -Y (the steppers slip at the ends), -10 mm in Z, zero there.
# Working area 150 x 150 mm, Z up to 20.
HOME = "stall"
HOME_STALL_XY_MM = 150
HOME_STALL_Z_MM = None      # (12-06 later) the brush is in: Z is NOT driven into a stop; Z 0 = the brush touching the paper, set by hand
MACHINE_X_MAX = 150.0
MACHINE_Y_MAX = 150.0
Z_MAX_WORK_MM = 20.0

# CAMERA: the brushograph's camera sees the mini on its table (2026-12-06), but higher than the big machine's paper and
# with another zero - its own calibration, never the big machine's calibration.npz
CALIBRATION_FILE = str(BASE_DIR / "calibration_mini.npz")

# Z (user, 2026-12-06): Z 0 = the brush touching the paper; safe travel height 12 mm
HOME_LIFT_Z = 12.0
Z_SAFE_DIP = 12.0
TRAVEL_MM = 3.0

# WHERE THE HEAD WAITS while the camera photographs (user: never on 0,0 over the paper). X 0, Y 150: the rail stands right
# of the paper, the head at the top - paper and palette free. (The big machine's SNAPSHOT_Y 453 would be far beyond travel.)
SNAPSHOT_X = 0.0
SNAPSHOT_Y = 150.0
PARK_X = 0.0
PARK_Y = 150.0
# the big machine's cups and rinse container are NOT this machine's: off until the mini's own are measured
CUP_FILE = None
RINSE_FILE = None
DIP_X = 0.0                  # ??? the mini's paint cups (palette left of the rail): to measure
DIP_Y = 0.0

# THE MINI'S OWN DATA FILES (never the big machine's): its probe result, its paper
PROBE_FILE = "probe_result_mini.json"
PAPER_FILE = str(BASE_DIR / "paper_mini.json")
# the black cup (bottom of the palette left of the rail): where the machine stands so that the TIP is over it
# (found by the camera 2026-12-06, the head photographed over it - about 5 mm off at most; the probe corrects the rest)
DIP_X = 141.4
DIP_Y = 10.0

# a small sheet: a smaller signature
SIGN_WIDTH_MM = 20.0
SIGN_YEAR_MM = 4.0

# PROBE on the small sheet (2026-12-06): the rail stands over one edge while the camera looks -> two lines, on the free edges
PROBE_COUNT = 2
PROBE_PAIR = ("top", "bottom")
