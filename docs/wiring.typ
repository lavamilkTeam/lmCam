// Wiring reference. Positions come from the PCB terminal export, not schematic order.
#set document(title: "lmCam 1226DEV1A · 排针和插座接线图", author: "lmCam")
#let ink = rgb("#132F3D")
#let mute = rgb("#496575")
#let sea = rgb("#006F65")
#let navy = rgb("#214F77")
#let fog = rgb("#F1F5F6")
#let border = rgb("#C6D6DB")
#let hot = rgb("#9E332A")
#let mono = ("JetBrains Mono", "Noto Sans CJK SC")
#set page(paper:"a5", flipped:true, margin: (x: 7mm, y: 6mm))
#set text(font: ("Noto Sans CJK SC", "Source Sans Pro"), size: 7.7pt, fill: ink, lang:"zh")
#set par(leading: 3.4pt, spacing: 1mm)
#set block(above: 0pt, below: 0pt)
#let ports = csv("pinout.csv").slice(1)
#let pads = csv("terminals.csv").slice(1)
#let data(ref, index) = {
  let r = ports.find(v => v.at(0) == ref and v.at(2) == str(index))
  let p = pads.find(v => v.at(0) == ref and v.at(1) == str(index))
  assert(r.at(3) == p.at(3))
  (pin: str(index), n:r.at(3), m:r.at(4), x: float(p.at(4)), y:float(p.at(5)))
}
#let pair = (
  "USB_DM": "D−", "USB_DP": "D+", "USB_VBUS": "VBUS",
  "DISP_LED_A": "LEDA", "DISP_LED_K": "LEDK",
  "GPIO_C2": "PC2_C", "GPIO_C3": "PC3_C",
  "ESP_TX": "TXD0", "ESP_RX": "RXD0",
  "CAM_PWDN":"PWDN", "CAM_HSYNC":"HS", "CAM_VSYNC":"VS",
  "MIC_TIP":"TIP", "3V3":"3V3", "NC":"NC"
)
#let short(n) = pair.at(n, default:n.replace("GPIO_", "P").replace("ESP_","").replace("DISP_","")
  .replace("CAM_","").replace("SD_","").replace("TP_",""))
#let shade(n) = { if n in ("3V3","TP_3V0","USB_VBUS") {hot}
  else if n == "NC" or n == "GND" {mute}
  else if n.starts-with("USB") or n in ("ESP_EN","ESP_TX","ESP_RX","ESP_IO0","SWCLK","SWDIO","NRST") {sea}
  else {ink} }
#let code(s, col: ink, sz: 8.4pt) = text(font:mono,size:sz,fill:col,weight:"bold",s)
#let heading(title, note, num) = {
  grid(columns: (1fr, auto), align:left+horizon,
    text(size:14pt,weight:"bold",title),
    code("lmCam    /    1226DEV1A     " + num + " / 02", col:mute,sz:7.8pt))
  v(2.65mm)
  line(length:100%, stroke:.53pt + border)
  v(1.95mm)
  text(size:8pt,fill:mute,note)
  v(3.1mm)
}
#let strip(a,b,tone:sea) = block(width:100%,fill:tone,inset:(x:2mm,y:1.15mm))[
  #text(size:8.3pt,weight:"bold",fill:white,a)#h(1fr)#text(size:7.1pt,fill:white,b)
]
#let hint(s) = block(width:100%, inset:(y:1.65mm),text(size:7pt,fill:mute,s))
#let note(title,body) = block(width:100%,above:2.65mm,below:0pt)[
  #text(weight:"bold",fill:sea,title)
  #v(1.2mm)
  #text(size:7.4pt,body)
]
#let num(p) = box(width: 5.5mm, height:3.55mm,radius:if p.pin=="1" {0pt} else {1.45mm},
  fill:if p.pin=="1" {sea} else if p.n in ("3V3","TP_3V0","USB_VBUS"){rgb("#F5D3C6")}else{rgb("#D8E5EA")},
  align(center+horizon, code(p.pin,col:if p.pin=="1"{white}else{ink},sz:7.3pt)))
