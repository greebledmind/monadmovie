import AVFoundation
import AppKit

// usage: sheet <video> <out.jpg> <cols> <tileWidth> <t1> <t2> ...
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
let out = URL(fileURLWithPath: a[2])
let cols = Int(a[3])!
let tw = CGFloat(Double(a[4])!)
let times = a[5...].map { Double($0)! }

let asset = AVURLAsset(url: url)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero

var imgs: [(Double, CGImage)] = []
for t in times {
    do {
        let cg = try gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil)
        imgs.append((t, cg))
    } catch { FileHandle.standardError.write("fail \(t): \(error)\n".data(using: .utf8)!) }
}
guard let first = imgs.first else { exit(1) }
let ar = CGFloat(first.1.height) / CGFloat(first.1.width)
let th = (tw * ar).rounded()
let rows = Int(ceil(Double(imgs.count) / Double(cols)))
let W = Int(tw) * cols, H = Int(th) * rows
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0,
                    space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1))
ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
let ns = NSGraphicsContext(cgContext: ctx, flipped: false)
NSGraphicsContext.current = ns
for (i, (t, cg)) in imgs.enumerated() {
    let c = i % cols, r = i / cols
    let x = CGFloat(c) * tw, y = CGFloat(H) - CGFloat(r + 1) * th
    ctx.draw(cg, in: CGRect(x: x, y: y, width: tw, height: th))
    let m = Int(t) / 60, s = t - Double(m * 60)
    let label = String(format: "%d:%04.1f", m, s) as NSString
    let attrs: [NSAttributedString.Key: Any] = [
        .font: NSFont.boldSystemFont(ofSize: 13),
        .foregroundColor: NSColor.yellow,
        .backgroundColor: NSColor.black.withAlphaComponent(0.7)]
    label.draw(at: CGPoint(x: x + 4, y: y + th - 18), withAttributes: attrs)
}
let cgOut = ctx.makeImage()!
let rep = NSBitmapImageRep(cgImage: cgOut)
let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.8])!
try! data.write(to: out)
print("wrote \(out.path) \(W)x\(H) tiles=\(imgs.count) duration=\(CMTimeGetSeconds(asset.duration))")
