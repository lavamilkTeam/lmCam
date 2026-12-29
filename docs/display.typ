#import "@preview/metropole-report:0.1.0": metropole
#import "@preview/lovelace:0.3.1" as lovelace
#import "@preview/zebraw:0.6.3" as zebra

#let sans = ("Source Sans Pro", "Noto Sans CJK SC")
#let serif = ("Source Serif Pro", "Noto Serif CJK SC")
#let ink = luma(0)
#let muted = luma(60)
#let line-color = luma(135)
#let left-tp = (w: 41.59, h: 57.59, va: (31.2, 41.4), top: 8.1,
  tongue: (12.36, 3.5), reach: 26.3, pins: 6)
#let right-tp = (w: 38.70, h: 56.90, va: (31.2, 41.4), top: 6.45,
  tongue: (27.87, 3.5), reach: 24.64, pins: 6)
#let lcd = (w: 34.6, h: 47.8, va: (30.82, 40.80), top: 1.9,
  tongue: (15.97, 6.5), reach: 19, pins: 12)

// Glass and aperture use vendor dimensions. A's dashed tail uses the original image scale.
#let panel(d, height) = {
  let unit = height / 101
  let x = (67 - d.w) / 2
  let y = 9
  let foot = y + d.h
  let tab = x + d.tongue.first()
  let width = d.tongue.last()
  let estimated = d == left-tp
  let end = foot + d.reach
  let big = height > 400pt
  let size = if big { 11pt } else { 8pt }
  let box-at(x, y, w, h, fill: white, stroke: 0.7pt + ink, radius: 0pt) = {
    place(top + left, dx: x * unit, dy: y * unit,
      rect(width: w * unit, height: h * unit, fill: fill, stroke: stroke, radius: radius))
  }
  let note(x, y, body, w: 25) = {
    place(top + left, dx: x * unit, dy: y * unit,
      box(width: w * unit, height: 4 * unit, align(center + horizon,
        text(size: size, font: sans, weight: "medium", body))))
  }
  let tick(x, y, dx, dy) = place(top + left, dx: x * unit, dy: y * unit,
    line(end: (dx * unit, dy * unit), stroke: 0.45pt + muted))
  align(center, box(width: 67 * unit, height: height, {
    box-at(x, y, d.w, d.h, fill: luma(240), radius: if d.pins == 6 { unit * 1.93 } else { 0pt })
    box-at((67 - d.va.first()) / 2, y + d.top, ..d.va)
    note(18.5, y + d.top + d.va.last() / 2 - 4, if d.pins == 6 [透明窗口] else [有效显示区], w: 30)
    note(18.5, y + d.top + d.va.last() / 2, [#d.va.first() × #d.va.last()], w: 30)
    tick(x, 4.5, d.w, 0)
    tick(x, 3.5, 0, 4.5)
    tick(x + d.w, 3.5, 0, 4.5)
    note(21, 0, [#d.w mm])
    tick(x - 4, y, 0, d.h)
    tick(x - 5, y, 4, 0)
    tick(x - 5, foot, 4, 0)
    place(top + left, dx: (x - 6.5) * unit, dy: (y + d.h / 2) * unit,
      rotate(-90deg, origin: left + horizon, text(size: size, font: sans, [#d.h mm])))
    if estimated {
      let dash = (paint: muted, thickness: 0.7pt, dash: "dashed")
      box-at(tab - 1.5, foot, 5, 7.2, stroke: dash)
      box-at(tab - 8.85, foot + 7.2, 12.35, 9, fill: luma(230), stroke: dash)
      note(tab - 8.85, foot + 9.7, [IC], w: 12.35)
      box-at(tab, foot + 16.2, width, d.reach - 16.2, stroke: dash)
    } else {
      box-at(tab, foot, width, d.reach)
    }
    if d.pins == 6 and not estimated {
      box-at(tab - 8.35, foot + 4, 8.35 + width, 7.5, fill: luma(230))
      note(tab - 8.35, foot + 5.75, [IC], w: 8.35 + width)
    } else if d.pins == 12 {
      box-at(x + 6, foot, d.w - 9, 5, fill: luma(236))
    }
    box-at(tab, end - 3.7, width, 3.7, fill: luma(240))
    for k in range(d.pins) { tick(tab + 0.5 + 0.5 * k, end - 3.2, 0, 2.7) }
    note(tab - 5, end - 3.85, if d.pins == 6 [1] else [12], w: 4)
    note(tab + width + 1, end - 3.85, if d.pins == 6 [6] else [1], w: 4)
    tick(x + d.w + 3, foot, 0, d.reach)
    tick(x + d.w + 1, foot, 3, 0)
    tick(x + d.w + 1, end, 3, 0)
    note(x + d.w + 3.5, foot + d.reach / 2 - 2,
      if estimated [≈#d.reach] else [#d.reach], w: 8)
    note(1, 95, if estimated [虚线按原图估算  ·  单位 mm] else [端部示意图  ·  单位 mm], w: 65)
  }))
}
#let rule() = line(length: 100%, stroke: 0.7pt + line-color)
#let label(body) = text(font: sans, size: 13.75pt, weight: "bold", fill: ink, body)

#let thumbnail(id, title, drawing, outer, inner, dest) = link(dest,
  grid(
    columns: (1fr,), row-gutter: 8pt,
    grid(
      columns: (1fr, auto), align: (left + horizon, right + horizon),
      label(title),
      text(font: "JetBrains Mono", size: 10pt, fill: muted, weight: "regular", id),
    ),
    rule(),
    panel(drawing, 360pt),
    rule(),
    text(font: sans, size: 13.75pt, weight: "semibold", fill: ink, outer),
    text(font: sans, size: 11pt, weight: "regular", fill: muted, inner),
  )
)
#let overview = [
  #grid(
    columns: (1fr, 1fr, 1fr), column-gutter: 30pt,
    thumbnail("TP / A", "左出线触摸屏", left-tp, "外形   41.59 × 57.59 mm", "透明窗口   31.2 × 41.4 mm  ·  6 针", <tp-left>),
    thumbnail("TP / B", "右出线触摸屏", right-tp, "外形   38.70 × 56.90 mm", "透明窗口   31.20 × 41.40 mm  ·  6 针", <tp-right>),
    thumbnail("LCD", "液晶屏", lcd, "背光外形   34.6 × 47.8 mm", "有效显示区   30.82 × 40.8 mm  ·  12 针", <screen>),
  )
  #v(10pt)
  #text(font: sans, size: 11pt, weight: "regular", fill: muted)[
    按商家图纸方向辨认左右，排线朝下。各图单独缩放，尺寸以标注为准。#h(1fr) 240 × 320 像素
  ]
]

#set page(flipped: true)
#show: metropole.with(
  title: "2 英寸液晶屏与触摸屏",
  subtitle: overview,
  author: "lmCam  /  显示与触摸模块开发资料",
  paper-size: "a3",
  language: "zh",
  cover-page: true,
  accent-color: ink,
  background-color: luma(255),
  foreground-color: ink,
  body-font: serif,
  heading-font: sans,
  raw-font: "JetBrains Mono",
)
#show regex("[\p{L}\p{N}]+(?:[-‐][\p{L}\p{N}]+)+"): it => box(it)
#show heading: set block(sticky: true)
#set table.cell(breakable: false)
#show table: set par(justify: false)
#show figure.caption: set par(justify: false)
#show ref: it => text(fill: ink, weight: "semibold", it)

#let drawing-page(heading-text, anchor, drawing, caption, details) = [
  #pagebreak()
  #heading(level: 1, heading-text)#anchor
  #grid(
    columns: (1fr, 1.1fr), column-gutter: 42pt,
    figure(panel(drawing, 567pt), caption: caption),
    details,
  )
]
#let pins(rows) = table(
  columns: (4.5em, 8.2em, 1fr), align: (center, left, left),
  table.header([针号], [信号], [图示用途]),
  ..rows.enumerate().map(((i, row)) => (
    str(i + 1), text(font: "JetBrains Mono", size: 10.4pt, row.first()), row.last(),
  )).flatten(),
)
#let touch-table = [
  #label[触摸排线  ·  6 针]
  #v(10pt)
  #pins((
    ("SCL", "时钟，标注 3 V"),
    ("SDA", "数据，标注 3 V"),
    ("VDD", "触摸供电，标注 3 V"),
    ("RST", "复位，标注 3 V"),
    ("INT", "中断，标注 3 V"),
    ("GND", "地"),
  ))
  商家只提供了一张触摸引脚表。两款排线是否共用这套针序，需按交付型号确认。
]

