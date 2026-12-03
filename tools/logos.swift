// Erzeugt die Senderlogos der Demo-Playlist (frei erfundene Sender):  swift tools/logos.swift
// Liste muss zu CHANNELS in tools/demo.py passen (Datei = id).
import AppKit
func c(_ r: Double, _ g: Double, _ b: Double) -> NSColor { NSColor(red: r / 255, green: g / 255, blue: b / 255, alpha: 1) }
let items: [(String, String, NSColor, NSColor)] = [  // id, Wort, Farbe oben, Farbe unten
    ("eins", "1", c(61, 123, 255), c(28, 64, 190)),
    ("zwei", "2", c(0, 168, 168), c(0, 100, 120)),
    ("news", "NEWS", c(230, 57, 70), c(150, 20, 35)),
    ("info24", "24", c(170, 30, 45), c(90, 10, 25)),
    ("wetter", "WETTER", c(80, 180, 255), c(30, 110, 210)),
    ("sport", "SPORT", c(40, 190, 90), c(10, 120, 55)),
    ("sport2", "SPORT 2", c(20, 140, 70), c(5, 80, 40)),
    ("motor", "MOTOR", c(255, 140, 0), c(200, 70, 0)),
    ("cinema", "CINEMA", c(150, 80, 230), c(80, 30, 150)),
    ("action", "ACTION", c(60, 60, 70), c(15, 15, 20)),
    ("krimi", "KRIMI", c(90, 105, 125), c(35, 45, 60)),
    ("retro", "RETRO", c(190, 150, 100), c(120, 85, 50)),
    ("serien", "SERIEN", c(220, 50, 160), c(130, 20, 100)),
    ("comedy", "COMEDY", c(255, 200, 40), c(235, 140, 0)),
    ("show", "SHOW", c(255, 100, 140), c(200, 40, 90)),
    ("doku", "DOKU", c(160, 110, 70), c(95, 60, 35)),
    ("natur", "NATUR", c(110, 190, 60), c(40, 120, 30)),
    ("wissen", "WISSEN", c(90, 90, 220), c(45, 40, 140)),
    ("reise", "REISE", c(0, 190, 220), c(0, 120, 170)),
    ("kueche", "KÜCHE", c(250, 95, 60), c(190, 45, 30)),
    ("kids", "KIDS", c(140, 210, 40), c(60, 160, 30)),
    ("junior", "JUNIOR", c(90, 200, 250), c(40, 140, 230)),
    ("musik", "MUSIK", c(170, 70, 255), c(100, 30, 200)),
    ("hits", "HITS", c(255, 60, 170), c(190, 20, 120)),
]
let size = 400
for (file, word, top, bottom) in items {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: size, pixelsHigh: size, bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let box = NSBezierPath(roundedRect: NSRect(x: 0, y: 0, width: size, height: size), xRadius: 84, yRadius: 84)
    NSGradient(starting: top, ending: bottom)!.draw(in: box, angle: -90)
    let p = NSMutableParagraphStyle(); p.alignment = .center
    // kleines "LUMI" oben, großes Wort darunter (Schrift passt sich der Wortlänge an)
    let small = NSAttributedString(string: "LUMI", attributes: [.font: NSFont.systemFont(ofSize: 58, weight: .bold), .kern: 10,
        .foregroundColor: NSColor.white.withAlphaComponent(0.85), .paragraphStyle: p])
    let fs: CGFloat = word.count <= 2 ? 190 : word.count <= 4 ? 112 : word.count <= 6 ? 84 : 70
    let big = NSAttributedString(string: word, attributes: [.font: NSFont.systemFont(ofSize: fs, weight: .black),
        .foregroundColor: NSColor.white, .paragraphStyle: p])
    let bh = big.boundingRect(with: NSSize(width: size, height: size), options: .usesLineFragmentOrigin).height
    let sh = small.boundingRect(with: NSSize(width: size, height: size), options: .usesLineFragmentOrigin).height
    let total = bh + sh - 10, y0 = (CGFloat(size) - total) / 2
    big.draw(in: NSRect(x: 0, y: y0, width: CGFloat(size), height: bh))
    small.draw(in: NSRect(x: 0, y: y0 + bh - 10, width: CGFloat(size), height: sh))
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "demo/logo/\(file).png"))
}
print("\(items.count) Logos in demo/logo/")