#let label(p) = code(short(p.n), col:shade(p.n))
#let drawer(ref, maxno) = {
  let rows = range(maxno).map(i=> data(ref,i+1)).sorted(key:p=> -p.y)
  for row in range(int(maxno/2)) {
    let ps = rows.slice(row*2, row*2+2).sorted(key:p=>p.x)
    let (a,b) = ps
    assert(calc.abs(a.y - b.y) < .01 and a.x < b.x)
    let bg = if row==0 or calc.odd(row) {white} else {fog}
    if ref=="U6" and (a.pin=="24" or a.pin=="22") { bg=rgb("#D6F2EB") }
    block(height:4.55mm, width:100%,inset:(x:1.4mm),above:0pt,below:0pt,fill:bg,
      align(horizon,grid(columns:(1fr,6.3mm,6.3mm,1fr),align:(right+horizon,center+horizon,center+horizon,left+horizon),
        [#label(a)#h(1.6mm)],num(a),num(b),[#h(1.6mm)#label(b)])))
  }
}
#let fine(s)=text(size:7pt,fill:mute,s)
#let foot(a) = place(bottom+left,block(width:100%)[
  #line(length:100%,stroke:.45pt+border)
  #v(.65mm)
  #fine(a)#h(1fr)#code("lmCam   ·   H743-Camera-PCB",sz:6.8pt,col:mute)
])

#heading("01   /   弯排针接线图","屏幕朝自己，天线缺口在上。按焊盘位置俯视，数字为针号，绿色方框为 1 脚。线束端请按针号核对。","01")
#grid(columns:(1fr,1fr,1.12fr),column-gutter:5mm,
 [
  #strip("J2   左侧  ·  ESP32","2 × 20    2.00 mm")
  #hint("← 插口朝左　　　　奇数列靠板边")
  #drawer("J2",40)
  #note("下载 ESP32", "串口工具 TX 接 6、RX 接 5、地接 1 或 4。IO0 接地，EN 拉低再松开，随后松开 IO0。")
 ],
 [
  #strip("U6   右侧  ·  H743","2 × 20    2.54 mm",tone:navy)
  #hint("偶数列靠板内　　　　插口朝右 →")
  #drawer("U6",40)
  #note("电脑 USB FS", "21 地、22 D−、23 VBUS、24 D+。Q1 使 PB13 低有效。U1 供电，D− 与 D+ 用短双绞线。")
 ],
 [
  #strip("IDC1   右上  ·  SWD","2 × 5    2.54 mm",tone:navy)
  #hint("Risym ST-LINK V2　　　　插口朝右 →")
  #drawer("IDC1",10)
  #v(1.1mm)
  #fine("下载器仅接信号和地。7～10 脚留空。")
  #v(4.2mm)
  #strip("J1   右下  ·  扩展","2 × 5    2.54 mm",tone:navy)
  #hint("PC2_C、PC3_C 及背光　　　　插口朝右 →")
  #drawer("J1",10)
  #v(1.1mm)
  #fine("9、10 脚接外部限流背光驱动，默认无电。")
  #v(4.2mm)
  #strip("U1   底边  ·  电源","1 × 2    2.54 mm",tone:hot)
  #let a=data("U1",1)
  #let b=data("U1",2)
  #assert(a.x < b.x)
  #v(1.4mm)
  #align(center)[#label(a)  #num(a) #h(2mm) #num(b)  #label(b)]
  #v(.9mm)
  #align(center)[#fine("插口朝下 ↓　从左到右接 3.3 V、GND")]
  #note("仅接电源仓稳压 3.3 V", "先量极性和带载电压。5 V、1.8 V、电芯正极都不接 U1。避免多个电源并接。")
 ])
