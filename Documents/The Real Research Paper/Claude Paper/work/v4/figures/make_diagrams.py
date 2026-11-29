"""The block diagrams and flowcharts of version 4 of the paper.

Run:  python make_diagrams.py            (all figures)
      python make_diagrams.py ipo block  (only the named ones)

Each function draws one figure and saves <name>.png and <name>.svg in the folder "out" beside this file.
To change a word in a box, change it here and run the script again, or open the SVG in a drawing program.
"""
import sys
from pathlib import Path

from diagram_tools import Diagram

OUT = Path(__file__).resolve().parent / "out"


def ipo():
    d = Diagram(6.0, 3.72, font_size=8.4)
    top, height, width, gap = 0.06, 2.84, 1.80, 0.27
    x1 = 0.03
    x2 = x1 + width + gap
    x3 = x2 + width + gap
    size = 7.7
    left = d.titled_box(x1, top, width, height, "INPUT", "")
    d.lines(x1 + 0.09, top + 0.43, [
        "#Problem",
        "• Bridges in Region 2 are",
        "   checked by visual inspection",
        "• Monitoring equipment is costly",
        "• Buntun Bridge has no baseline",
        "",
        "#Knowledge",
        "• Natural frequency of bridges",
        "• Sampling and the FFT",
        "",
        "#Resources",
        "• MEMS accelerometers,",
        "   converters, microcontroller",
        "• Design and programming",
        "   software; teacher AI model",
        "• Buntun Bridge as test site",
    ], size=size)
    middle = d.titled_box(x2, top, width, height, "PROCESS", "")
    d.lines(x2 + 0.09, top + 0.43, [
        "1. Design the circuit, the",
        "    board and the enclosure",
        "2. Write the firmware:",
        "    sampling, FFT, storage",
        "3. Build the mobile app:",
        "    3D bridge view, records",
        "4. Train the AI assistant by",
        "    knowledge distillation",
        "5. Bench test: accuracy",
        "    and repeatability",
        "6. Field sessions on",
        "    Buntun Bridge",
        "7. Analyze the results with",
        "    descriptive statistics",
    ], size=size, step=0.166)
    right = d.titled_box(x3, top, width, height, "OUTPUT", "")
    d.lines(x3 + 0.09, top + 0.43, [
        "• Localized real-time",
        "   frequency monitoring",
        "   device",
        "",
        "• Mobile application with",
        "   3D visualization and",
        "   an AI assistant",
        "",
        "• Baseline frequencies of",
        "   Buntun Bridge",
        "",
        "• Measured performance:",
        "   accuracy, repeatability",
        "   and cost",
    ], size=size, step=0.166)
    d.arrow([(x1 + width, top + height / 2), (x2, top + height / 2)])
    d.arrow([(x2 + width, top + height / 2), (x3, top + height / 2)])
    y_back = top + height + 0.40
    feedback = d.box(x2 - 0.22, y_back - 0.17, width + 0.44, 0.34, "EVALUATION AND REFINEMENT", size=7.8, bold=True, fill="#d9d9d9")
    d.line([(right.cx, top + height), (right.cx, y_back)])
    d.arrow([(right.cx, y_back), (feedback.x + feedback.w, y_back)])
    d.line([(feedback.x, y_back), (left.cx, y_back)])
    d.arrow([(left.cx, y_back), (left.cx, top + height)])
    d.arrow([(middle.cx, y_back - 0.17), (middle.cx, top + height)])
    return d.save(OUT, "fig_ipo")


