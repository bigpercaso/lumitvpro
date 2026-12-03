// Erzeugt einfache Senderlogos für die Demo-Playlist:  swift tools/logos.swift
import AppKit
let items: [(String, String, NSColor)] = [
    ("lumi1", "LUMI\nDEMO 1", NSColor(red: 0.24, green: 0.48, blue: 1, alpha: 1)),
    ("lumi2", "LUMI\nDEMO 2", NSColor(red: 0.93, green: 0.36, blue: 0.22, alpha: 1)),
    ("lumi3", "LUMI\nKIDS", NSColor(red: 0.2, green: 0.7, blue: 0.45, alpha: 1)),
    ("lumi4", "LUMI\nCINEMA", NSColor(red: 0.55, green: 0.3, blue: 0.85, alpha: 1)),
]
let size = 400
for (file, text, color) in items {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: size, pixelsHigh: size, bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    color.setFill()
    NSBezierPath(roundedRect: NSRect(x: 0, y: 0, width: size, height: size), xRadius: 80, yRadius: 80).fill()
    let p = NSMutableParagraphStyle(); p.alignment = .center
    let attr: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: 74, weight: .heavy), .foregroundColor: NSColor.white, .paragraphStyle: p]
    let str = NSAttributedString(string: text, attributes: attr)
    let h = str.boundingRect(with: NSSize(width: size, height: size), options: .usesLineFragmentOrigin).height
    str.draw(in: NSRect(x: 0, y: (CGFloat(size) - h) / 2, width: CGFloat(size), height: h))
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "demo/\(file).png"))
    print("demo/\(file).png")
}