#grid(
  columns: (1fr, 1fr), column-gutter: 48pt,
  [
    #outline(title: [图纸与针脚索引], depth: 2)
    #v(16pt)
    #label[两款触摸屏怎么区分]
    #v(9pt)
    对照实物时，先看排线偏向哪一侧，再核对玻璃宽度。两款透明窗口的标称尺寸相同，单看窗口无法区分。A、B 是本文的图号，商家未标明发货版本。

    #table(
      columns: (1fr, 1fr, 1fr),
      table.header([尺寸项目（mm）], [A · 左出线], [B · 右出线]),
      [玻璃宽度], [41.59], [38.70 ± 0.05],
      [玻璃高度], [57.59], [56.90 ± 0.05],
      [透明窗口宽度], [31.2], [31.20 ± 0.15],
      [透明窗口高度], [41.4], [41.40 ± 0.15],
      [左、右边框各宽], [5.2], [3.75],
      [上边框高度], [8.1], [6.45],
    )
    #v(15pt)
    #label[项目参数与图纸来源]
    #v(9pt)
    lmCam 的目标配置是 2 英寸 IPS TFT、ST7789 显示驱动（SPI）和 FT6336 触摸控制器（I²C）。项目旧资料列出的工作温度为 −20 至 +70 °C。图纸未标明芯片型号和温度范围，需向商家核实。

    本文根据模组图纸重绘。A 款排线按原图比例估算，B 款和液晶的元件区只表示方向。
  ],
  [
    #label[横屏装配  /  左出线 A]
    #v(12pt)
    从正面看，竖屏顺时针转 90° 后，两条排线都向左伸出，触摸排线在显示排线上方。插座开口朝右时，排线从右向左插入。先插接并锁紧，再固定屏幕。
    #v(16pt)
    #table(
      columns: (1fr, 1fr),
      table.header([项目], [定位依据]),
      [触摸排线中心], [距触摸玻璃左边 14.11 mm],
      [相对玻璃中心], [偏左约 6.69 mm],
      [触摸排线伸出], [估计 26.3 mm，按 26.0 mm 校核],
      [显示排线左边], [距背光左边 15.97 ± 0.30 mm],
      [显示排线伸出], [19.00 ± 0.30 mm],
      [显示端部斜线区], [长度 8.00 mm],
    )
    #v(12pt)
    #label[试装前核对]
    #v(10pt)
    CN1 与 U5 的纵向中心距为 8.611 mm，图 A 配合液晶约为 8.605 mm。触摸按 26.0 mm、液晶按 18.7 mm 试装。屏幕左侧给排线留出拱起空间，保持 IC、焊点和补强段平直。核对接触面、插深和锁扣后再固定屏幕。
    #v(14pt)
    U9 给 CN1 第 3 脚和 R8、R9、R32 供 3.0 V。SCL、SDA 与相机共线，复位用开漏输出。插线前测量电压。液晶 U5 第 4 脚接 3.3 V，第 11 脚复位，第 12 脚接地。背光电流和正向电压待核实。
  ],
)