def phases():
    d = Diagram(6.0, 5.02, font_size=8.4)
    names = [
        ("1. ANALYSIS", "Study the problem and the related literature.\nSet what the system must do."),
        ("2. DESIGN", "Circuit, circuit board and enclosure (CAD); firmware,\nmobile application and AI assistant; design simulation."),
        ("3. DEVELOPMENT", "Build the prototype and the final board; program the\ndevice; build the application; train the AI assistant."),
        ("4. TESTING", "Bench test with a known vibration frequency;\nfunction tests of the application and the assistant."),
        ("5. FIELD USE", "Measurement sessions on Buntun Bridge under\nlight, moderate and heavy traffic."),
        ("6. EVALUATION", "Accuracy, repeatability and cost of the system;\nbaseline frequencies of the bridge."),
    ]
    box_w, box_h, gap = 1.45, 0.58, 0.26
    x0, y0 = 0.44, 0.08
    shapes = []
    for index, (name, body) in enumerate(names):
        y = y0 + index * (box_h + gap)
        shape = d.box(x0, y, box_w, box_h, name, bold=True, fill="#e6e6e6")
        shapes.append(shape)
        d.box(x0 + box_w + 0.28, y, 3.80, box_h, "")
        d.text(x0 + box_w + 0.38, y + box_h / 2, body, size=8.0, align="left")
        d.line([(x0 + box_w, y + box_h / 2), (x0 + box_w + 0.28, y + box_h / 2)])
    for first, second in zip(shapes, shapes[1:]):
        d.connect(first, second, "down")
    # feedback from testing back to design
    test, design = shapes[3], shapes[1]
    x_loop = x0 - 0.16
    d.line([test.left, (x_loop, test.cy), (x_loop, design.cy)])
    d.arrow([(x_loop, design.cy), design.left])
    d.axes.text(x_loop - 0.03, (test.cy + design.cy) / 2, "revise when a test fails", rotation=90, ha="right", va="center", fontsize=7.4)
    return d.save(OUT, "fig_phases")


def block():
    d = Diagram(6.0, 5.14, font_size=8.0)
    bh = 0.56
    left_x, left_w = 0.04, 0.90          # column of the parts that stand outside the frames
    columns = [1.24, 2.44, 3.64, 4.84]    # the four columns inside the frames
    bw = 1.04

    # row 1: sensing chain, left to right
    y1 = 0.40
    bridge = d.box(left_x, y1, left_w, bh, "Bridge deck\nvibration\n(traffic)")
    sensors = d.box(columns[0], y1, bw, bh, "3 MEMS\naccelerometers\n(X, Y, Z each)")
    filters = d.box(columns[1], y1, bw, bh, "Low-pass\nfilters\n(about 50 Hz)")
    converters = d.box(columns[2], y1, bw, bh, "3 analog-to-\ndigital converters\n(24-bit)")
    d.connect(bridge, sensors, "right")
    d.connect(sensors, filters, "right")
    d.connect(filters, converters, "right")
    d.frame(1.16, 0.10, 3.60, 0.98, "Sensing part of the device")

    # rows 2 and 3: the program of the microcontroller, right to left and then left to right
    y2, y3 = 1.66, 2.72
    lowpass = d.box(columns[3], y2, bw, bh, "Digital\nlow-pass filter\n(keeps 0 to 20 Hz)")
    keep = d.box(columns[2], y2, bw, bh, "Keep 1 of every\n39 readings\n(100 per second)")
    window = d.box(columns[1], y2, bw, bh, "Cut into\n60-second\nwindows")
    fft = d.box(columns[0], y2, bw, bh, "Fast Fourier\nTransform\n(FFT)")
    peak = d.box(columns[0], y3, bw, bh, "Highest peak\nbetween 0.5\nand 20 Hz")
    median = d.box(columns[1], y3, bw, bh, "Median of\n10 windows =\nsession frequency")
    store = d.box(columns[2], y3, bw, bh, "Save record\nin flash\nmemory")
    wifi = d.box(columns[3], y3, bw, bh, "Wi-Fi\naccess point\n(no internet)")
    d.line([converters.right, (lowpass.cx, converters.cy)])
    d.arrow([(lowpass.cx, converters.cy), lowpass.top])
    d.connect(lowpass, keep, "left")
    d.connect(keep, window, "left")
    d.connect(window, fft, "left")
    d.connect(fft, peak, "down")
    d.connect(peak, median, "right")
    d.connect(median, store, "right")
    d.connect(store, wifi, "right")
    frame_left, frame_right = 1.16, 5.96
    d.frame(frame_left, 1.36, frame_right - frame_left, 2.06, "Microcontroller (ESP32-S3) and its program")

    # power and status lights, in the left column
    bank = d.box(left_x, 1.44, left_w, 0.50, "Power bank\n5 V through\nUSB-C")
    regulators = d.box(left_x, 2.16, left_w, 0.46, "Two 3.3 V\nregulators")
    lights = d.box(left_x, 2.88, left_w, 0.46, "Status\nlights")
    d.connect(bank, regulators, "down")
    d.arrow([regulators.right, (frame_left, regulators.cy)])
    d.arrow([(frame_left, lights.cy), lights.right])

    # the phone, right to left
    y4 = 4.04
    receive = d.box(columns[3], y4, bw, bh, "Starts a session;\nreceives each\nwindow result")
    twin = d.box(columns[2], y4, bw, bh, "3D bridge view:\nspan changes\ncolor")
    assistant = d.box(columns[1], y4, bw, bh, "AI assistant:\nguides and\nexplains")
    records = d.box(columns[0], y4, bw, bh, "Records,\nbaseline check,\nfile export")
    d.connect(receive, twin, "left")
    d.connect(twin, assistant, "left")
    d.connect(assistant, records, "left")
    d.frame(frame_left, 3.76, frame_right - frame_left, 0.98, "Mobile application on the phone (works offline)")
    d.arrow([wifi.bottom, receive.top], both=True)
    d.text(wifi.cx - 0.08, 3.59, "Wi-Fi link: commands to the device, results to the phone", size=7.2, align="right")

    d.text(3.0, 4.92, "Arrows show where the signal or the data goes. The two regulators supply every part of the device.",
           size=7.2, italic=True)
    return d.save(OUT, "fig_block")


