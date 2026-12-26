#import "@preview/metropole-report:0.1.0": metropole

#let sans = ("Source Sans Pro", "Noto Sans CJK SC")
#let serif = ("Source Serif Pro", "Noto Serif CJK SC")
#let mono = "JetBrains Mono"
#let ink = luma(0)
#let gray = luma(65)
#let paper = luma(255)
#let pins = (
  "PWDN", "NC", "PCLK", "D7", "D6", "D5", "D4", "D3", "D2",
  "D1", "D0", "RST", "SDA", "HS", "SCL", "VS", "GND", "3V3",
)

// Drawing coordinates describe the page illustration only. Dimension labels
// are transcribed independently from the supplied V1.0 drawing.
#let u = 0.785pt
#let edge = 1.18pt + ink
#let detail = 0.82pt + ink
#let thin = 0.56pt + gray
#let axis = (paint: gray, thickness: 0.48pt, dash: (9pt, 2pt, 1.8pt, 2pt))
#let at(x, y, content) = place(top + left, dx: x * u, dy: y * u, content)
#let seg(x, y, x2, y2, pen: detail) = at(x, y,
  line(end: ((x2 - x) * u, (y2 - y) * u), stroke: pen),
)
#let slab(x, y, w, h, pen: detail, fill: paper) = at(x, y,
  rect(width: w * u, height: h * u, fill: fill, stroke: pen),
)
#let ring(x, y, r, pen: detail, fill: paper) = at(x - r, y - r,
  circle(radius: r * u, stroke: pen, fill: fill),
)
#let mark(x, y, r) = {
  seg(x - r, y, x + r, y, pen: thin)
  seg(x, y - r, x, y + r, pen: thin)
}
#let dim-text(x, y, value) = at(x - 28, y - 10,
  box(width: 56 * u, height: 20 * u, fill: paper,
    align(center + horizon, text(font: mono, size: 10.8pt, weight: "medium", value)),
  ),
)
#let arrow(x, y, dx, dy) = at(x, y, polygon(
  (0pt, 0pt),
  ((dx * 9 - dy * 1.8) * u, (dy * 9 + dx * 1.8) * u),
  ((dx * 9 + dy * 1.8) * u, (dy * 9 - dx * 1.8) * u),
  fill: ink, stroke: none,
))
#let horizontal(x, x2, base, y, value) = {
  let sign = if y > base { 1 } else { -1 }
  for end in (x, x2) {
    seg(end, base, end, y + 5 * sign, pen: thin)
  }
  seg(x, y, x2, y, pen: thin)
  arrow(x, y, 1, 0)
  arrow(x2, y, -1, 0)
  dim-text((x + x2) / 2, y, value)
}
#let vertical(x, base, y, y2, value) = {
  for end in (y, y2) {
    seg(x - 5, end, base, end, pen: thin)
  }
  seg(x, y, x, y2, pen: thin)
  arrow(x, y, 0, 1)
  arrow(x, y2, 0, -1)
  dim-text(x, (y + y2) / 2, value)
}

#let top-view = box(width: 440 * u, height: 428 * u, {
  slab(94, 62, 300, 300, pen: edge)
  // Two rows of nine contacts and the outlines above and below the header.
  slab(129, 85, 236, 52, pen: detail)
  seg(129, 124, 142, 137)
  for i in range(9) {
    let x = 145 + i * 25.5
    slab(x - 10.8, 67, 21.6, 20, pen: detail)
    slab(x - 11.6, 142, 23.2, 20, pen: detail)
    for y in (98, 123) {
      ring(x, y, 4.35, pen: detail, fill: luma(230))
      ring(x, y, 1.8, pen: none, fill: ink)
    }
  }
  slab(182, 158, 118, 23, fill: none)
  // Lens mount and optical axis.
  for x in (154, 334) {
    ring(x, 261, 20, pen: edge)
  }
  slab(154, 241, 180, 40, pen: none)
  seg(154, 241, 334, 241, pen: edge)
  seg(154, 281, 334, 281, pen: edge)
  for x in (154, 334) {
    ring(x, 261, 10.2, pen: edge)
    ring(x, 261, 5.6)
  }
  slab(174, 191, 140, 140, pen: edge)
  ring(244, 261, 70, pen: edge)
  ring(244, 261, 50.8, pen: edge)
  ring(244, 261, 12)
  seg(166, 261, 322, 261, pen: axis)
  seg(244, 183, 244, 339, pen: axis)
  for x in (124, 364) {
    ring(x, 332, 16, pen: edge)
    mark(x, 332, 7)
  }
  horizontal(94, 394, 62, 19, "30.00")
  vertical(46, 94, 62, 362, "30.00")
  horizontal(124, 364, 332, 411, "24.00")
})