#drawing-page("左出线触摸屏 A", <tp-left>, left-tp, [本机选用的左出线版本，宽度与位置按正面图绘制。])[
  #label[尺寸与定位]
  #v(10pt)
  #table(
    columns: (1.1fr, 1fr, 1.1fr),
    table.header([测量位置], [标注值（mm）], [读图说明]),
    [触摸玻璃], [41.59 × 57.59], [宽 × 高],
    [透明窗口], [31.2 × 41.4], [图中标为 AA],
    [左右边框], [各 5.2], [窗口两侧],
    [上边框], [8.1], [玻璃顶边至窗口],
    [排线端部宽度], [3.5], [接触区横向尺寸],
    [排线端右边至玻璃右边], [25.73], [水平方向],
  )
  #v(9pt)
  #label[尾长估算与装配取值]
  #v(6pt)
  原图玻璃高 648 像素，玻璃底边至金手指末端 296 像素。按 57.59 × 296 ÷ 648 估得约 26.3 mm，含末端 3.7 mm 接触段。1 脚在左，6 脚在右。

  元件区约在距玻璃边 7.2～16.2 mm 处。PCB 校核取 26.0 mm，仅作偏短假设。图中虚线尺寸和弯曲半径均需试装复核。
  #v(10pt)
  #touch-table
]