def side_label(d, x, y, value, align="left"):
    """A small Yes/No label beside a flow line."""
    d.text(x, y, value, size=7.6, align=align)


def firmware():
    """The program of the device as a flowchart in two columns, joined by the connector A."""
    d = Diagram(6.0, 4.92, font_size=8.0)
    cx1, w1 = 1.62, 2.30
    cx2, w2 = 4.42, 2.30

    # left column: start-up and the pre-check
    start = d.terminator(cx1 - 0.65, 0.08, 1.30, 0.30, "Power on")
    setup = d.box(cx1 - w1 / 2, 0.58, w1, 0.44, "Set up the converters, the storage\nand the Wi-Fi access point")
    y_wait = 1.16
    asked = d.decision(cx1 - 1.0, 1.26, 2.0, 0.66, "Pre-check asked\nby the phone?")
    check = d.box(cx1 - w1 / 2, 2.14, w1, 0.44, "Pre-check: read the nine channels\nfor 10 seconds")
    passed = d.decision(cx1 - 1.0, 2.80, 2.0, 0.66, "Pre-check\npassed?")
    fault = d.box(cx1 - 0.85, 3.72, 1.70, 0.44, "Report the fault\nto the phone")
    out_a = d.connector(cx1 + 1.46, passed.cy, "A")
    d.connect(start, setup)
    d.connect(setup, asked)
    d.connect(asked, check)
    side_label(d, cx1 + 0.07, 2.03, "Yes")
    d.connect(check, passed)
    d.arrow([passed.right, out_a.left])
    d.text((passed.x + passed.w + out_a.x) / 2, passed.cy - 0.11, "Yes", size=7.6)
    d.connect(passed, fault)
    side_label(d, cx1 + 0.07, 3.59, "No")
    # no request yet: keep waiting
    x_inner = cx1 - 1.22
    d.line([asked.left, (x_inner, asked.cy), (x_inner, y_wait)])
    d.arrow([(x_inner, y_wait), (cx1, y_wait)])
    side_label(d, asked.x - 0.03, asked.cy - 0.11, "No", align="right")
    # pre-check failed: report, then wait again
    x_outer = cx1 - 1.44
    d.line([fault.left, (x_outer, fault.cy), (x_outer, y_wait), (x_inner, y_wait)])

    # right column: one session
    in_a = d.connector(cx2, 0.23, "A")
    command = d.data(cx2 - w2 / 2, 0.58, w2, 0.36, "Start command from the phone")
    y_loop = 1.08
    record = d.box(cx2 - w2 / 2, 1.20, w2, 0.44, "Record one 60-second window\n(filtered to 100 readings per second)")
    analyze = d.box(cx2 - w2 / 2, 1.82, w2, 0.56, "Each channel: remove the average,\nHann window, FFT, highest peak\nfrom 0.5 to 20 Hz")
    send = d.data(cx2 - w2 / 2, 2.56, w2, 0.36, "Send the window result to the phone")
    ten = d.decision(cx2 - 1.0, 3.10, 2.0, 0.62, "Ten windows\ndone?")
    finish = d.box(cx2 - w2 / 2, 3.92, w2, 0.44, "Session frequency = median of the\nten windows; save the record")
    end = d.terminator(cx2 - 0.65, 4.54, 1.30, 0.30, "Session ends")
    for first, second in [(in_a, command), (command, record), (record, analyze), (analyze, send), (send, ten), (ten, finish), (finish, end)]:
        d.connect(first, second)
    side_label(d, cx2 + 0.07, 3.81, "Yes")
    # fewer than ten windows: record the next one
    x_loop = cx2 + 1.36
    d.line([ten.right, (x_loop, ten.cy), (x_loop, y_loop)])
    d.arrow([(x_loop, y_loop), (cx2, y_loop)])
    side_label(d, ten.x + ten.w + 0.03, ten.cy - 0.11, "No")
    d.axes.text(x_loop + 0.05, (ten.cy + y_loop) / 2, "next window", rotation=90, ha="left", va="center", fontsize=7.4)
    return d.save(OUT, "fig_firmware")