// Retain the asymmetric orientation symbol in the source view.
#let orientation = {
  let limb = (paint: ink, thickness: 1.25pt, cap: "round")
  ring(0, 0, 10, pen: edge)
  for x in (-3.5, 3.5) {
    ring(x, -1.8, 1.25, pen: none, fill: ink)
  }
  seg(-3, 3, 0, 4.5, pen: detail)
  seg(0, 4.5, 3, 3, pen: detail)
  seg(0, 10, 0, 28, pen: limb)
  seg(0, 17, -11, 22, pen: limb)
  seg(0, 17, 15, 9, pen: limb)
  seg(0, 28, -8, 40, pen: limb)
  seg(0, 28, 9, 40, pen: limb)
  seg(-8, 40, -13, 40, pen: limb)
  seg(9, 40, 14, 40, pen: limb)
  ring(-11, 22, 2.6, pen: none, fill: ink)
  ring(15, 9, 3.4, pen: none, fill: ink)
}
#let side-view = box(width: 456 * u, height: 428 * u, {
  at(110, 20, box(width: 0pt, height: 0pt, orientation))
  at(64, 73, text(font: sans, size: 10pt, fill: gray)[模组成像方向])
  // The right edge of the board, not the header tips, ends the 24.60 dimension.
  slab(340, 62, 16, 300, pen: edge)
  slab(356, 85, 10, 52, pen: edge)
  for y in (98, 123) {
    slab(366, y - 2.7, 72, 5.4, pen: detail, fill: luma(225))
    seg(366, y, 438, y, pen: thin)
  }
  slab(110, 191, 40, 140, pen: edge)
  slab(150, 201, 70, 120, pen: edge)
  slab(220, 191, 80, 140, pen: edge)
  seg(260, 191, 260, 331, pen: detail)
  slab(300, 191, 40, 140, pen: edge)
  for y in (241, 261, 281) {
    seg(300, y, 340, y, pen: detail)
  }
  vertical(42, 110, 191, 331, "14.00")
  seg(110, 331, 110, 416, pen: thin)
  seg(356, 362, 356, 416, pen: thin)
  seg(110, 411, 356, 411, pen: thin)
  arrow(110, 411, 1, 0)
  arrow(356, 411, -1, 0)
  dim-text(233, 411, "24.60")
})

#let section(title, tag) = grid(
  columns: (1fr, auto), align: (left + horizon, right + horizon),
  row-gutter: 8pt,
  text(font: sans, size: 13.75pt, weight: "bold", title),
  text(font: mono, size: 10pt, fill: gray, tag),
  grid.cell(colspan: 2, line(length: 100%, stroke: 0.7pt + luma(135))),
)
#let specs(heading, rows) = table(
  columns: (1.65fr, 1fr),
  table.header(heading, [原图标注]),
  ..rows.flatten(),
)
#set page(flipped: true)
#show: metropole.with(
  title: "OV5640 摄像头模组",
  paper-size: "a3",
  language: "zh",
  cover-page: false,
  accent-color: ink,
  background-color: paper,
  foreground-color: ink,
  body-font: serif,
  heading-font: sans,
  raw-font: mono,
)
#set table.cell(breakable: false)
#show table: set par(justify: false)
#show figure.caption: set par(justify: false)

#place(top + right, dy: 23pt, text(font: sans, size: 11pt, fill: gray)[
  模组外形与接口　 /　原图版本 V1.0
])
#v(-22pt)
#grid(
  columns: (201pt, 1fr, 1fr),
  column-gutter: 30pt,
  row-gutter: 12pt,
  section("引脚定义", "18 PIN"),
  section("俯视图", "TOP VIEW"),
  section("侧视图", "SIDE VIEW"),
  table(
    columns: (52pt, 1fr),
    align: (center, left),
    table.header([针号], [DVP/MIPI 兼容]),
    ..pins.enumerate().map(((idx, name)) => (
      str(idx + 1), text(font: mono, size: 10.5pt, name),
    )).flatten(),
  ),
  grid(
    columns: (1fr,), row-gutter: 12pt,
    align(center, figure(top-view, kind: "drawing", supplement: none, numbering: none,
      alt: "俯视图，方形板宽高均为 30.00，下方两孔中心距 24.00。上方双排共 18 针。")),
    specs([镜头与传感器], (
      ([焦距（EFL）], [3.6 mm]),
      ([光圈（F.NO）], [2.8]),
      ([对角视场角（DFOV）], [70° ※]),
      ([水平视场角（HFOV）], [50° ※]),
      ([感光芯片（Chip Type）], [OV5640]),
    )),
  ),
  grid(
    columns: (1fr,), row-gutter: 12pt,
    align(center, figure(side-view, kind: "drawing", supplement: none, numbering: none,
      alt: "侧视图，镜头纵向尺寸 14.00，镜头前端至板背面 24.60，不含伸出的排针。")),
    specs([像素、镜头与电压], (
      ([像素阵列（Array Size）], [2592 × 1499]),
      ([镜头类型（Lens Size）], [4823]),
      ([数字电路电压（DVDD）], [1.5 V]),
      ([模拟电路电压（AVDD）], [2.8 V]),
      ([接口电路电压（DOVDD）], [1.8 V]),
    )),
  ),
)
#v(2pt)
#line(length: 100%, stroke: 0.7pt + luma(135))
#v(2pt)
#grid(
  columns: (1fr, 1fr), column-gutter: 30pt,
  text(font: sans, size: 10pt, fill: gray)[
    尺寸按 mm 整理，单位待核。24.60 量至板背面，不含排针。原图未标明 1 脚位置。
  ],
  align(right, text(font: sans, size: 10pt, fill: gray)[
    ※ 两处视场角受原图边框遮挡，读数待核。像素阵列按原图转录。
  ]),
)
