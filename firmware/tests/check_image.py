"""Read the linked device image and verify the DMA, IRQ and UVC contracts."""

from pathlib import Path
import struct
import subprocess
import sys

FLASH = 0x08000000
AXI = 0x24000000
FRAME_BYTES = 320 * 240 * 2
INTERVAL = 2_000_000  # 100 ns units


def symbols(nm, elf):
    rows = subprocess.check_output([nm, "-nS", str(elf)], text=True)
    result = {}
    for row in rows.splitlines():
        fields = row.split()
        if len(fields) == 4:
            if fields[3] == "dcd_deinit":
                assert fields[2] == "T", "USB controller teardown still uses a weak stub"
            result[fields[3]] = (int(fields[0], 16), int(fields[1], 16))
    return result


def check_vectors(image, syms, pattern):
    assert struct.unpack_from("<I", image)[0] == 0x20020000
    assert "dcd_deinit" in syms
    for name in ("HAL_DCMI_Init", "HAL_I2C_Init", "OV5640_ReadID"):
        assert (name in syms) == (not pattern), name
    assert (b"lmCam H743 USB TEST\0" in image) == pattern
    assert (b"lmCam H743 OV5640\0" in image) == (not pattern)
    for index, name in [
        (1, "Reset_Handler"),
        (15, "SysTick_Handler"),
        (16 + 57, "DMA2_Stream1_IRQHandler"),
        (16 + 78, "DCMI_IRQHandler"),
        (16 + 101, "OTG_FS_IRQHandler"),
    ]:
        actual = struct.unpack_from("<I", image, 4 * index)[0]
        assert actual == syms[name][0] | 1, name
        unused = pattern and name in ("DMA2_Stream1_IRQHandler", "DCMI_IRQHandler")
        assert (syms[name][0] == syms["Default_Handler"][0]) == unused, name
    address, size = syms["frames"]
    assert address % 32 == 0 and size == 2 * FRAME_BYTES
    assert AXI <= address and address + size <= AXI + 512 * 1024


def check_video(config):
    desc = []
    cursor = 0
    while cursor < len(config):
        length = config[cursor]
        assert length >= 2 and cursor + length <= len(config)
        desc.append(config[cursor:cursor + length])
        cursor += length
    assert [d[0] for d in desc] == [9, 8, 9, 13, 18, 9, 9, 14, 27, 30, 6, 9, 7]
    assert struct.unpack_from("<H", desc[0], 2)[0] == len(config)
    assert desc[0][4] == 2 and desc[0][7] & 0x40
    assert struct.unpack_from("<H", desc[3], 5)[0] == sum(map(len, desc[3:6]))
    assert struct.unpack_from("<H", desc[7], 4)[0] == sum(map(len, desc[7:11]))
    assert desc[8][5:9] == b"YUY2" and desc[8][21] == 16
    assert struct.unpack_from("<HH", desc[9], 5) == (320, 240)
    assert struct.unpack_from("<IIBI", desc[9], 17) == (FRAME_BYTES, INTERVAL, 1, INTERVAL)
    assert desc[7][6] == desc[-1][2] == 0x81
    assert desc[-1][3] & 3 == 1 and desc[-1][6] == 1
    capacity = struct.unpack_from("<H", desc[-1], 4)[0]
    assert capacity <= 1023 and (capacity - 2) * (INTERVAL // 10000) >= FRAME_BYTES


def main(nm, base, pattern):
    if not __debug__:
        raise SystemExit("Image checks require Python assertions")
    syms = symbols(nm, base.with_suffix(".elf"))
    image = base.with_suffix(".bin").read_bytes()
    check_vectors(image, syms, pattern)
    start, size = syms["configuration"]
    assert FLASH <= start and start + size <= FLASH + len(image)
    check_video(image[start - FLASH:start - FLASH + size])
    print(base.name, "checks passed: vectors, USB teardown, AXI buffers, UVC descriptors")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), "--pattern" in sys.argv[3:])