def app_flow():
    d = Diagram(6.0, 3.30, font_size=8.0)
    bw, bh, gap = 1.02, 0.60, 0.17
    x0 = 0.11
    row1 = [
        "Pin the bridge\non the map\n(internet, once)",
        "Download the\nOpenStreetMap\ndata of the site",
        "Build the 3D\nmodel: bridge,\nriver, roads",
        "Keep it on the\nphone (offline\nfrom here on)",
        "Mark the\ndevice station\non a span",
    ]
    row2 = [
        "Join the Wi-Fi\nof the device",
        "Pre-check, then\nstart a 10-minute\nsession",
        "Span turns from\ngreen to amber\nand red while\nrecording",
        "Show the\nfrequency of\neach window",
        "Save; compare\nwith baseline;\nassistant\nexplains",
    ]
    y1, y2 = 0.38, 2.02
    shapes1 = [d.box(x0 + index * (bw + gap), y1, bw, bh, text) for index, text in enumerate(row1)]
    # the second row runs from right to left, so that the link from the first row is a short drop
    shapes2 = [d.box(x0 + (4 - index) * (bw + gap), y2, bw, bh + 0.14, text) for index, text in enumerate(row2)]
    for first, second in zip(shapes1, shapes1[1:]):
        d.connect(first, second, "right")
    for first, second in zip(shapes2, shapes2[1:]):
        d.connect(first, second, "left")
    d.arrow([shapes1[-1].bottom, shapes2[0].top])
    d.frame(0.03, 0.06, 5.94, 1.08, "A. Setting up a bridge (done once for each bridge)")
    d.frame(0.03, 1.70, 5.94, 1.22, "B. During a measurement session (no internet needed)")
    d.text(3.0, 3.10, "Row A runs from left to right; row B continues from right to left.", size=7.2, italic=True)
    return d.save(OUT, "fig_app_flow")


def distillation():
    d = Diagram(6.0, 2.80, font_size=8.0)
    bw, bh = 1.26, 0.60
    xs = [0.05, 1.59, 3.13, 4.67]
    y1 = 0.06
    tasks = d.box(xs[0], y1, bw, bh, "List of app\ncommands and\nproject notes")
    teacher = d.box(xs[1], y1, bw, bh, "TEACHER\nlarge AI model writes\nexample sentences", fill="#e6e6e6")
    examples = d.box(xs[2], y1, bw, bh, "Labeled examples\n(sentence and\nits command)")
    review = d.box(xs[3], y1, bw, bh, "Researcher\nchecks a sample\nby hand")
    d.connect(tasks, teacher, "right")
    d.connect(teacher, examples, "right")
    d.connect(examples, review, "right")

    y2 = 0.96
    split = d.box(xs[3], y2, bw, bh, "Split: 80% training,\n10% validation,\n10% test")
    student = d.box(xs[2], y2, bw, bh, "STUDENT\nsmall model learns\nfrom the examples", fill="#e6e6e6")
    test = d.box(xs[1], y2, bw, bh, "Test on phrases\nwritten by people")
    d.connect(review, split, "down")
    d.connect(split, student, "left")
    d.connect(student, test, "left")

    # third row: the decision under the test, "yes" to the left, "no" to the right and back up to the student
    y3, dh = 1.82, 0.90
    better = d.decision(xs[1] - 0.05, y3, bw + 0.10, dh, "Better than the\nrule-based\nassistant?")
    d.connect(test, better, "down")
    more = d.box(xs[2], y3 + (dh - bh) / 2, bw, bh, "Add or correct\nexamples;\ntrain again")
    d.arrow([better.right, more.left])
    d.text((better.x + better.w + more.x) / 2, better.cy - 0.12, "No", size=7.6)
    d.arrow([more.top, student.bottom])
    deploy_h = 0.78
    deploy = d.box(xs[0], y3 + (dh - deploy_h) / 2, bw, deploy_h,
                   "Put the student\nin the app (works\noffline); the rules\nstay as the fallback")
    d.arrow([better.left, deploy.right])
    d.text((deploy.x + deploy.w + better.x) / 2, better.cy - 0.12, "Yes", size=7.6)
    return d.save(OUT, "fig_distillation")