#drawing-page("右出线触摸屏 B", <tp-right>, right-tp, [备查用右出线版本，本机不采用。])[
  #label[尺寸与定位]
  #v(10pt)
  #table(
    columns: (1fr, 1fr, 1fr),
    table.header([测量位置], [宽度（mm）], [高度（mm）]),
    [触摸玻璃（OD）], [38.70 ± 0.05], [56.90 ± 0.05],
    [透明窗口（VA）], [31.20 ± 0.15], [41.40 ± 0.15],
  )
  左右边框各宽 3.75 mm，上边框高 6.45 mm，下边框高 9.05 mm。

  玻璃左边至排线端左边为 27.87 ± 0.20 mm，排线端右边至玻璃右边为 7.33 ± 0.30 mm。排线端低于玻璃底边 24.64 ± 0.30 mm。

  排线端的 1 脚在左、6 脚在右。
  #v(17pt)
  #touch-table
]

#drawing-page("2 英寸液晶屏  ·  240 × 320 像素", <screen>, lcd, [正视图。显示排线定位采用背光左边缘作为基准。])[
  #label[显示模组尺寸]
  #v(10pt)
  #table(
    columns: (1.4fr, 1fr, 1fr),
    table.header([图纸标记], [宽度（mm）], [高度（mm）]),
    [背光外形 BL], [34.6 ± 0.2], [47.8 ± 0.2],
    [液晶玻璃 LCD OD], [33.6], [46.8],
    [有效显示区 LCD AA], [30.82], [40.8],
  )
  排线伸出 19 ± 0.3 mm，端部斜线区长 8 mm。端部宽度暂按 12 针、0.5 mm 节距估算为 6.5 mm，需核实。
  #v(14pt)
  #label[显示排线  ·  12 针]
  #v(10pt)
  #pins((
    ("GND", "电源地"),
    ("LEDK", "背光阴极"),
    ("LEDA", "背光阳极"),
    ("VCC", "I/O 供电，图示 2.8–3.3 V"),
    ("GND", "电源地"),
    ("GND", "电源地"),
    ("DC", "低电平选命令，高电平选数据"),
    ("CS", "片选输入"),
    ("SCL", "串行时钟输入"),
    ("SDA", "串行数据输入／输出"),
    ("RST", "复位输入"),
    ("GND", "电源地"),
  ))
  接线前核对排线接触面、1 脚方向、供电容差、背光电流和上电时序。主板连接尚未验证。
]
