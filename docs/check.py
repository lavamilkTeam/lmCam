"""Cross-check revision 1226DEV1A exports without an EDA session.

The trace graph in the editor remains authoritative. These checks catch stale
or inconsistent delivery tables and unintentional pinout changes.
"""
from collections import Counter, defaultdict
import csv
from math import isfinite
from pathlib import Path
import re

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
GROUPS = {"原板": 76, "麦克风": 16, "无线": 6, "J2 扩展": 6, "UART 选装": 2}


DNP = {f"R{i}" for i in range(24, 31)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(name, size):
    with (DOCS / f"{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    require(len(rows) == size, f"{name}: expected {size} rows")
    require(all(None not in r and None not in r.values() for r in rows), f"{name}: broken row")
    return rows


def check_bom():
    parts = {r["位号"]: r for r in table("placement", 106)}
    require(Counter(p["装配组"] for p in parts.values()) == GROUPS, "assembly groups changed")
    bottom = {k for k, p in parts.items() if p["安装面"] == "BOTTOM"}
    require(bottom == {"U4", "C16", "C32", "C38", "C50", "R2", "R13", "R15",
                       "R24", "R25", "R26", "R27", "R28"}, "wrong mounting side")
    require(parts["Q1"]["立创编号"] == "C8545", "Q1: recheck G/S/D before substituting")
    require(parts["U9"]["立创编号"] == "C116985" and
            parts["U9"]["订货型号"] == "ME6210A30M3G",
            "U9: check 3.0 V variant and VSS/VOUT/VIN pin order")
    # D1 has pin 1 on ground. A unidirectional part could clamp the mic bias.
    require(parts["D1"]["立创编号"] == "C7472904", "D1: verify bidirectional TVS")
    # A steering array with a shared VBUS rail can feed D+ back to the detector.
    require(parts["D2"]["立创编号"] == "C3011193" and
            parts["D2"]["订货型号"] == "ESD5V5U5ULC",
            "D2: use independent clamps for D+, D- and VBUS")
    for k, p in parts.items():
        x, y = float(p["原点 X (mm)"]), float(p["原点 Y (mm)"])
        require(0 < x < 91.44 and 0 < y < 83.998, f"{k}: origin outside board")
        require(p["安装面"] in ("TOP", "BOTTOM"), f"{k}: unknown side")
        require(p["默认装配"] == ("DNP" if k in DNP else "装配"), f"{k}: population")
        if k[0] in "CR" and k[1:].isdigit():
            require(p["EDA 封装"] == k[0] + "0805", f"{k}: unexpected passive package")

    seen = set()
    codes = set()
    values = {}
    columns = {"麦克风": "麦克风选装", "无线": "无线选装",
               "J2 扩展": "J2 扩展选装", "UART 选装": "UART 默认不装"}
    for row in table("bom", 33):
        sku = row["立创编号"]
        refs = {k.strip() for k in row["全部位号"].split(",")}
        require(sku not in codes and re.fullmatch(r"C\d+", sku), f"invalid or duplicate {sku}")
        codes.add(sku)
        require(not seen & refs and len(refs) == int(row["全部位号数"]), f"{sku}: bad refs")
        seen |= refs
        for ref in refs:
            values[ref] = row["标称值"]
            for field in ["立创编号", "订货型号", "EDA 封装"]:
                require(parts[ref][field] == row[field], f"{ref}: inconsistent {field}")
        for group, column in columns.items():
            expected = {k for k in refs if parts[k]["装配组"] == group}
            require(expected == set(row[column].split()), f"{sku}: {column} differs")
        base = sum(parts[k]["装配组"] == "原板" for k in refs)
        require(int(row["基础版数量"]) == base, f"{sku}: base quantity")
        require(set(row["默认不装"].split()) == refs & DNP, f"{sku}: wrong DNP list")
        require(int(row["默认数量"]) == len(refs - DNP), f"{sku}: DNP quantity")
        stock = int(row["广东现货"]) + int(row["江苏现货"])
        require(stock >= len(refs) and row["查询时间 UTC+8"], f"{sku}: stock snapshot")
    require(seen == parts.keys(), "BOM differs from placements")
    for value, refs in [
        ("3.0V", "U9"), ("12MHz", "X1"), ("15pF", "C6 C7"), ("2.2uF", "C8 C9"),
        ("10kΩ", "R1 R2 R3 R4 R5 R6 R7 R12 R13 R14 R15 R32"), ("4.7kΩ", "R8 R9"),
        ("33kΩ", "R10"), ("82kΩ", "R11"), ("1kΩ", "R29 R30"), ("10nF", "C45 C46 C47 C49 C50 C51"),
        ("10uF", "C3 C5 C25 C36 C39 C41 C44 C48 C52 C53"), ("1uF", "C13 C28 C38 C40"),
        ("100nF", "C1 C2 C4 C10 C11 C12 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 "
                  "C24 C26 C27 C29 C30 C31 C32 C33 C34 C35 C37 C42 C43"),
        ("100Ω", "R24 R25 R26 R27 R28 R31"),
    ]:
        for k in refs.split():
            require(values[k] == value, f"{k}: expected {value}")
    for k in ("U1", "IDC1", "J1", "J2", "U6", "CN1", "U5", "SIM1", "U9"):
        expected = {"U1": 0, "J2": 270, "SIM1": 270, "U9": 270}.get(k, 90)
        require(float(parts[k]["EDA 角度 (deg)"]) == expected, f"{k}: orientation")
    return parts


def terminals(parts):
    nets = {}
    pads = table("terminals", 603)
    require({p["位号"] for p in pads} == parts.keys(), "placement/terminal mismatch")
    for r in pads:
        ref, name, net = r["位号"], r["符号引脚"], r["网络"]
        pin = ref + "." + r["脚号"]
        require(pin not in nets or (pin == "U7.41" and net == "GND"), f"duplicate {pin}")
        nets[pin] = net
        if ref == "U9":
            require(name == {"1": "VSS", "2": "VOUT", "3": "VIN"}.get(r["脚号"]),
                    f"{pin}: regulator pin assignment")
        if ref in ("U2", "U3"):
            if name in ("VDD", "VDDA", "VDDQ", "VDDUSB", "VREF+", "PDR_ON", "VBAT"):
                require(net == "3V3", f"{pin}: supply")
            if name in ("VSS", "VSSQ", "VSSA"):
                require(net == "GND", f"{pin}: return")
    require(sum(r["位号"] == "U7" and r["脚号"] == "41" for r in pads) == 9,
            "U7: check exposed ground lands")
    require({k for k, n in nets.items() if n == "NC"} == {
        "U2.40", "U4.2", "J3.2", "U5.13", "U5.14", "CN1.7", "CN1.8",
        "IDC1.3", "IDC1.7", "IDC1.8", "IDC1.9", "IDC1.10", "SIM1.CD", "SIM1.WP",
    }, "unconnected pin set changed")
    ports = {"IDC1", "U1", "U4", "U5", "U6", "J1", "J2", "J3", "SIM1", "CN1"}
    mechanical = {"U5.13", "U5.14", "CN1.7", "CN1.8"}
    unlisted = {k for k in nets if k.partition(".")[0] in ports} - mechanical
    for row in table("pinout", 154):
        pin = row["接口"] + "." + row["针号"]
        require(pin in unlisted, f"{pin}: duplicate or unknown pin")
        unlisted.remove(pin)
        require(nets[pin] == row["网络"], f"{pin}: pinout mismatch")
    require(not unlisted, f"omitted pins: {unlisted}")
    return nets


def check_connections(nets):
    def pins(ref, sequence, start=1):
        for i, net in enumerate(sequence.split(), start):
            pin = f"{ref}.{i}"
            require(nets[pin] == net, f"{pin}: expected {net}, saw {nets[pin]}")

    pins("U1", "3V3 GND")
    pins("IDC1", "NRST SWCLK NC SWDIO GND GND NC NC NC NC")
    pins("U6", "GND USB_DM USB_VBUS USB_DP GND GND GND GND", 21)
    pins("D2", "USB_DP GND USB_DM USB_DM USB_VBUS USB_DP")
    pins("Q1", "USB_VBUS GND USB_DET_N")
    pins("R10", "3V3 USB_DET_N")
    pins("R11", "USB_VBUS GND")
    # Exclude hidden loads as well as an accidental link to a different supply.
    for net, members in {
        "USB_DP": {"U3.104", "D2.1", "D2.6", "U6.24"},
        "USB_DM": {"U3.103", "D2.3", "D2.4", "U6.22"},
        "USB_VBUS": {"U6.23", "D2.5", "R11.1", "Q1.1"},
        "USB_DET_N": {"U3.74", "Q1.3", "R10.2"},
        "VCAP": {"U3.71", "U3.106", "C8.1", "C9.1"},
        "TP_3V0": {"U9.2", "C53.1", "C27.1", "CN1.3", "R8.2", "R9.2", "R32.2"},
        "TP_SCL": {"U3.139", "U4.15", "CN1.1", "R8.1"},
        "TP_SDA": {"U3.140", "U4.13", "CN1.2", "R9.1"},
        "TP_RST": {"U3.116", "CN1.4", "R32.1"},
        "TP_INT": {"U3.47", "CN1.5"},
    }.items():
        require({p for p, n in nets.items() if n == net} == members, f"{net}: changed loads")
    pins("U3", "USB_DM USB_DP SWDIO VCAP", 103)
    pins("U3", "VCAP 3V3", 71)
    pins("U3", "USB_DET_N SD_D0 SD_D1", 74)
    pins("U3", "HSE_IN HSE_OUT NRST", 23)
    pins("U3", "BOOT0 TP_SCL TP_SDA", 138)
    pins("U3", "CAM_D4 CAM_D6 CAM_D7", 3)
    pins("U3", "CAM_HSYNC DISP_SCK CAM_PCLK DISP_MOSI SDRAM_CS SDRAM_CKE CAM_RST TP_INT", 40)
    pins("U3", "CAM_D0 CAM_D1 CAM_D2 CAM_D3 DISP_DC DISP_CS DISP_RST", 96)
    pins("U3", "SWCLK ESP_CS ESP_SCK ESP_MISO ESP_MOSI", 109)
    pins("U3", "TP_RST ESP_RDY GPIO_D4 CAM_PWDN", 116)
    pins("U3", "SD_CLK SD_CMD GPIO_G9", 122)
    pins("U3", "SD_D2 SD_D3", 133)
    pins("U3", "CAM_D5 CAM_VSYNC", 136)
    pins("X1", "HSE_IN GND HSE_OUT GND")
    capacitor_nets = {
        6: "HSE_IN GND", 7: "HSE_OUT GND", 8: "VCAP GND", 9: "VCAP GND",
        16: "NRST GND", 27: "TP_3V0 GND", 38: "ESP_EN GND", 39: "MIC_BIAS GND",
        40: "MIC_AC MIC_IN", 41: "MIC_HPF GND", 42: "MIC_ADC GND",
        53: "TP_3V0 GND",
    }
    for i in range(1, 54):
        pins(f"C{i}", capacitor_nets.get(i, "3V3 GND"))
    pins("R14", "ESP_IO0 3V3")
    pins("R15", "3V3 ESP_EN")
    pins("R1", "BOOT0 GND")
    pins("R2", "NRST 3V3")
    pins("D3", "NRST ESP_EN RST_OR")
    pins("R31", "RST_OR KEY_N")
    pins("SW1", "KEY_N GND")
    pins("SIM1", "SD_D3 SD_CMD GND 3V3 SD_CLK GND SD_D0 SD_D1 SD_D2")
    for i, n in enumerate(["SD_CMD", "SD_D0", "SD_D1", "SD_D2", "SD_D3"], 3):
        pins(f"R{i}", n + " 3V3")
    pins("U4", "CAM_PWDN NC CAM_PCLK CAM_D7 CAM_D6 CAM_D5 CAM_D4 CAM_D3 CAM_D2 "
               "CAM_D1 CAM_D0 CAM_RST TP_SDA CAM_HSYNC TP_SCL CAM_VSYNC GND 3V3")
    pins("U5", "GND DISP_LED_K DISP_LED_A 3V3 GND GND DISP_DC DISP_CS DISP_SCK "
               "DISP_MOSI DISP_RST GND")
    pins("U9", "GND TP_3V0 3V3")
    pins("CN1", "TP_SCL TP_SDA TP_3V0 TP_RST TP_INT GND")
    pins("R8", "TP_SCL TP_3V0")
    pins("R9", "TP_SDA TP_3V0")
    pins("R32", "TP_RST TP_3V0")
    pins("J1", "DISP_LED_A DISP_LED_K", 9)
    pins("J3", "NC GND MIC_TIP", 2)
    pins("D1", "GND MIC_TIP")
    pins("U8", "MIC_OUT GND MIC_IN MIC_FB 3V3")
    pins("J2", "GND ESP_IO0 ESP_EN GND ESP_TX ESP_RX 3V3")
    pins("U7", "GND 3V3 ESP_EN")
    pins("U7", "ESP_IO3 ESP_IO46", 15)
    pins("U7", "ESP_IO45 ESP_IO0", 26)
    pins("U7", "ESP_RX ESP_TX ESP_IO2 ESP_IO1 GND GND", 36)
    pins("R12", "ESP_CS 3V3")
    pins("R13", "GND ESP_RDY")
    pins("U7", "ESP_RDY ESP_CS ESP_MOSI ESP_SCK ESP_MISO", 17)
    for i in range(5):
        pins(f"R{24 + i}", f"{nets[f'U7.{17 + i}']} ESP_IO{9 + i}")
    pins("R29", "GPIO_G14 ESP_IO18")
    pins("R30", "GPIO_G9 ESP_IO17")

    def signals(prefix, name):
        return {n for pin, n in nets.items() if pin.startswith(prefix) and n.startswith(name)}

    gpio = signals("U3.", "GPIO_")
    require(len(gpio) == 34 and gpio == signals(("J1.", "U6."), "GPIO_"),
            "missing H7 GPIO breakout")
    radio = signals("J2.", "ESP_") - {"ESP_EN"}
    expected = {f"ESP_IO{i}" for i in [*range(22), *range(35, 43), *range(45, 49)]}
    require(radio == expected | {"ESP_TX", "ESP_RX"}, "missing ESP GPIO or programming line")


def check_sdram(nets):
    # Board order follows H7 D0..D15. D4..D7 are reversed inside one byte lane.
    data = [85, 86, 114, 115, 58, 59, 60, 63, 64, 65, 66, 67, 68, 77, 78, 79]
    dq = [2, 4, 5, 7, 13, 11, 10, 8, 42, 44, 45, 47, 48, 50, 51, 53]
    address = [10, 11, 12, 13, 14, 15, 50, 53, 54, 55, 56, 57, 87]
    addr = [23, 24, 25, 26, 29, 30, 31, 32, 33, 34, 22, 35, 36]
    connections = [
        ("BA0", 89, 20), ("BA1", 90, 21), ("LDQM", 141, 15), ("UDQM", 142, 39),
        ("CLK", 93, 38), ("WE", 26, 16), ("CAS", 132, 17), ("RAS", 49, 18),
        ("CS", 44, 19), ("CKE", 45, 37),
    ]
    connections.extend((f"DQ{i}", n, dq[i]) for i, n in enumerate(data))
    connections.extend((f"A{i}", n, addr[i]) for i, n in enumerate(address))
    for name, mcu, ram in connections:
        require(nets[f"U3.{mcu}"] == nets[f"U2.{ram}"] == "SDRAM_" + name, name)


def check_lengths(nets):
    targets = defaultdict(set)
    for pin, net in nets.items():
        if net not in ("GND", "3V3", "NC"):
            targets[net].add(pin)
    require(len(targets) == 167, "routed net count")
    paths = {}
    starts = {}
    for row in table("paths", 220):
        n, a, b = row["网络"], row["起点"], row["终点"]
        require(a != b and nets[a] == nets[b] == n, f"{n}: wrong endpoints")
        require(starts.setdefault(n, a) == a and (n, b) not in paths, f"{n}: repeated branch")
        length = float(row["路径估算 mm"])
        copper, changes = float(row["路径平面长度 mm"]), int(row["换层次数"])
        require(copper > 0 and changes >= 0 and isfinite(length), f"{n}: invalid geometry")
        require(abs(length - copper - 1.6 * changes) < .0002, f"{n}: inconsistent length")
        if n in {"USB_DP", "USB_DM"}:
            require(changes == 0 and int(row["整网过孔数"]) == 0, f"{n}: USB pair via")
        if n == "TP_3V0":
            require(a == "U9.2", "TP_3V0: trace the rail from the regulator output")
            if b in {"C53.1", "C27.1", "CN1.3"}:
                require(changes == 0, f"{b}: keep local touch supply on top")
        if n in {"ESP_SCK", "ESP_MOSI", "ESP_MISO"} and b.startswith("U7."):
            require(a.startswith("U3.") and changes == 0, f"{n}: check direct SPI path")
        paths[n, b] = length
    for n, pins in targets.items():
        require({starts[n]} | {b for name, b in paths if name == n} == pins, f"{n}: missing pad")

    def match(pattern, part, size, tolerance):
        values = [v for (n, b), v in paths.items()
                  if b.startswith(part + ".") and re.fullmatch(pattern, n)]
        require(len(values) == size, f"incomplete matching group {part}/{pattern}")
        require(max(values) - min(values) <= tolerance, f"spread exceeded for {part}/{pattern}")

    # Both channels must run through two independent D2 pads before U6.
    for n, source, first, second, end in [
        ("USB_DP", "U3.104", "D2.1", "D2.6", "U6.24"),
        ("USB_DM", "U3.103", "D2.3", "D2.4", "U6.22"),
    ]:
        require(starts[n] == source and paths[n, first] < paths[n, second] < paths[n, end],
                f"{n}: check protection pad sequence")
    for positive, negative in [("D2.1", "D2.3"), ("D2.6", "D2.4")]:
        require(abs(paths["USB_DP", positive] - paths["USB_DM", negative]) <= .001,
                f"asymmetric USB path at {positive}/{negative}")
    match("USB_D[MP]", "U6", 2, .001)
    # Only the MCU-to-module routes are matched. R26-R28 are expansion taps.
    match("ESP_(SCK|MOSI|MISO)", "U7", 3, .01)
    match("SD_(CMD|CLK|D[0-3])", "SIM1", 6, .01)
    match("SDRAM_(CAS|RAS|CKE|CS|WE)", "U2", 5, .01)
    match("SDRAM_DQ[0-7]", "U2", 8, .01)
    match("SDRAM_DQ([89]|1[0-5])", "U2", 8, .01)
    match("CAM_(D[0-7]|PCLK|HSYNC|VSYNC)", "U4", 11, .01)
    match("DISP_(SCK|MOSI)", "U5", 2, .01)
    match("DISP_(CS|DC|RST)", "U5", 3, .01)
    match("SW(DIO|CLK)", "IDC1", 2, .01)
    for ref in ["CN1", "U4"]:
        match("TP_S(CL|DA)", ref, 2, .01)
    clock = paths["SDRAM_CLK", "U2.38"]
    require(all(abs(length - clock) < 10 for (n, _), length in paths.items()
                if n.startswith("SDRAM_")), "SDRAM clock delta")


def check_files():
    for name in ("schematic", "layout", "display", "ov5640", "wiring"):
        data = (DOCS / f"{name}.pdf").read_bytes()
        require(data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF"), name)
    step = (ROOT / "3d/lmCam-fit.step").read_bytes().strip()
    require(step.startswith(b"ISO-10303-21;") and step.endswith(b"END-ISO-10303-21;"), "STEP")
    for directory in (ROOT, DOCS, ROOT / "firmware", ROOT / "3d"):
        for md in directory.glob("*.md"):
            for url in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
                if "://" not in url and not url.startswith("#"):
                    require((directory / url.split("#")[0]).is_file(), f"broken link {md}: {url}")


if __name__ == "__main__":
    parts = check_bom()
    nets = terminals(parts)
    check_connections(nets)
    check_sdram(nets)
    check_lengths(nets)
    check_files()
    print("1226DEV1A: 33 SKUs, 106 footprints, 99 fitted, 603 pads, 154 connector pins and 220 paths checked")