def bench():
    d = Diagram(6.0, 2.10, font_size=8.0)
    bw, bh, gap = 1.02, 0.72, 0.17
    x0, y = 0.11, 0.10
    labels = [
        "Function\ngenerator\n(sets the test\nfrequency)",
        "Amplifier",
        "Loudspeaker\nused as a\nshaker",
        "Monitoring\ndevice (fixed\non the shaker)",
        "Phone: shows\nthe measured\nfrequency",
    ]
    shapes = [d.box(x0 + index * (bw + gap), y, bw, bh, text) for index, text in enumerate(labels)]
    for first, second in zip(shapes, shapes[1:]):
        d.connect(first, second, "right")
    # second row: the oscilloscope confirms the frequency of the generator; that value is the reference
    scope = d.box(x0, 1.30, bw, 0.62, "Oscilloscope\n(confirms the\ntest frequency)")
    compare = d.box(2.02, 1.33, 1.96, 0.56, "Compare the two values:\npercent error", fill="#e6e6e6")
    d.arrow([shapes[0].bottom, scope.top])
    d.arrow([scope.right, compare.left])
    d.line([shapes[4].bottom, (shapes[4].cx, compare.cy)])
    d.arrow([(shapes[4].cx, compare.cy), compare.right])
    d.text((scope.x + scope.w + compare.x) / 2, 1.42, "reference\nfrequency", size=7.2)
    d.text(shapes[4].cx - 0.08, 1.14, "measured\nfrequency", size=7.2, align="right")
    return d.save(OUT, "fig_bench")

def gathering():
    """The data gathering procedure as a flowchart in two columns, joined by the connector A."""
    d = Diagram(6.0, 5.24, font_size=8.0)
    cx1, w1 = 1.50, 2.40
    cx2, w2 = 4.40, 2.30

    # left column: before the sessions
    start = d.terminator(cx1 - 0.60, 0.08, 1.20, 0.30, "Start")
    permit = d.box(cx1 - w1 / 2, 0.62, w1, 0.44, "Get the written permit\nof the DPWH office")
    pilot = d.box(cx1 - w1 / 2, 1.30, w1, 0.58, "Pilot visit: count the vehicles,\nchoose the station, set the limits\nof the traffic groups")
    mount = d.box(cx1 - w1 / 2, 2.12, w1, 0.58, "Fix the device at mid-span;\nnote where its X, Y and Z\narrows point")
    out_a = d.connector(cx1, 3.08, "A")
    for first, second in [(start, permit), (permit, pilot), (pilot, mount), (mount, out_a)]:
        d.connect(first, second)
    d.frame(cx1 - w1 / 2, 3.64, w1, 1.42, "Notes")
    d.lines(cx1 - w1 / 2 + 0.09, 3.94, [
        "A session is valid when the device",
        "reports ten valid windows.",
        "",
        "A session is light, moderate or",
        "heavy by its count of vehicles.",
        "",
        "The device is removed from the",
        "bridge after every visit.",
    ], size=7.4, step=0.145)

    # right column: the sessions
    in_a = d.connector(cx2, 0.23, "A")
    y_again = 0.50
    check = d.box(cx2 - w2 / 2, 0.62, w2, 0.36, "Run the 10-second pre-check")
    record = d.box(cx2 - w2 / 2, 1.16, w2, 0.44, "Record a 10-minute session;\ncount the vehicles that cross")
    valid = d.decision(cx2 - 1.05, 1.78, 2.10, 0.70, "Session valid?\n(10 good windows)")
    save = d.box(cx2 - w2 / 2, 2.68, w2, 0.44, "Save the record; fill in\nthe field data sheet")
    enough = d.decision(cx2 - 1.05, 3.30, 2.10, 0.74, "5 valid sessions in\neach traffic group?")
    stats = d.box(cx2 - w2 / 2, 4.24, w2, 0.44, "Compute the baseline of each axis: mean,\nstandard deviation, range and band", size=7.6)
    end = d.terminator(cx2 - 0.60, 4.86, 1.20, 0.30, "End")
    for first, second in [(in_a, check), (check, record), (record, valid), (valid, save), (save, enough), (enough, stats), (stats, end)]:
        d.connect(first, second)
    side_label(d, cx2 + 0.07, 2.57, "Yes")
    side_label(d, cx2 + 0.07, 4.13, "Yes")
    # a session that is not valid is repeated
    x_left = cx2 - 1.30
    d.line([valid.left, (x_left, valid.cy), (x_left, y_again)])
    d.arrow([(x_left, y_again), (cx2, y_again)])
    side_label(d, valid.x - 0.02, valid.cy + 0.11, "No", align="right")
    d.axes.text(x_left - 0.05, (valid.cy + y_again) / 2, "note the reason; repeat", rotation=90, ha="right", va="center", fontsize=7.2)
    # more sessions are needed
    x_right = cx2 + 1.36
    d.line([enough.right, (x_right, enough.cy), (x_right, y_again)])
    d.arrow([(x_right, y_again), (cx2, y_again)])
    side_label(d, enough.x + enough.w + 0.02, enough.cy + 0.11, "No")
    d.axes.text(x_right + 0.05, (enough.cy + y_again) / 2, "next session (another time or day)", rotation=90,
                ha="left", va="center", fontsize=7.2)
    return d.save(OUT, "fig_gathering")