#foot("J2.7 / U6.40 接 3V3，勿反供。J2.36～40 默认断开。VBUS 仅检测。")
#pagebreak()

#heading("02   /   相机、横屏和采集接口","U4 从背面看插孔。下面的两只 FPC 座、卡座和麦克风座均从顶面看。天线缺口始终在上。","02")
#strip("U4   背面  ·  直排母　从镜头侧看，1 脚在右上","2 × 9     2.54 mm")
#let cam=range(18).map(i=>data("U4",i+1)).sorted(key:p=>(-p.y,-p.x))
#assert(cam.at(8).pin=="1" and cam.at(9).pin=="18")
#grid(columns:(1fr,)*9,gutter:.3mm,..cam.enumerate().map(item=>{
  let (i,p)=item
  block(fill:if calc.even(i){fog}else{white},height:7.5mm,width:100%,align(center+horizon)[#num(p) #h(.6mm) #label(p)])
}))
#v(1.2mm)
#fine("先核对实物 17 脚地和 18 脚电源。排针电平与板载时钟待核验，确认前不插 U4。2 脚悬空。")
#v(2.75mm)
#let pins(ref,ids,sort-board:false) = {
  let p = ids.map(i=>data(ref,i))
  if sort-board {p=p.sorted(key:q=>-q.y)}
  for (i,q) in p.enumerate() {
    let tag = if q.m == "" {""} else {q.m}
    block(width:100%,height:5.1mm,above:0pt,below:0pt,inset:(x:1mm),fill:if calc.even(i){white}else{fog},
      align(horizon,grid(columns:(7mm,1fr,auto),align:(center+horizon,left+horizon,right+horizon),
        num(q),[#h(.7mm)#label(q)],code(tag,sz:7.35pt,col:mute))))
  }
}
#grid(columns:(1fr,1fr,1fr,1.15fr),column-gutter:3.5mm,
 [
  #strip("U5   液晶","12P")
  #hint("从上到下　　← 插入")
  #pins("U5",range(1,13),sort-board:true)
  #note("SPI1", "图纸的 SCL、SDA 对应 SCK、MOSI。11 脚是复位，12 脚接地。")
 ],
 [
  #strip("CN1   触摸","6P")
  #hint("从上到下　　← 插入")
  #pins("CN1",range(1,7),sort-board:true)
  #v(3mm)
  #strip("J3   麦克风","3.5 mm",tone:navy)
  #hint("按库焊盘编号")
  #pins("J3",(2,3,4))
  #note("单声道驻极体", "Tip 带偏置，Sleeve 接地。手机 TRRS 插头不可直接代用。")
 ],
 [
  #strip("SIM1   全尺寸 SD","4 bit",tone:navy)
  #hint("按卡脚编号，向左退卡")
  #pins("SIM1",(1,2,3,4,5,6,7,8,9,12,13,"CD","WP"))
  #note("SDMMC2", "CD 和 WP 均未引出。调试使用 SWD，避免占用 PB3 和 PB4。")
 ],
 [
  #strip("装配顺序与共用信号","",tone:navy)
  #note("先插线，再固定横屏","CN1 在 U5 左上。两条排线从右向左插入。锁扣动作前核实触点朝向和补强厚度。")
  #note("先量电压","U9 给 CN1.3 供 3.0 V。U5.4 和 U4.18 仍接 3.3 V。背光单独引到 J1.9、10。")
  #note("SCCB 与触摸共线","PB8 和 PB9 开漏，R8、R9 各 4.7 kΩ 上拉至 3.0 V。接相机前核对模组上拉。")
  #note("无线 SPI3","J2.36～40 经 R28～R24 引出 MISO、SCK、MOSI、CS、RDY。五只默认不装，板内 SPI 直连。")
  #note("可选 UART","装 R29、R30 后，U6.35 接模组 IO18，U6.32 接 IO17。避免外部同时驱动。")
 ])
#foot("仅用于识别现有板上的焊盘和网络。图中尺寸不按比例。")