def placement():
    d = Diagram(6.0, 3.10, font_size=8.0)
    # side view of one truss span
    x_left, x_right, y_deck = 0.80, 5.20, 1.62
    panels = 8
    step = (x_right - x_left) / panels
    heights = [0.0, 0.50, 0.74, 0.86, 0.90, 0.86, 0.74, 0.50, 0.0]
    top = [(x_left + index * step, y_deck - heights[index]) for index in range(panels + 1)]
    bottom = [(x_left + index * step, y_deck) for index in range(panels + 1)]
    d.line(bottom, width=1.6)
    d.line(top, width=1.1)
    for index in range(1, panels):
        d.line([bottom[index], top[index]], width=0.8)
    for index in range(1, panels - 1):
        if index < panels / 2:
            d.line([top[index], bottom[index + 1]], width=0.8)
        else:
            d.line([top[index + 1], bottom[index]], width=0.8)
    # piers and the river
    y_water = y_deck + 0.92
    for x in (x_left, x_right):
        d.box(x - 0.11, y_deck + 0.03, 0.22, 0.89, fill="#d9d9d9")
    d.line([(0.20, y_water), (5.80, y_water)], dashed=True, width=0.7)
    d.text(5.78, y_water + 0.11, "river", size=7.2, align="right", italic=True)
    d.text(x_left, y_water + 0.11, "pier", size=7.4)
    d.text(x_right, y_water + 0.11, "pier", size=7.4)
    # the device at mid-span
    mid = (x_left + x_right) / 2
    d.box(mid - 0.09, y_deck - 0.115, 0.18, 0.10, fill="black")
    d.arrow([(mid + 0.52, y_deck + 0.40), (mid + 0.10, y_deck + 0.02)])
    d.text(mid + 0.56, y_deck + 0.46, "monitoring device,\nfixed at mid-span", size=7.6, align="left")
    # the span length
    y_dim = 0.34
    d.arrow([(x_left, y_dim), (x_right, y_dim)], both=True)
    d.line([(x_left, y_dim - 0.08), (x_left, y_deck - 0.05)], dashed=True, width=0.5)
    d.line([(x_right, y_dim - 0.08), (x_right, y_deck - 0.05)], dashed=True, width=0.5)
    d.axes.text(mid, y_dim, "one span, about 73 m", ha="center", va="center", fontsize=7.8, zorder=8,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 2.0})
    # the three directions of measurement, drawn under the deck at the left
    ox, oy = 1.42, y_deck + 0.72
    d.arrow([(ox, oy), (ox, oy - 0.44)])
    d.arrow([(ox, oy), (ox + 0.46, oy)])
    d.text(ox + 0.06, oy - 0.42, "Z: up and down", size=7.4, align="left")
    d.text(ox + 0.52, oy, "X: along the bridge", size=7.4, align="left")
    d.text(ox + 0.06, oy - 0.21, "Y: across the deck (toward the reader)", size=7.0, align="left")
    d.text(3.0, 2.92, "Side view of one steel truss span, drawn to show the idea (not to scale; the truss is simplified).",
           size=7.2, italic=True)
    return d.save(OUT, "fig_placement")


FIGURES = {
    "ipo": ipo,
    "phases": phases,
    "block": block,
    "firmware": firmware,
    "app_flow": app_flow,
    "distillation": distillation,
    "bench": bench,
    "gathering": gathering,
    "placement": placement,
}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(FIGURES)
    for name in wanted:
        print(FIGURES[name]())
